#!/usr/bin/env python3
"""Act on a NERSC machine from elsewhere through the Superfacility API. The machine is named.

    remote-sfapi.py MACHINE run 'COMMAND'              run a command on a login node
    remote-sfapi.py MACHINE put LOCAL REMOTE_PATH      upload one file and verify its checksum
    remote-sfapi.py MACHINE get REMOTE_PATH... --into DIR   download small files
    remote-sfapi.py MACHINE job JOBID                  one job's accounting record
    remote-sfapi.py MACHINE submit SCRIPT --remote-path /ABS/PATH   submit a batch script by path

The route's addresses and the names of the environment variables that locate the operator's
client key files come from the machine profile (`remote_access.access`). Nothing here prints
a key or a token, and nothing starts a login.

`submit` is the only way this tool submits, and it refuses unless ALL of:

  1. SCRIPT, the local copy, passes the batch-script checker and has a current dry-run
     receipt whose positive control was modelled at a path on the machine (`--job-dir-as`);
  2. the copy at --remote-path has the same SHA-256 as SCRIPT;
  3. the facility reads healthy with no active outage, or `--operator-informed` says the
     operator has been told what the health check printed and still wants the submission.

`--check-only` runs those three and stops, for handing the submission to the operator. `run`
refuses a command line that invokes a scheduler submit command, so `submit` is the one path.
The budget ledger is not read here: debit it when a job number is printed.

Exit status: 0 done (`run`: the remote command exited 0); 1 the remote command or job
submission failed on the machine; 2 refused, not configured, or the route could not be used.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runtime_data  # noqa: E402

AGENT = "lqcd-agent-handbook remote-sfapi"
CHECK = "nersc-superfacility-client"
TIMEOUT = 60
TOKEN_LIFE = 480                       # the service's tokens last 600 s
RUNNING = {"new", "active", "pending", "running"}


class Stop(Exception):
    """The action cannot proceed; the message is for the session and the operator."""


def sibling(filename: str):
    spec = importlib.util.spec_from_file_location(filename.replace("-", "_")[:-3], HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Route:
    """One client of the route, chosen by what the action needs."""

    def __init__(self, root: Path, machine: str, need: str):
        try:
            profile = runtime_data.machine(root, machine)
        except runtime_data.RuntimeDataError as exc:
            raise Stop(str(exc)) from None
        if profile is None:
            raise Stop(f"the handbook has no profile for {machine}")
        self.profile = profile
        routes = [r for r in (profile.get("remote_access") or {}).get("access") or []
                  if r.get("check") == CHECK]
        if not routes:
            raise Stop(f"{machine} records no Superfacility route; this tool does not reach it")
        able = [r for r in routes if need in (r.get("grants") or [])]
        if not able:
            raise Stop(f"no recorded Superfacility client on {machine} is allowed to {need}")
        unset = []
        for entry in able:
            variable = entry["variables"]["key_file"]
            if os.environ.get(variable, "").strip():
                self.entry, self.key = entry, Path(os.environ[variable].strip())
                break
            unset.append(variable)
        else:
            raise Stop("not configured: set " + " or ".join(unset))
        self.base, self.resource = self.entry["base_url"], self.entry["resource"]
        self._token, self._minted = None, 0.0

    def token(self) -> str:
        if self._token and time.time() - self._minted < TOKEN_LIFE:
            return self._token
        try:
            with self.key.open() as handle:
                client = handle.readline().strip()
        except OSError as exc:
            raise Stop(f"cannot read the client key file: {exc.strerror}") from None
        if not client or client.startswith("-----"):
            raise Stop("the key file does not start with the client's identifier")
        now = int(time.time())
        url = self.entry["token_url"]
        def b64(raw: bytes) -> bytes:
            return base64.urlsafe_b64encode(raw).rstrip(b"=")
        signed = b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode()) + b"." + b64(json.dumps(
            {"iss": client, "sub": client, "aud": url, "iat": now, "exp": now + 300,
             "jti": str(uuid.uuid4())}).encode())
        try:
            proc = subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(self.key)],
                                  input=signed, capture_output=True, timeout=30, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise Stop("the openssl command could not be run to sign the token request") from None
        if proc.returncode != 0 or not proc.stdout:
            raise Stop("openssl could not sign with the key in the key file")
        form = {"grant_type": "client_credentials",
                "client_assertion": (signed + b"." + b64(proc.stdout)).decode(),
                "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"}
        code, body = http("POST", url, {}, urllib.parse.urlencode(form).encode())
        token = body.get("access_token") if isinstance(body, dict) else None
        if code != 200 or not token:
            raise Stop(f"the client was refused a token (HTTP {code}); it may have expired. "
                       f"The operator: {self.entry.get('renew', 'renew the client')}")
        self._token, self._minted = token, time.time()
        return token

    def call(self, method: str, path: str, data: bytes | None = None,
             content_type: str | None = None) -> Any:
        headers = {"Authorization": f"Bearer {self.token()}"}
        if content_type:
            headers["Content-Type"] = content_type
        code, body = http(method, self.base + path, headers, data)
        if code == 403:
            raise Stop("HTTP 403: is this machine's address on the client's list, and is the "
                       "client's level high enough for this action?")
        if code != 200:
            detail = body.get("detail") or body.get("error") if isinstance(body, dict) else None
            raise Stop(f"the service answered HTTP {code}" + (f": {str(detail)[:200]}" if detail
                                                             else ""))
        return body

    def form(self, method: str, path: str, **fields: str) -> Any:
        return self.call(method, path, urllib.parse.urlencode(fields).encode(),
                         "application/x-www-form-urlencoded")

    def task(self, started: Any, wait: float) -> dict[str, Any]:
        """Poll the task a call returned until it ends; its result as a dict."""
        task_id = started.get("task_id") if isinstance(started, dict) else None
        if not task_id:
            raise Stop("the service started no task for the request")
        deadline = time.time() + wait
        while True:
            state = self.call("GET", f"/tasks/{task_id}")
            if str(state.get("status")).lower() not in RUNNING:
                break
            if time.time() > deadline:
                raise Stop(f"task {task_id} had not finished after {wait:.0f} s. What it started "
                           "may still be running or may still take effect: look before repeating it")
            time.sleep(2)
        result = state.get("result")
        try:
            return json.loads(result) if isinstance(result, str) else dict(result or {})
        except (ValueError, TypeError):
            raise Stop(f"task {task_id} ended {state.get('status')} with an unreadable result") from None

    def command(self, line: str, wait: float) -> tuple[int | None, str, str]:
        """Run one command line on a login node: (exit code, output, error output)."""
        result = self.task(self.form("POST", f"/utilities/command/{self.resource}",
                                     executable="bash -c " + shlex.quote(line)), wait)
        code = result.get("exit_code")
        if isinstance(code, str) and code.lstrip("-").isdigit():
            code = int(code)
        return (code if isinstance(code, int) else None, str(result.get("output") or ""),
                str(result.get("error") or ""))


def http(method: str, url: str, headers: dict[str, str], data: bytes | None) -> tuple[int, Any]:
    request = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/json", "User-Agent": AGENT, **headers})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as reply:
            code, text = reply.status, reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        code, text = exc.code, exc.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as exc:
        host = urllib.parse.urlsplit(url).netloc
        raise Stop(f"could not reach {host}: {getattr(exc, 'reason', exc)}. Inside an agent "
                   "sandbox the host may need allowing; this says nothing about the machine. If "
                   "the request was a submission, look at the queue before repeating it") from None
    try:
        return code, json.loads(text)
    except json.JSONDecodeError:
        return code, None


def absolute(path: str, what: str) -> str:
    if not path.startswith("/") or "\n" in path:
        raise Stop(f"{what} must be an absolute path on the machine, got {path!r}")
    return path


def remote_sha256(route: Route, path: str) -> str:
    code, out, err = route.command("sha256sum -- " + shlex.quote(path), 120)
    digest = out.split()[0] if out.split() else ""
    if code != 0 or len(digest) != 64:
        raise Stop(f"could not read a checksum of {path} on the machine: {err.strip()[:200] or out.strip()[:200]}")
    return digest


def do_run(args) -> int:
    guard = sibling("submission-guard.py")
    if guard.find_submission(args.command, guard.submit_commands()) is not None:
        raise Stop("refused: the command line invokes a scheduler submit command. A job is "
                   "submitted only with this tool's `submit`, which checks the script first")
    route = Route(args.root, args.machine, "command")
    code, out, err = route.command(args.command, args.wait)
    sys.stdout.write(out)
    if err:
        sys.stderr.write(err if err.endswith("\n") else err + "\n")
    print(f"[{args.machine}] remote exit {code}", file=sys.stderr)
    return 0 if code == 0 else 1


def do_put(args) -> int:
    remote = absolute(args.remote_path, "REMOTE_PATH")
    try:
        data = args.local.read_bytes()
    except OSError as exc:
        raise Stop(f"cannot read {args.local}: {exc.strerror}") from None
    route = Route(args.root, args.machine, "write")
    boundary = uuid.uuid4().hex
    name = remote.rsplit("/", 1)[1]
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
            f"filename=\"{name}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() \
        + data + f"\r\n--{boundary}--\r\n".encode()
    route.call("PUT", f"/utilities/upload/{route.resource}/{urllib.parse.quote(remote)}", body,
               f"multipart/form-data; boundary={boundary}")
    if args.executable:
        code, _, err = route.command("chmod u+x -- " + shlex.quote(remote), 120)
        if code != 0:
            raise Stop(f"uploaded, but chmod failed: {err.strip()[:200]}")
    there, here = remote_sha256(route, remote), sha256(data)
    if there != here:
        raise Stop(f"CHECKSUM MISMATCH after upload: local {here}, on the machine {there}")
    print(f"{here}  {remote}  (uploaded, checksum matches"
          + (", made executable" if args.executable else "; no execute permission was set") + ")")
    return 0


def do_get(args) -> int:
    route = Route(args.root, args.machine, "read")
    args.into.mkdir(parents=True, exist_ok=True)
    failed = 0
    for path in args.remote_path:
        absolute(path, "REMOTE_PATH")
        target = args.into / path.rsplit("/", 1)[1]
        if target.exists() and not args.overwrite:
            print(f"SKIPPED {path}: {target} exists (use --overwrite)")
            failed += 1
            continue
        try:
            # The service wants the path's own leading slash kept, so the address has two.
            reply = route.call("GET", f"/utilities/download/{route.resource}/"
                                      f"{urllib.parse.quote(path)}?binary=true")
        except Stop as stop:
            print(f"FAILED {path}: {stop}")
            failed += 1
            continue
        content = reply.get("file") if isinstance(reply, dict) else None
        if not isinstance(reply, dict) or str(reply.get("status")).upper() != "OK" or content is None:
            print(f"FAILED {path}: {str((reply or {}).get('error'))[:200]}")
            failed += 1
            continue
        data = base64.b64decode(content) if reply.get("is_binary", True) else content.encode()
        target.write_bytes(data)
        print(f"{sha256(data)}  {target}")
    if not failed:
        print("compare each checksum with the machine's (`run 'sha256sum FILE ...'`) before use")
    return 1 if failed else 0


FIELDS = ("jobid", "jobname", "state", "exitcode", "reason", "submit", "start", "end", "elapsed",
          "elapsedraw", "timelimit", "allocnodes", "account", "qos", "partition")


def do_job(args) -> int:
    route = Route(args.root, args.machine, "read")
    job = urllib.parse.quote(args.jobid, safe="")
    reply = route.call("GET", f"/compute/jobs/{route.resource}/{job}?sacct=true&cached=false")
    rows = reply.get("output") if isinstance(reply, dict) else None
    if not rows:
        raise Stop(f"no accounting record for job {args.jobid}: {str((reply or {}).get('error'))[:200]}")
    record = dict(rows[0])
    if str(record.get("state", "")).upper().startswith("PENDING"):
        queued = route.call("GET", f"/compute/jobs/{route.resource}/{job}?sacct=false&cached=false")
        if isinstance(queued, dict) and queued.get("output"):
            record["reason"] = queued["output"][0].get("reason")
    for field in FIELDS:
        if record.get(field) not in (None, "", "None"):
            print(f"{field:11} {record[field]}")
    try:
        hours = float(record["elapsedraw"]) * int(record["allocnodes"]) / 3600
        print(f"{'node_hours':11} {hours:.4f}  (elapsed x allocated nodes; the charge may differ)")
    except (KeyError, TypeError, ValueError):
        pass
    return 0


def do_submit(args) -> int:
    remote = absolute(args.remote_path, "--remote-path")
    script = args.script.resolve()
    if not script.is_file():
        raise Stop(f"no local script at {args.script}")
    guard = sibling("submission-guard.py")
    problems = guard.script_problems(script, args.machine, remote=True)
    if problems:
        raise Stop("submission refused for " + str(script) + ":\n" + "\n".join(
            f"  - {p}" for p in problems) + "\n  See conventions/batch-scripts.md, 'Review before "
            "submission', and conventions/remote-machines.md.")
    route = Route(args.root, args.machine, "submit")

    health = sibling("facility-health.py")
    record = (route.profile.get("remote_access") or {}).get("health")
    try:
        report = health.health(record, dt.datetime.now(dt.timezone.utc), TIMEOUT)
        health.show(args.machine, report)
        concern = None if report["healthy"] and not report["active"] else \
            "the facility does not read healthy, or has an active outage"
    except health.Unknown as unknown:
        print(f"{args.machine}: UNKNOWN\n  note: {unknown}")
        concern = "the facility's health could not be established"
    if concern and not args.operator_informed:
        raise Stop(f"submission refused: {concern}. Tell the operator what is printed above; "
                   "if they still want the job submitted, repeat with --operator-informed")

    here = guard.file_sha256(script)
    there = remote_sha256(route, remote)
    if here != there:
        raise Stop(f"submission refused: {remote} on the machine is not the script that was "
                   f"checked (local {here}, on the machine {there}). Upload it again with `put`")
    print(f"checked script and the copy on the machine match: {here}")
    if args.check_only:
        print("check only: every condition holds; nothing was submitted")
        return 0
    result = route.task(route.form("POST", f"/compute/jobs/{route.resource}", isPath="true",
                                   job=remote), 180)
    job = result.get("jobid")
    if str(result.get("status")).lower() != "ok" or not job:
        print(f"the machine did not accept the job: {str(result.get('error') or result)[:400]}",
              file=sys.stderr)
        return 1
    print(f"JOBID {job}")
    print("submitted. Append the reserved row to this machine's budget ledger now.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=HERE.parent, help="handbook root (for tests)")
    parser.add_argument("machine", help="machine profile name; there is no default")
    actions = parser.add_subparsers(dest="action", required=True)
    run = actions.add_parser("run", help="run one command line on a login node")
    run.add_argument("command", help="one command line, quoted as a single argument")
    run.add_argument("--wait", type=float, default=120, help="seconds to wait for it to end")
    put = actions.add_parser("put", help="upload one file and verify its checksum")
    put.add_argument("local", type=Path)
    put.add_argument("remote_path")
    put.add_argument("--executable", action="store_true", help="set the owner's execute bit")
    get = actions.add_parser("get", help="download small files")
    get.add_argument("remote_path", nargs="+")
    get.add_argument("--into", type=Path, required=True, help="local directory")
    get.add_argument("--overwrite", action="store_true")
    job = actions.add_parser("job", help="one job's accounting record")
    job.add_argument("jobid")
    submit = actions.add_parser("submit", help="submit a checked batch script by its path")
    submit.add_argument("script", type=Path, help="the local, checked copy")
    submit.add_argument("--remote-path", required=True, help="the same script on the machine")
    submit.add_argument("--operator-informed", action="store_true",
                        help="the operator was told what the health check printed")
    submit.add_argument("--check-only", action="store_true", help="check and do not submit")
    args = parser.parse_args()
    try:
        return {"run": do_run, "put": do_put, "get": do_get, "job": do_job,
                "submit": do_submit}[args.action](args)
    except Stop as stop:
        print(f"[{args.machine}] {stop}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
