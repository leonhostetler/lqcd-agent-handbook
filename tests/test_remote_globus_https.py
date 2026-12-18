#!/usr/bin/env python3
"""The Globus HTTPS route tool: files stay inside the tree the collection serves, an upload is
read back, and the borrowed interpreter's failures are told apart. The collection is a local
stand-in; no test contacts a facility."""
from __future__ import annotations

import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from support import interpreter_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TREE = "/synthetic/store/projects"
PRINTED_NEVER = "-".join(["stand", "in", "value"])


class _Collection(http.server.BaseHTTPRequestHandler):
    files: dict[str, bytes] = {}
    corrupt = False

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        path = urllib.parse.unquote(self.path)
        if self.headers.get("Authorization") != f"Bearer {PRINTED_NEVER}":
            self.send_response(401)
        elif self.command == "PUT":
            type(self).files[path] = body[:-1] if self.corrupt else body
            self.send_response(200)
            body = b""
        elif path in self.files:
            self.send_response(200)
            body = self.files[path]
        else:
            self.send_response(404)
            body = b""
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)

    do_GET = do_PUT = _handle  # noqa: N815

    def log_message(self, *args):
        pass


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Collection)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        _Collection.files, _Collection.corrupt = {}, False
        self.root = self.work / "handbook"
        shutil.copytree(ROOT / "tools", self.root / "tools")
        shutil.copytree(ROOT / "machines" / "aurora", self.root / "machines" / "aurora")
        projection = self.root / "tools/generated/machines/aurora.json"
        data = json.loads(projection.read_text())
        data["data"]["remote_access"] = {"access": [{
            "check": "token-helper", "label": "stand-in", "grants": ["read", "write"],
            "variables": {"token_helper": "LQCD_REMOTE_T_HELPER"},
            "files_url": f"http://127.0.0.1:{self.server.server_port}", "files_root": TREE,
            "files_token_call": "package.auth:authorizer", "files_collection": "store"}]}
        projection.write_text(json.dumps(data))
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("LQCD_REMOTE_")}
        self.interpreter(f'[ "$3 $4" = "package.auth:authorizer store" ] && echo "Bearer {PRINTED_NEVER}"')

    def interpreter(self, body):
        """A stand-in for the helper's Python: a program the helper's first line names."""
        fake = self.work / "fake-python"
        fake.write_text("#!/usr/bin/env bash\n" + body + "\n")
        fake.chmod(0o755)
        helper = self.work / "helper"
        helper.write_text(f"#!{fake}\n# the helper's own code\n")
        self.env["LQCD_REMOTE_T_HELPER"] = str(helper)

    def run_tool(self, *args):
        result = subprocess.run(
            [interpreter_for(), str(self.root / "tools/remote-globus-https.py"), "aurora", *args],
            text=True, capture_output=True, check=False, env=self.env, cwd=self.temp.name)
        self.assertNotIn(PRINTED_NEVER, result.stdout + result.stderr)
        return result

    def test_put_reads_back_and_get_returns_the_same_bytes(self):
        local = self.work / "a.bin"
        local.write_bytes(bytes(range(256)))
        result = self.run_tool("put", str(local), TREE + "/area/a b.bin")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_Collection.files["/area/a b.bin"], local.read_bytes())
        result = self.run_tool("get", TREE + "/area/a b.bin", TREE + "/area/none",
                               "--into", str(self.work / "back"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual((self.work / "back" / "a b.bin").read_bytes(), local.read_bytes())
        self.assertIn("FAILED", result.stdout)

    def test_an_upload_that_reads_back_differently_is_a_mismatch(self):
        local = self.work / "a.txt"
        local.write_text("content\n")
        _Collection.corrupt = True
        result = self.run_tool("put", str(local), TREE + "/a.txt")
        self.assertEqual(result.returncode, 2)
        self.assertIn("CHECKSUM MISMATCH", result.stderr)

    def test_a_path_outside_the_served_tree_is_refused_before_any_call(self):
        result = self.run_tool("get", "/synthetic/store/projectsX/a", "--into", str(self.work))
        self.assertEqual(result.returncode, 1)
        self.assertIn("outside", result.stdout)
        self.assertEqual(self.run_tool("put", str(self.work / "none"), "relative").returncode, 2)

    def test_the_interpreter_s_failures_are_told_apart(self):
        target = ("get", TREE + "/a", "--into", str(self.work / "x"))
        self.interpreter("echo 'attempt to write a readonly database' >&2; exit 1")
        self.assertIn("agent sandbox", self.run_tool(*target).stdout)
        self.interpreter("echo \"AttributeError: module has no attribute 'authorizer'\" >&2; exit 1")
        self.assertIn("files_token_call", self.run_tool(*target).stdout)
        self.interpreter("echo 'ConnectionError on request' >&2; exit 1")
        self.assertIn("could not reach its service", self.run_tool(*target).stdout)
        self.interpreter("echo 'login required' >&2; exit 1")
        self.assertIn("may have expired", self.run_tool(*target).stdout)
        self.env["LQCD_REMOTE_T_HELPER"] = str(self.work / "fake-python.missing")
        self.assertIn("cannot read the token helper", self.run_tool(*target).stdout)
        del self.env["LQCD_REMOTE_T_HELPER"]
        self.assertIn("set LQCD_REMOTE_T_HELPER", self.run_tool(*target).stdout)

    def test_a_refused_authorisation_is_reported(self):
        self.interpreter('echo "Bearer other"')
        local = self.work / "a.txt"
        local.write_text("content\n")
        result = self.run_tool("put", str(local), TREE + "/a.txt")
        self.assertEqual(result.returncode, 2)
        self.assertIn("HTTP 401", result.stderr)


if __name__ == "__main__":
    unittest.main()
