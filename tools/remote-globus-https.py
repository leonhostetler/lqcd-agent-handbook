#!/usr/bin/env python3
"""Move files to and from a machine's storage over a Globus collection's HTTPS address.

    remote-globus-https.py MACHINE put LOCAL REMOTE_PATH        upload one file, read it back
    remote-globus-https.py MACHINE get REMOTE_PATH... --into DIR   download files

For a machine whose facility API cannot write a file. Paths are the machine's absolute paths;
the collection serves one directory tree, named in the profile, and a path outside it is
refused, not guessed at.

**How the token is obtained is the fragile part.** The facility's token helper can print
tokens for its API but not for a collection's HTTPS address. Its Python package can, so this
tool reads which interpreter the helper program runs under and asks that interpreter for the
authorisation header, through the function the profile names. That function is the helper's
own and may change; when it does, the failure says so and the profile is where to correct it.
This tool itself imports only the standard library. Nothing here prints a token, and nothing
starts a login.

Exit status: 0 done; 1 a file failed; 2 refused, not configured, or the route could not be used.
"""
from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import remote_route  # noqa: E402
import runtime_data  # noqa: E402
from remote_route import Stop, absolute, sha256  # noqa: E402

AGENT = "lqcd-agent-handbook remote-globus-https"
READ_ONLY = ("readonly", "read-only", "permission denied")
UNREACHED = ("connectionerror", "connection error", "connection refused", "name resolution",
             "could not resolve", "network is unreachable", "timed out")
ASK = ("import importlib, sys\n"
       "module, name = sys.argv[1].split(':')\n"
       "print(getattr(importlib.import_module(module), name)(sys.argv[2])"
       ".get_authorization_header())\n")


class Route:
    def __init__(self, root: Path, machine: str, need: str):
        try:
            profile = runtime_data.machine(root, machine)
        except runtime_data.RuntimeDataError as exc:
            raise Stop(str(exc)) from None
        if profile is None:
            raise Stop(f"the handbook has no profile for {machine}")
        routes = [r for r in (profile.get("remote_access") or {}).get("access") or []
                  if r.get("files_url") and need in (r.get("grants") or [])]
        if not routes:
            raise Stop(f"{machine} records no collection HTTPS address that may {need}; this "
                       "tool does not reach it")
        self.entry = routes[0]
        self.url = self.entry["files_url"].rstrip("/")
        self.tree = self.entry["files_root"].rstrip("/")
        self._header = None

    def header(self) -> str:
        if self._header:
            return self._header
        name = self.entry["variables"]["token_helper"]
        helper = os.environ.get(name, "").strip()
        if not helper:
            raise Stop(f"not configured: set {name}")
        try:
            with open(helper, "rb") as handle:
                first = handle.readline().decode("utf-8", "replace").strip()
        except OSError as exc:
            raise Stop(f"cannot read the token helper at {helper}: {exc.strerror}") from None
        if not first.startswith("#!"):
            raise Stop("the token helper is not a script with an interpreter line, so its "
                       "Python cannot be found")
        try:
            proc = subprocess.run([*shlex.split(first[2:]), "-c", ASK,
                                   self.entry["files_token_call"], self.entry["files_collection"]],
                                  capture_output=True, timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise Stop("the token helper's interpreter could not be run") from None
        header = proc.stdout.decode("utf-8", "replace").strip()
        if proc.returncode != 0 or len(header.split()) != 2:
            said = (proc.stderr + proc.stdout).decode("utf-8", "replace")
            if any(mark in said.lower() for mark in READ_ONLY):
                raise Stop("the token helper could not write its credential cache, which is "
                           "usual inside an agent sandbox; run this in the operator's own terminal")
            if "ImportError" in said or "ModuleNotFoundError" in said or "AttributeError" in said:
                raise Stop(f"the helper's package no longer offers {self.entry['files_token_call']}; "
                           "correct files_token_call in the machine profile")
            if any(mark in said.lower() for mark in UNREACHED):
                raise Stop("the token helper could not reach its service; inside an agent sandbox "
                           "the host may need allowing")
            raise Stop("the token helper gave no authorisation for the collection; the login or "
                       f"its transfer consent may have expired. The operator: "
                       f"{self.entry.get('files_renew', 'log in again with the transfer consent')}")
        self._header = header
        return header

    def address(self, path: str) -> str:
        if not path.startswith(self.tree + "/"):
            raise Stop(f"{path} is outside {self.tree}, the tree this collection serves")
        return self.url + urllib.parse.quote(path[len(self.tree):])

    def read(self, path: str) -> bytes:
        code, data = remote_route.http("GET", self.address(path),
                                       {"Authorization": self.header()}, None, AGENT, raw=True)
        if code != 200:
            raise Stop(f"HTTP {code}" + (" (login or consent refused)" if code in (401, 403) else ""))
        return data

    def write(self, path: str, data: bytes) -> None:
        code, _ = remote_route.http("PUT", self.address(path), {
            "Authorization": self.header(), "Content-Type": "application/octet-stream"},
            data, AGENT, raw=True)
        if code // 100 != 2:
            raise Stop(f"the upload was refused, HTTP {code}"
                       + (" (login or consent refused)" if code in (401, 403) else ""))


def do_put(args) -> int:
    remote = absolute(args.remote_path, "REMOTE_PATH")
    try:
        data = args.local.read_bytes()
    except OSError as exc:
        raise Stop(f"cannot read {args.local}: {exc.strerror}") from None
    route = Route(args.root, args.machine, "write")
    route.write(remote, data)
    there, here = sha256(route.read(remote)), sha256(data)
    if there != here:
        raise Stop(f"CHECKSUM MISMATCH after upload: local {here}, read back {there}")
    print(f"{here}  {remote}  (uploaded, read back, checksum matches; no execute permission "
          "is set)")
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
        print("compare each checksum with one computed on the machine before use")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=HERE.parent, help="handbook root (for tests)")
    parser.add_argument("machine", help="machine profile name; there is no default")
    actions = parser.add_subparsers(dest="action", required=True)
    put = actions.add_parser("put", help="upload one file and read it back")
    put.add_argument("local", type=Path)
    put.add_argument("remote_path")
    get = actions.add_parser("get", help="download files")
    get.add_argument("remote_path", nargs="+")
    get.add_argument("--into", type=Path, required=True, help="local directory")
    get.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        return {"put": do_put, "get": do_get}[args.action](args)
    except Stop as stop:
        print(f"[{args.machine}] {stop}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
