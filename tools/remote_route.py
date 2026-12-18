"""What every route tool shares: refusals, HTTP, checksums, and the tests before a submission.

A route tool acts on a named machine through one facility service. The tests a remote
submission must pass live here once, so no route can submit with a weaker set
(conventions/remote-machines.md, ARCHITECTURE.md §remote-machines).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
TIMEOUT = 60


class Stop(Exception):
    """The action cannot proceed; the message is for the session and the operator."""


def sibling(filename: str):
    """Another tool in this directory, loaded by file name (their names carry hyphens)."""
    spec = importlib.util.spec_from_file_location(filename.replace("-", "_")[:-3], HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def absolute(path: str, what: str) -> str:
    if not path.startswith("/") or "\n" in path:
        raise Stop(f"{what} must be an absolute path on the machine, got {path!r}")
    return path


def http(method: str, url: str, headers: dict[str, str], data: bytes | None,
         agent: str, raw: bool = False) -> tuple[int, Any]:
    """Return (status, parsed JSON or None), or (status, bytes) when `raw`."""
    request = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "*/*" if raw else "application/json", "User-Agent": agent, **headers})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as reply:
            code, body = reply.status, reply.read()
    except urllib.error.HTTPError as exc:
        code, body = exc.code, exc.read()
    except (urllib.error.URLError, OSError) as exc:
        host = urllib.parse.urlsplit(url).netloc
        raise Stop(f"could not reach {host}: {getattr(exc, 'reason', exc)}. Inside an agent "
                   "sandbox the host may need allowing; this says nothing about the machine. If "
                   "the request was a submission, look at the queue before repeating it") from None
    if raw:
        return code, body
    try:
        return code, json.loads(body.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return code, None


def multipart(name: str, data: bytes) -> tuple[bytes, str]:
    """One file as a multipart form body, and its content type."""
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
            f"filename=\"{name}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() \
        + data + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def refuse_submit_command(line: str) -> None:
    guard = sibling("submission-guard.py")
    if guard.find_submission(line, guard.submit_commands()) is not None:
        raise Stop("refused: the command line invokes a scheduler submit command. A job is "
                   "submitted only with this tool's `submit`, which checks the script first")


def local_script_checked(script: Path, machine: str) -> Path:
    """The local copy, resolved, or Stop with every reason it may not be submitted."""
    script = script.resolve()
    if not script.is_file():
        raise Stop(f"no local script at {script}")
    problems = sibling("submission-guard.py").script_problems(script, machine, remote=True)
    if problems:
        raise Stop("submission refused for " + str(script) + ":\n" + "\n".join(
            f"  - {p}" for p in problems) + "\n  See conventions/batch-scripts.md, 'Review before "
            "submission', and conventions/remote-machines.md.")
    return script


def cleared_to_submit(machine: str, profile: dict[str, Any], script: Path, remote: str,
                      remote_sha256: Callable[[str], str], operator_informed: bool,
                      check_only: bool) -> bool:
    """Health, then the remote copy's checksum. True when the caller should now submit.

    `script` has already passed `local_script_checked`, which needs no service and so runs
    before the route is even configured.
    """
    health = sibling("facility-health.py")
    record = (profile.get("remote_access") or {}).get("health")
    try:
        report = health.health(record, dt.datetime.now(dt.timezone.utc), TIMEOUT)
        health.show(machine, report)
        concern = None if report["healthy"] and not report["active"] else \
            "the facility does not read healthy, or has an active outage"
    except health.Unknown as unknown:
        print(f"{machine}: UNKNOWN\n  note: {unknown}")
        concern = "the facility's health could not be established"
    if concern and not operator_informed:
        raise Stop(f"submission refused: {concern}. Tell the operator what is printed above; "
                   "if they still want the job submitted, repeat with --operator-informed")
    here = sha256(script.read_bytes())
    there = remote_sha256(remote)
    if here != there:
        raise Stop(f"submission refused: {remote} on the machine is not the script that was "
                   f"checked (local {here}, on the machine {there}). Upload it again with `put`")
    print(f"checked script and the copy on the machine match: {here}")
    if check_only:
        print("check only: every condition holds; nothing was submitted")
    return not check_only


def add_submit_arguments(parser) -> None:
    parser.add_argument("script", type=Path, help="the local, checked copy")
    parser.add_argument("--remote-path", required=True, help="the same script on the machine")
    parser.add_argument("--operator-informed", action="store_true",
                        help="the operator was told what the health check printed")
    parser.add_argument("--check-only", action="store_true", help="check and do not submit")
