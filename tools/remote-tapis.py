#!/usr/bin/env python3
"""Act on a TACC machine from elsewhere through Tapis. The machine is always named.

    remote-tapis.py MACHINE run 'COMMAND'              run a command on a login node
    remote-tapis.py MACHINE put LOCAL REMOTE_PATH      upload one file and verify its checksum
    remote-tapis.py MACHINE get REMOTE_PATH... --into DIR   download files
    remote-tapis.py MACHINE job JOBID                  one Slurm job's accounting record
    remote-tapis.py MACHINE submit SCRIPT --remote-path /ABS/PATH   submit a batch script by path

Tapis reaches the machine through a **system** and runs commands only as an **app**. Both are
the operator's: a private system that logs in with TACC's key service, and an app on it that
runs the command it is given (machines/<name>/remote-access.md says what the app must be). The
profile names the environment variables that hold their names and the stored login's
location. Nothing here prints a token, and nothing starts a login.

Paths are the machine's absolute paths. Files move through Tapis Files, which sees only what
lies under the system's root directory; a path outside it is refused, not guessed at.

`run` costs one Tapis job, a minute or more, so put several steps in one command and read
logs with `get`. Tapis reports a finished job whatever the command returned and folds error
output into standard output, so this tool carries the command's own exit status back.

`submit` refuses unless the local SCRIPT passes the batch-script checker and has a current
dry-run receipt modelled at a path on the machine, the copy at --remote-path has the same
SHA-256, and the facility reads healthy or `--operator-informed` is given. `--check-only`
stops before submitting. `run` refuses a command line that invokes a scheduler submit
command. The budget ledger is not read here: debit it when a job number is printed.

Exit status: 0 done (`run`: the remote command exited 0); 1 the remote command or the
submission failed on the machine; 2 refused, not configured, or the route could not be used.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shlex
import sys
import time
import urllib.parse
import uuid
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import remote_route  # noqa: E402
import runtime_data  # noqa: E402
from remote_route import Stop, absolute, sha256  # noqa: E402

AGENT = "lqcd-agent-handbook remote-tapis"
CHECK = "tapis-login"
ENDED = {"FINISHED", "FAILED", "CANCELLED"}
SACCT = ("JobID,JobName,State,ExitCode,Reason,Submit,Start,End,Elapsed,ElapsedRaw,Timelimit,"
         "AllocNodes,Account,QOS,Partition")


class Route:
    def __init__(self, root: Path, machine: str, need: str):
        try:
            profile = runtime_data.machine(root, machine)
        except runtime_data.RuntimeDataError as exc:
            raise Stop(str(exc)) from None
        if profile is None:
            raise Stop(f"the handbook has no profile for {machine}")
        self.profile = profile
        routes = [r for r in (profile.get("remote_access") or {}).get("access") or []
                  if r.get("check") == CHECK and need in (r.get("grants") or [])]
        if not routes:
            raise Stop(f"{machine} records no Tapis route that may {need}; this tool does not "
                       "reach it")
        self.entry = routes[0]
        self.base = self.entry["base_url"]
        self.folder = Path(self.setting("login_directory"))
        self.system = self.setting("system")
        self._token, self._root = None, None

    def setting(self, role: str) -> str:
        name = self.entry["variables"].get(role)
        value = os.environ.get(name or "", "").strip()
        if not name or not value:
            raise Stop(f"not configured: set {name}" if name else
                       f"the profile names no variable for {role}")
        return value

    def token(self) -> str:
        if self._token:
            return self._token
        try:
            if (self.folder / "credential.json").is_file() and (self.folder / "client.json").is_file():
                stored = json.loads((self.folder / "credential.json").read_text())
                client = json.loads((self.folder / "client.json").read_text())
                ask = json.dumps({"grant_type": "refresh_token",
                                  "refresh_token": stored["refresh_token"]["refresh_token"],
                                  "client_id": client["client_id"],
                                  "client_key": client["client_key"]}).encode()
                code, body = remote_route.http("POST", self.base + "/v3/oauth2/tokens",
                                               {"Content-Type": "application/json"}, ask, AGENT)
                if code != 200:
                    raise Stop(f"the stored Tapis login was not renewed (HTTP {code}); the "
                               "operator's to make again")
                self._token = body["result"]["access_token"]["access_token"]
            elif (self.folder / "token").is_file():
                self._token = (self.folder / "token").read_text().strip()
        except (OSError, ValueError, KeyError, TypeError):
            raise Stop("the stored Tapis login could not be read as recorded") from None
        if not self._token:
            raise Stop("the login directory holds no stored login")
        return self._token

    def call(self, method: str, path: str, body: Any = None, data: bytes | None = None,
             content_type: str | None = None, raw: bool = False) -> Any:
        headers = {"X-Tapis-Token": self.token()}
        if body is not None:
            data, content_type = json.dumps(body).encode(), "application/json"
        if content_type:
            headers["Content-Type"] = content_type
        code, reply = remote_route.http(method, self.base + path, headers, data, AGENT, raw=raw)
        if code in (401, 403):
            raise Stop(f"Tapis refused the call (HTTP {code}); the login or the system's "
                       "credential may have expired")
        if code != 200:
            message = reply.get("message") if isinstance(reply, dict) else None
            raise Stop(f"Tapis answered HTTP {code}" + (f": {str(message)[:200]}" if message else ""))
        return reply if raw else (reply or {}).get("result")

    def root(self) -> str:
        if self._root is None:
            found = (self.call("GET", f"/v3/systems/{urllib.parse.quote(self.system, safe='')}")
                     or {}).get("rootDir")
            if not isinstance(found, str) or not found.startswith("/"):
                raise Stop("the Tapis system reports no absolute root directory")
            self._root = found.rstrip("/") or "/"
        return self._root

    def within(self, path: str) -> str:
        """A machine path as Tapis Files names it: relative to the system's root."""
        root = self.root()
        if root != "/" and not (path == root or path.startswith(root + "/")):
            raise Stop(f"{path} is outside the Tapis system's root directory, so Tapis Files "
                       "cannot reach it; use a path under that root, or `run` for a read")
        relative = path[len(root):].lstrip("/") if root != "/" else path.lstrip("/")
        return f"{urllib.parse.quote(self.system, safe='')}/{urllib.parse.quote(relative)}"

    def read(self, path: str) -> bytes:
        return self.call("GET", "/v3/files/content/" + self.within(path), raw=True)

    def command(self, line: str, minutes: int) -> tuple[int | None, str]:
        """Run one command line in a login shell: (its exit status, its output)."""
        app = self.setting("command_app")
        name, _, version = app.partition(":")
        if not version:
            raise Stop("the command app's variable must hold ID:VERSION")
        mark = f"__lqcd_exit_{uuid.uuid4().hex}__"
        wrapped = f"( {line}\n)\nprintf '\\n{mark}=%s\\n' \"$?\"\n"
        job = self.call("POST", "/v3/jobs/submit", {
            "name": "handbook-command", "appId": name, "appVersion": version,
            "maxMinutes": minutes, "parameterSet": {"appArgs": [
                {"name": "command", "arg": base64.b64encode(wrapped.encode()).decode()}]}})
        job_id = (job or {}).get("uuid")
        if not job_id:
            raise Stop("Tapis started no job for the command")
        deadline = time.time() + minutes * 60 + 400
        status = None
        while time.time() < deadline:
            status = (self.call("GET", f"/v3/jobs/{job_id}/status") or {}).get("status")
            if status in ENDED:
                break
            time.sleep(6)
        else:
            raise Stop(f"Tapis job {job_id} had not ended after {minutes} min and more. What it "
                       "started may still be running: look before repeating it")
        folder = (self.call("GET", f"/v3/jobs/{job_id}") or {}).get("execSystemOutputDir")
        try:
            text = self.call("GET", "/v3/files/content/" + urllib.parse.quote(self.system, safe="")
                             + "/" + urllib.parse.quote(str(folder).strip("/") + "/tapisjob.out"),
                             raw=True).decode("utf-8", "replace")
        except Stop as stop:
            raise Stop(f"Tapis job {job_id} ended {status} and its output could not be read: "
                       f"{stop}") from None
        found = re.search(rf"\n?{mark}=(\d+)\n?", text)
        if not found:
            return None, text
        return int(found.group(1)), text[:found.start()] + text[found.end():]


def run_or_stop(route: Route, line: str, minutes: int, what: str) -> str:
    code, out = route.command(line, minutes)
    if code != 0:
        raise Stop(f"{what} failed on the machine (exit {code}): {out.strip()[-300:]}")
    return out


def do_run(args) -> int:
    remote_route.refuse_submit_command(args.command)
    route = Route(args.root, args.machine, "command")
    code, out = route.command(args.command, args.minutes)
    sys.stdout.write(out)
    print(f"[{args.machine}] remote exit {code if code is not None else 'unknown: the command did not run to its end'}",
          file=sys.stderr)
    return 0 if code == 0 else 1


def do_put(args) -> int:
    remote = absolute(args.remote_path, "REMOTE_PATH")
    try:
        data = args.local.read_bytes()
    except OSError as exc:
        raise Stop(f"cannot read {args.local}: {exc.strerror}") from None
    route = Route(args.root, args.machine, "write")
    body, content_type = remote_route.multipart(remote.rsplit("/", 1)[1], data)
    route.call("POST", "/v3/files/ops/" + route.within(remote), data=body,
               content_type=content_type)
    there, here = sha256(route.read(remote)), sha256(data)
    if there != here:
        raise Stop(f"CHECKSUM MISMATCH after upload: local {here}, on the machine {there}")
    if args.executable:
        run_or_stop(route, "chmod u+x -- " + shlex.quote(remote), 3, "chmod")
    print(f"{here}  {remote}  (uploaded, read back, checksum matches"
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
            data = route.read(path)
        except Stop as stop:
            print(f"FAILED {path}: {stop}")
            failed += 1
            continue
        target.write_bytes(data)
        print(f"{sha256(data)}  {target}")
    if not failed:
        print("compare each checksum with the machine's (`run 'sha256sum FILE ...'`) before use")
    return 1 if failed else 0


def do_job(args) -> int:
    if not re.fullmatch(r"[0-9]+(_[0-9]+)?", args.jobid):
        raise Stop(f"{args.jobid!r} is not a Slurm job number")
    route = Route(args.root, args.machine, "command")
    out = run_or_stop(route, f"sacct -j {args.jobid} -X -n -P --format={SACCT}", 3, "sacct")
    rows = [line.split("|") for line in out.splitlines() if line.count("|") == SACCT.count(",")]
    if not rows:
        raise Stop(f"no accounting record for job {args.jobid}")
    record = dict(zip(SACCT.lower().split(","), rows[0]))
    for field, value in record.items():
        if value not in ("", "None"):
            print(f"{field:11} {value}")
    try:
        hours = float(record["elapsedraw"]) * int(record["allocnodes"]) / 3600
        print(f"{'node_hours':11} {hours:.4f}  (elapsed x allocated nodes; the charge may differ)")
    except (KeyError, ValueError):
        pass
    return 0


def do_submit(args) -> int:
    remote = absolute(args.remote_path, "--remote-path")
    script = remote_route.local_script_checked(args.script, args.machine)
    route = Route(args.root, args.machine, "submit")
    if not remote_route.cleared_to_submit(args.machine, route.profile, script, remote,
                                          lambda path: sha256(route.read(path)),
                                          args.operator_informed, args.check_only):
        return 0
    submit = remote_route.sibling("submission-guard.py").submit_command_for(args.machine)
    code, out = route.command(f"{submit} {shlex.quote(remote)}", 3)
    found = re.search(r"Submitted batch job (\d+)", out)
    if code != 0 or not found:
        print(f"the machine did not accept the job (exit {code}): {out.strip()[-400:]}\n"
              "If the exit status is unknown, look at the queue before repeating the submission.",
              file=sys.stderr)
        return 1
    print(f"JOBID {found.group(1)}")
    print("submitted. Append the reserved row to this machine's budget ledger now.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=HERE.parent, help="handbook root (for tests)")
    parser.add_argument("machine", help="machine profile name; there is no default")
    actions = parser.add_subparsers(dest="action", required=True)
    run = actions.add_parser("run", help="run one command line on a login node")
    run.add_argument("command", help="one command line, quoted as a single argument")
    run.add_argument("--minutes", type=int, default=3, help="the Tapis job's time limit")
    put = actions.add_parser("put", help="upload one file and verify its checksum")
    put.add_argument("local", type=Path)
    put.add_argument("remote_path")
    put.add_argument("--executable", action="store_true", help="set the owner's execute bit")
    get = actions.add_parser("get", help="download files")
    get.add_argument("remote_path", nargs="+")
    get.add_argument("--into", type=Path, required=True, help="local directory")
    get.add_argument("--overwrite", action="store_true")
    job = actions.add_parser("job", help="one Slurm job's accounting record")
    job.add_argument("jobid")
    remote_route.add_submit_arguments(actions.add_parser(
        "submit", help="submit a checked batch script by its path"))
    args = parser.parse_args()
    try:
        return {"run": do_run, "put": do_put, "get": do_get, "job": do_job,
                "submit": do_submit}[args.action](args)
    except Stop as stop:
        print(f"[{args.machine}] {stop}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
