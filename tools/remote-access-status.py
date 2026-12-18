#!/usr/bin/env python3
"""Report, per machine, which recorded remote-access login works now. Read-only.

For each route in a machine profile's `remote_access.access` list this makes one
authenticated call that changes nothing and prints one of four states:

    works           the call was answered
    refused         the service or the login helper said no; the operator's to renew
    not configured  an environment variable the route needs is unset; the line names it
    could not check the check itself failed here (unreachable host, a credential cache this
                    process may not write, a missing program); says nothing about the login

Where a login lives is the operator's working state, so the profile names environment
variables and this tool reads the locations from them. A variable holds a location or a
name, never a secret. No token, key or reply body is printed, and no login is started.

    remote-access-status.py MACHINE [MACHINE ...]

Exit status: 0, every recorded route works; 1, at least one is refused; 2, none is refused
but at least one is not configured, could not be checked, or the machine records no route.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime_data  # noqa: E402

TIMEOUT = 30
AGENT = "lqcd-agent-handbook remote-access-status"
WORKS, REFUSED, UNSET, UNCHECKED = "works", "refused", "not configured", "could not check"
SANDBOX = "usual inside an agent sandbox; run this in the operator's own terminal"
READ_ONLY = ("readonly", "read-only", "permission denied")
UNREACHED = ("connectionerror", "connection error", "connection refused", "name resolution",
             "could not resolve", "network is unreachable", "timed out")


class Outcome(Exception):
    def __init__(self, state: str, detail: str):
        super().__init__(detail)
        self.state, self.detail = state, detail


def setting(route: dict[str, Any], role: str) -> str:
    name = route["variables"][role]
    value = os.environ.get(name, "").strip()
    if not value:
        raise Outcome(UNSET, f"set {name}")
    return value


def request(url: str, headers: dict[str, str], data: bytes | None = None) -> tuple[int, Any]:
    """Return (status, parsed JSON or None). An HTTP error status is a reply, not a failure."""
    req = urllib.request.Request(url, data=data, headers={"Accept": "application/json",
                                                          "User-Agent": AGENT, **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as reply:
            code, text = reply.status, reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        code, text = exc.code, exc.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as exc:
        host = urllib.parse.urlsplit(url).netloc
        raise Outcome(UNCHECKED, f"could not reach {host}: {getattr(exc, 'reason', exc)}; "
                                 "inside an agent sandbox the host may need allowing") from None
    try:
        return code, json.loads(text)
    except json.JSONDecodeError:
        return code, None


def program(path: str, *args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run([path, *args], input=stdin, capture_output=True, timeout=60,
                              check=False)
    except FileNotFoundError:
        raise Outcome(UNCHECKED, f"no program at {path}") from None
    except PermissionError:
        raise Outcome(UNCHECKED, f"{path} is not executable here") from None
    except subprocess.TimeoutExpired:
        raise Outcome(UNCHECKED, f"{Path(path).name} did not answer in 60 s") from None


def helper_failure(proc: subprocess.CompletedProcess, what: str) -> Outcome:
    """A helper that gave nothing: a cache it may not write is not a refused login."""
    text = proc.stderr.decode("utf-8", "replace") + proc.stdout.decode("utf-8", "replace")
    if any(mark in text.lower() for mark in READ_ONLY):
        return Outcome(UNCHECKED, f"{what} could not write its credential cache ({SANDBOX})")
    if any(mark in text.lower() for mark in UNREACHED):
        return Outcome(UNCHECKED, f"{what} could not reach its service; inside an agent sandbox "
                                  "the host may need allowing")
    return Outcome(REFUSED, f"{what} gave no usable answer; the login may have expired")


def answered(code: int, hint_403: str = "") -> str:
    if code == 200:
        return "one read-only call answered"
    if code in (401, 403):
        raise Outcome(REFUSED, f"HTTP {code}" + (f" ({hint_403})" if code == 403 and hint_403
                                                 else ""))
    raise Outcome(UNCHECKED, f"the service answered HTTP {code}")


def _b64(raw: bytes) -> bytes:
    return base64.urlsafe_b64encode(raw).rstrip(b"=")


def check_superfacility(route: dict[str, Any]) -> str:
    """A NERSC client key file: the client's identifier on line 1, its PEM key below."""
    key = Path(setting(route, "key_file"))
    try:
        with key.open() as handle:
            client = handle.readline().strip()
    except OSError as exc:
        raise Outcome(UNCHECKED, f"cannot read the key file: {exc.strerror}") from None
    if not client or client.startswith("-----"):
        raise Outcome(UNCHECKED, "the key file does not start with the client's identifier")
    now = int(time.time())
    claims = {"iss": client, "sub": client, "aud": route["token_url"], "iat": now,
              "exp": now + 300, "jti": str(uuid.uuid4())}
    signed = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode()) + b"." + _b64(
        json.dumps(claims).encode())
    proc = program("openssl", "dgst", "-sha256", "-sign", str(key), stdin=signed)
    if proc.returncode != 0 or not proc.stdout:
        raise Outcome(UNCHECKED, "openssl could not sign with the key in the key file")
    form = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_assertion": (signed + b"." + _b64(proc.stdout)).decode(),
        "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
    }).encode()
    code, body = request(route["token_url"], {}, form)
    token = body.get("access_token") if isinstance(body, dict) else None
    if code != 200 or not token:
        why = body.get("error") if isinstance(body, dict) else None
        raise Outcome(REFUSED, f"no token, HTTP {code}" + (f": {str(why)[:60]}" if why else "")
                      + "; the client may have expired")
    code, _ = request(route["base_url"] + "/account/projects",
                      {"Authorization": f"Bearer {token}"})
    return answered(code, "is this machine's address on the client's list?")


def check_token_helper(route: dict[str, Any]) -> str:
    """A facility's token helper: it prints a token, which goes into one call."""
    helper = setting(route, "token_helper")
    proc = program(helper, *route["helper_arguments"])
    token = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0 or not token or len(token.split()) != 1:
        raise helper_failure(proc, "the token helper")
    code, _ = request(route["base_url"] + "/account/projects",
                      {"Authorization": f"Bearer {token}"})
    return answered(code)


def check_tapis(route: dict[str, Any]) -> str:
    """A stored Tapis login: client.json and credential.json, or a file named token."""
    folder, system = Path(setting(route, "login_directory")), setting(route, "system")
    base = route["base_url"]
    token = None
    try:
        if (folder / "credential.json").is_file() and (folder / "client.json").is_file():
            stored = json.loads((folder / "credential.json").read_text())
            client = json.loads((folder / "client.json").read_text())
            ask = json.dumps({"grant_type": "refresh_token",
                              "refresh_token": stored["refresh_token"]["refresh_token"],
                              "client_id": client["client_id"],
                              "client_key": client["client_key"]}).encode()
            code, body = request(base + "/v3/oauth2/tokens",
                                 {"Content-Type": "application/json"}, ask)
            if code != 200:
                raise Outcome(REFUSED, f"the stored login was not renewed, HTTP {code}")
            token = body["result"]["access_token"]["access_token"]
        elif (folder / "token").is_file():
            token = (folder / "token").read_text().strip()
    except (OSError, ValueError, KeyError, TypeError):
        raise Outcome(UNCHECKED, "the stored login could not be read as recorded") from None
    if not token:
        raise Outcome(UNCHECKED, "the login directory holds no stored login")
    code, _ = request(f"{base}/v3/systems/{urllib.parse.quote(system, safe='')}",
                      {"X-Tapis-Token": token})
    if code == 404:
        raise Outcome(REFUSED, "the login works but the named system was not found")
    detail = answered(code)
    if "command_app" not in route["variables"]:
        return detail
    # Commands and submission go through an app the operator created; without it they fail
    # only when first used, so its absence is reported here.
    name = route["variables"]["command_app"]
    app = os.environ.get(name, "").strip()
    if not app:
        raise Outcome(UNSET, f"the login and the system work; set {name} for commands and "
                             "submission")
    ident, _, version = app.partition(":")
    if not ident or not version:
        raise Outcome(UNCHECKED, f"{name} must hold ID:VERSION")
    code, body = request(f"{base}/v3/apps/{urllib.parse.quote(ident, safe='')}/"
                         f"{urllib.parse.quote(version, safe='')}", {"X-Tapis-Token": token})
    if code == 404:
        raise Outcome(REFUSED, f"the login works but the command app named in {name} was not "
                               "found; commands and submission will fail")
    answered(code)
    result = body.get("result") if isinstance(body, dict) else None
    if isinstance(result, dict) and result.get("enabled") is False:
        raise Outcome(REFUSED, "the login works but the command app is disabled")
    return detail + "; the command app exists"


def check_globus(route: dict[str, Any]) -> str:
    """A sign-in with the facility's identity in the Globus command-line client's session."""
    cli, domain = setting(route, "cli"), route["identity_domain"]
    table, raw = program(cli, "session", "show"), program(cli, "session", "show", "-F", "json")
    if table.returncode != 0 or raw.returncode != 0:
        raise helper_failure(table if table.returncode else raw, "the Globus client")
    try:
        times = {key: value["auth_time"]
                 for key, value in json.loads(raw.stdout)["authentications"].items()}
    except (ValueError, KeyError, TypeError):
        raise helper_failure(raw, "the Globus client") from None
    when = None
    for line in table.stdout.decode("utf-8", "replace").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 2 and cells[0].endswith("@" + domain) and cells[1] in times:
            when = dt.datetime.fromtimestamp(times[cells[1]], dt.timezone.utc)
    if when is None:
        raise Outcome(REFUSED, f"no sign-in with an identity at {domain} in the session")
    detail = f"signed in {when:%Y-%m-%d %H:%M} UTC"
    days = route.get("sign_in_lifetime_days")
    if days:
        left = when + dt.timedelta(days=days) - dt.datetime.now(dt.timezone.utc)
        if left.total_seconds() <= 0:
            raise Outcome(REFUSED, f"{detail}, which is past the {days}-day limit")
        detail += f"; about {left.total_seconds() / 3600:.0f} h left of {days} days"
    return detail


CHECKS = {"nersc-superfacility-client": check_superfacility,
          "token-helper": check_token_helper,
          "tapis-login": check_tapis,
          "globus-sign-in": check_globus}


def check(route: dict[str, Any]) -> tuple[str, str]:
    kind = route.get("check")
    if kind not in CHECKS:
        return UNCHECKED, f"this tool does not know the check {kind!r}"
    try:
        return WORKS, CHECKS[kind](route)
    except Outcome as outcome:
        return outcome.state, outcome.detail


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("machine", nargs="+", help="machine profile name")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="handbook root (for tests)")
    args = parser.parse_args()
    states: set[str] = set()
    for name in args.machine:
        try:
            profile = runtime_data.machine(args.root, name)
        except runtime_data.RuntimeDataError as exc:
            print(f"{name}: {UNCHECKED}: {exc}")
            states.add(UNCHECKED)
            continue
        routes = ((profile or {}).get("remote_access") or {}).get("access") or []
        if not routes:
            print(f"{name}: no remote-access route is recorded"
                  + ("" if profile else "; the handbook has no profile for it"))
            states.add(UNCHECKED)
            continue
        print(f"{name}:")
        for route in routes:
            state, detail = check(route)
            states.add(state)
            print(f"  {state:15} {route['label']}: {detail}")
            if state == REFUSED and route.get("renew"):
                print(f"  {'':15} to renew, the operator: {route['renew']}")
    return 1 if REFUSED in states else 2 if states - {WORKS} else 0


if __name__ == "__main__":
    sys.exit(main())
