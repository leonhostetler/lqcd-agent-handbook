#!/usr/bin/env python3
"""Act on a machine from elsewhere through a facility's IRI API. The machine is always named.

    remote-iri.py MACHINE job JOBID                 one job's state
    remote-iri.py MACHINE checksum REMOTE_PATH...   SHA-256 of files on the machine
    remote-iri.py MACHINE submit SCRIPT --remote-path /ABS/PATH   submit a batch script

Only what the facility's IRI API was seen to do is here. It has no call that runs a command,
and at ALCF its file-writing calls answer "not implemented", so files and commands go through
other route tools (machines/<name>/remote-access.md says which).

The IRI API takes a **job specification**, not a script. This tool never accepts one: it
builds the specification from the checked script's own scheduler directives, so the account,
queue, walltime and node count are stated once, in the file the checker and the dry-run
harness read. A directive it cannot translate is refused, not dropped. The specification is
printed in full before it is sent, and on `--check-only`.

`submit` refuses unless the local SCRIPT passes the batch-script checker and has a current
dry-run receipt modelled at a path on the machine, the copy at --remote-path has the same
SHA-256, and the facility reads healthy or `--operator-informed` is given. The budget ledger
is not read here: debit it when a job identifier is printed.

The token comes from the facility's token helper, located by an environment variable the
profile names. Nothing here prints a token, and nothing starts a login.

Exit status: 0 done; 1 the machine refused the job, or a file had no checksum; 2 refused, not
configured, or the route could not be used.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import remote_route  # noqa: E402
import runtime_data  # noqa: E402
from remote_route import Stop, absolute  # noqa: E402

AGENT = "lqcd-agent-handbook remote-iri"
CHECK = "token-helper"
WAITING = {"pending", "active", "running", "queued", "new"}
READ_ONLY = ("readonly", "read-only", "permission denied")
UNREACHED = ("connectionerror", "connection error", "connection refused", "name resolution",
             "could not resolve", "network is unreachable", "timed out")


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
            raise Stop(f"{machine} records no IRI route that may {need}; this tool does not "
                       "reach it")
        self.entry = routes[0]
        self.base = self.entry["base_url"]
        self._token, self._ids = None, None

    def token(self) -> str:
        if self._token:
            return self._token
        name = self.entry["variables"]["token_helper"]
        helper = os.environ.get(name, "").strip()
        if not helper:
            raise Stop(f"not configured: set {name}")
        try:
            proc = subprocess.run([helper, *self.entry["helper_arguments"]], capture_output=True,
                                  timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise Stop(f"the token helper at {helper} could not be run") from None
        token = proc.stdout.decode("utf-8", "replace").strip()
        if proc.returncode != 0 or not token or len(token.split()) != 1:
            said = (proc.stderr + proc.stdout).decode("utf-8", "replace").lower()
            if any(mark in said for mark in READ_ONLY):
                raise Stop("the token helper could not write its credential cache, which is "
                           "usual inside an agent sandbox; run this in the operator's own terminal")
            if any(mark in said.lower() for mark in UNREACHED):
                raise Stop("the token helper could not reach its service; inside an agent sandbox "
                           "the host may need allowing")
            raise Stop("the token helper gave no token; the login may have expired. The "
                       f"operator: {self.entry.get('renew', 'log in again')}")
        self._token = token
        return token

    def call(self, method: str, path: str, body: Any = None, auth: bool = True) -> Any:
        headers = {"Authorization": f"Bearer {self.token()}"} if auth else {}
        data = None
        if body is not None:
            data, headers["Content-Type"] = json.dumps(body).encode(), "application/json"
        code, reply = remote_route.http(method, self.base + path, headers, data, AGENT)
        if code in (401, 403):
            raise Stop(f"the API refused the call (HTTP {code}); the login may have expired")
        if code not in (200, 201):
            detail = reply.get("detail") if isinstance(reply, dict) else None
            raise Stop(f"the API answered HTTP {code}" + (f": {str(detail)[:300]}" if detail else ""))
        return reply

    def resource(self, role: str) -> str:
        """The API's identifier for the machine (`resource`) or its storage (`files_resource`)."""
        name = self.entry.get(role)
        if not name:
            raise Stop(f"the profile names no {role} for this route")
        if self._ids is None:
            listed = self.call("GET", "/status/resources", auth=False)
            self._ids = {str(r.get("name", "")).lower(): r.get("id") for r in listed or []
                         if isinstance(r, dict)}
        found = self._ids.get(str(name).lower())
        if not found:
            raise Stop(f"{name} is not in the facility's resource list")
        return urllib.parse.quote(str(found), safe="")

    def task(self, started: Any, wait: float = 120) -> dict[str, Any]:
        """A file call answers with a task; its failure arrives inside a completed reply."""
        task_id = started.get("task_id") if isinstance(started, dict) else None
        if not task_id:
            raise Stop("the API started no task for the request")
        deadline = time.time() + wait
        while True:
            state = self.call("GET", f"/task/{urllib.parse.quote(str(task_id), safe='')}")
            if str(state.get("status")).lower() not in WAITING:
                return state
            if time.time() > deadline:
                raise Stop(f"task {task_id} had not finished after {wait:.0f} s")
            time.sleep(3)

    def sha256(self, path: str) -> str:
        state = self.task(self.call("POST", f"/filesystem/checksum/{self.resource('files_resource')}",
                                    {"path": path}))
        result = state.get("result")
        found = re.search(r"\b[0-9a-f]{64}\b", json.dumps(result))
        if str(state.get("status")).lower() == "failed" or not found:
            error = result.get("error") if isinstance(result, dict) else result
            raise Stop(f"no checksum for {path}: {str(error)[:200]}")
        return found.group(0)


def seconds(walltime: str) -> int:
    parts = walltime.split(":")
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        raise Stop(f"cannot read the walltime {walltime!r}; write it as HH:MM:SS")
    total = 0
    for part in parts:
        total = total * 60 + int(part)
    if total <= 0:
        raise Stop("the walltime is zero")
    return total


def specification(script: Path, remote: str, job_directory: str, prefix: str) -> dict[str, Any]:
    """The job specification the script's own directives state, or Stop naming what they lack.

    Only what one accepted job used is translated. Everything else is refused: a directive
    silently left out of the specification would be a request the scheduler never saw.
    """
    seen: dict[str, str] = {}
    untranslated = []
    for number, line in enumerate(script.read_text().splitlines(), 1):
        if not line.startswith(prefix):
            if line.strip() and not line.lstrip().startswith("#"):
                break
            continue
        words = shlex.split(line[len(prefix):])
        i = 0
        while i < len(words):
            flag = words[i]
            value = words[i + 1] if i + 1 < len(words) else ""
            if flag in ("-A", "-q", "-N", "-o", "-e") and value:
                seen[flag] = value
            elif flag == "-l" and value:
                for item in value.split(","):
                    key, _, setting = item.partition("=")
                    if key in ("walltime", "filesystems") and setting:
                        seen[key] = setting
                    elif key == "select" and setting.isdigit():
                        seen[key] = setting
                    else:
                        untranslated.append(f"line {number}: -l {item}")
            else:
                untranslated.append(f"line {number}: {' '.join(words[i:])}")
                break
            i += 2
    problems = [f"cannot be carried into a job specification: {u}" for u in untranslated]
    needed = {"-A": "an account (-A)", "-q": "a queue (-q)", "walltime": "a walltime (-l walltime=)",
              "select": "a node count as a plain number (-l select=N)",
              "filesystems": "the filesystems (-l filesystems=)",
              "-o": "an output path (-o)", "-e": "an error path (-e)"}
    problems += [f"the script does not state {text}" for key, text in needed.items() if key not in seen]
    for key in ("-o", "-e"):
        if key in seen and not seen[key].startswith("/"):
            problems.append(f"{key} must be an absolute path on the machine: nothing remote can "
                            "read a job's home directory")
    if problems:
        raise Stop("submission refused: the job specification is built from the script's own "
                   f"'{prefix.strip()}' lines, and\n" + "\n".join(f"  - {p}" for p in problems)
                   + "\n  (join output and error by giving both paths; -j is not translated)")
    return {"executable": "/bin/bash", "arguments": ["-l", remote],
            "name": seen.get("-N") or script.stem, "directory": job_directory,
            "stdout_path": seen["-o"], "stderr_path": seen["-e"],
            "resources": {"node_count": int(seen["select"])},
            "attributes": {"duration": seconds(seen["walltime"]), "queue_name": seen["-q"],
                           "account": seen["-A"],
                           "custom_attributes": {"filesystems": seen["filesystems"]}}}


def do_job(args) -> int:
    route = Route(args.root, args.machine, "read")
    machine_id, job = route.resource("resource"), urllib.parse.quote(args.jobid, safe="")
    reply = None
    for historical in ("false", "true"):
        try:
            reply = route.call("GET", f"/compute/status/{machine_id}/{job}?historical={historical}")
            break
        except Stop as stop:
            last = stop
    if reply is None:
        raise last
    status = reply.get("status") or {}
    for field in ("state", "exit_code", "message"):
        if status.get(field) not in (None, ""):
            print(f"{field:11} {status[field]}")
    print("note        this API reports no times and no node count; read the scheduler's own "
          "record for the ledger")
    return 0


def do_checksum(args) -> int:
    route = Route(args.root, args.machine, "read")
    failed = 0
    for path in args.remote_path:
        try:
            print(f"{route.sha256(absolute(path, 'REMOTE_PATH'))}  {path}")
        except Stop as stop:
            print(f"FAILED {path}: {stop}")
            failed += 1
    return 1 if failed else 0


def do_submit(args) -> int:
    remote = absolute(args.remote_path, "--remote-path")
    script = remote_route.local_script_checked(args.script, args.machine)
    guard = remote_route.sibling("submission-guard.py")
    receipt = json.loads(script.with_name(script.name + ".dry-run-receipt.json").read_text())
    spec = specification(script, remote, receipt["positive"]["job_dir_as"],
                         guard.directive_prefix_for(args.machine))
    print("job specification, built from the script's directives:")
    print(json.dumps(spec, indent=2))
    route = Route(args.root, args.machine, "submit")
    if not remote_route.cleared_to_submit(args.machine, route.profile, script, remote, route.sha256,
                                          args.operator_informed, args.check_only):
        return 0
    try:
        reply = route.call("POST", f"/compute/job/{route.resource('resource')}", spec)
    except Stop as stop:
        print(f"the machine did not accept the job: {stop}\nA refused job is not created; if the "
              "reply was lost instead, look at the queue before repeating the submission.",
              file=sys.stderr)
        return 1
    job = reply.get("id") if isinstance(reply, dict) else None
    if not job:
        print("the API answered without a job identifier; look at the queue before repeating "
              "the submission", file=sys.stderr)
        return 1
    print(f"JOBID {job}")
    print("submitted. Append the reserved row to this machine's budget ledger now.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=HERE.parent, help="handbook root (for tests)")
    parser.add_argument("machine", help="machine profile name; there is no default")
    actions = parser.add_subparsers(dest="action", required=True)
    job = actions.add_parser("job", help="one job's state")
    job.add_argument("jobid")
    checksum = actions.add_parser("checksum", help="SHA-256 of files on the machine")
    checksum.add_argument("remote_path", nargs="+")
    remote_route.add_submit_arguments(actions.add_parser(
        "submit", help="submit a checked batch script through a generated job specification"))
    args = parser.parse_args()
    try:
        return {"job": do_job, "checksum": do_checksum, "submit": do_submit}[args.action](args)
    except Stop as stop:
        print(f"[{args.machine}] {stop}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
