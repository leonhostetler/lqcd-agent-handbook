#!/usr/bin/env python3
"""The Tapis route tool: the command's own exit status comes back, files stay inside the
system's root, and a submission passes the same tests as on every other route. The service is
a local stand-in; no test contacts a facility."""
from __future__ import annotations

import base64
import http.server
import json
import os
import re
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
SYSTEM_ROOT = "/synthetic/scratch/owner/area"
REMOTE_DIR = SYSTEM_ROOT + "/trial"

CLEAN = """#!/usr/bin/env bash
#SBATCH -A PLACEHOLDER_ACCOUNT
#SBATCH --chdir={jobdir}
#SBATCH --output={jobdir}/job.out
#SBATCH -N 1
#SBATCH -p gh-dev
#SBATCH -t 00:05:00
set -euo pipefail
here=$(pwd -P)
[ -r "$here/inputs/job.in" ] || exit 1
grep -q "^mass 0.1$" inputs/job.in || exit 1
ibrun ./app inputs/job.in
"""


class _Tapis(http.server.BaseHTTPRequestHandler):
    files: dict[str, bytes] = {}
    commands: list[str] = []
    jobs: dict[str, str] = {}
    sbatch_ok = True

    def _reply(self, code, body, raw=False):
        data = body if raw else json.dumps(body).encode()
        self.send_response(code)
        self.end_headers()
        self.wfile.write(data)

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path == "/v3/oauth2/tokens":
            return self._reply(200, {"result": {"access_token": {"access_token": "stand-in"}}})
        if self.headers.get("X-Tapis-Token") != "stand-in":
            return self._reply(401, {"message": "no"})
        if path == "/v3/systems/mine":
            return self._reply(200, {"result": {"rootDir": SYSTEM_ROOT}})
        if path == "/v3/jobs/submit":
            ask = json.loads(body)
            line = base64.b64decode(ask["parameterSet"]["appArgs"][0]["arg"]).decode()
            type(self).commands.append(line)
            mark = re.search(r"__lqcd_exit_[0-9a-f]+__", line).group(0)
            inner = line.split("\n)\n", 1)[0][2:]
            if inner.startswith("sbatch "):
                out, code = ("Submitted batch job 777\n", 0) if self.sbatch_ok else \
                    ("sbatch: error: invalid account\n", 1)
            elif inner.startswith("sacct "):
                out, code = "777|name|COMPLETED|0:0||s|s|e|00:30:00|1800|01:00:00|2|acct|q|p\n", 0
            elif "vanish" in inner:
                number = str(len(self.jobs) + 1)
                type(self).files[f"mine/jobs/{number}/output/tapisjob.out"] = b"cut short\n"
                type(self).jobs[number] = "FAILED"
                return self._reply(200, {"result": {"uuid": number}})
            else:
                out, code = "ran\nerr\n", 3 if "fail" in inner else 0
            number = str(len(self.jobs) + 1)
            type(self).files[f"mine/jobs/{number}/output/tapisjob.out"] = \
                (out + f"\n{mark}={code}\n").encode()
            type(self).jobs[number] = "FINISHED"          # whatever the command returned
            return self._reply(200, {"result": {"uuid": number}})
        if path.startswith("/v3/jobs/") and path.endswith("/status"):
            return self._reply(200, {"result": {"status": self.jobs[path.split("/")[3]]}})
        if path.startswith("/v3/jobs/"):
            number = path.split("/")[3]
            return self._reply(200, {"result": {"execSystemOutputDir": f"jobs/{number}/output",
                                                "remoteResultInfo": "0"}})
        if path.startswith("/v3/files/content/"):
            name = path[len("/v3/files/content/"):]
            if name not in self.files:
                return self._reply(404, {"message": "not found"})
            return self._reply(200, self.files[name], raw=True)
        if path.startswith("/v3/files/ops/") and self.command == "POST":
            payload = body.split(b"\r\n\r\n", 1)[1].rsplit(b"\r\n--", 1)[0]
            type(self).files[path[len("/v3/files/ops/"):]] = payload
            return self._reply(200, {"result": None})
        return self._reply(404, {"message": "no such call"})

    do_GET = do_POST = _handle  # noqa: N815

    def log_message(self, *args):
        pass


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        work = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Tapis)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        _Tapis.files, _Tapis.commands, _Tapis.jobs, _Tapis.sbatch_ok = {}, [], {}, True

        self.root = work / "handbook"
        shutil.copytree(ROOT / "tools", self.root / "tools")
        shutil.copytree(ROOT / "machines" / "vista", self.root / "machines" / "vista")
        projection = self.root / "tools/generated/machines/vista.json"
        data = json.loads(projection.read_text())
        data["data"]["remote_access"] = {
            "health": {"interface": "none", "limits": "No call was found."},
            "access": [{"check": "tapis-login", "label": "stand-in",
                        "base_url": f"http://127.0.0.1:{self.server.server_port}",
                        "grants": ["read", "write", "command", "submit"],
                        "variables": {"login_directory": "LQCD_REMOTE_T_LOGIN",
                                      "system": "LQCD_REMOTE_T_SYSTEM",
                                      "command_app": "LQCD_REMOTE_T_APP"}}]}
        projection.write_text(json.dumps(data))
        login = work / "login"
        login.mkdir()
        (login / "client.json").write_text(json.dumps({"client_id": "c", "client_key": "k"}))
        (login / "credential.json").write_text(json.dumps({"refresh_token": {"refresh_token": "r"}}))
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("LQCD_REMOTE_")}
        self.env.update(LQCD_REMOTE_T_LOGIN=str(login), LQCD_REMOTE_T_SYSTEM="mine",
                        LQCD_REMOTE_T_APP="runner:1.0", TMPDIR=self.temp.name)
        self.jobdir = work / "trial"
        (self.jobdir / "inputs").mkdir(parents=True)
        (self.jobdir / "inputs" / "job.in").write_text("mass 0.1\n")
        self.script = self.jobdir / "job.sbatch"
        self.script.write_text(CLEAN.format(jobdir=REMOTE_DIR))
        self.remote = REMOTE_DIR + "/job.sbatch"
        self.python = interpreter_for("yaml")

    def run_tool(self, *args):
        return subprocess.run([self.python, str(self.root / "tools/remote-tapis.py"), "vista",
                               *args], text=True, capture_output=True, check=False, env=self.env,
                              cwd=self.temp.name)

    def certify(self):
        for extra in ([], ["--negative", "inputs/job.in", "s/^mass 0.1$/mass 0.2/"]):
            result = subprocess.run(
                [self.python, str(self.root / "tools/dry-run-batch-script.py"), str(self.script),
                 "--machine", "vista", "--job-dir-as", REMOTE_DIR, *extra], text=True,
                capture_output=True, check=False, env=self.env, cwd=self.temp.name)
            self.assertEqual(result.returncode, 0, result.stdout[-600:] + result.stderr[-300:])

    def place(self, text=None):
        _Tapis.files["mine/trial/job.sbatch"] = (text or self.script.read_text()).encode()

    def submits(self):
        return [c for c in _Tapis.commands if c.startswith("( sbatch ")]


class Commands(Base):
    def test_the_command_s_own_exit_status_comes_back_though_tapis_says_finished(self):
        result = self.run_tool("run", "fail")
        self.assertEqual(result.returncode, 1)
        self.assertIn("remote exit 3", result.stderr)
        self.assertEqual(result.stdout, "ran\nerr\n")
        self.assertEqual(self.run_tool("run", "true").returncode, 0)

    def test_a_command_that_never_reached_its_end_is_not_a_success(self):
        result = self.run_tool("run", "vanish")
        self.assertEqual(result.returncode, 1)
        self.assertIn("remote exit unknown", result.stderr)

    def test_run_refuses_a_submit_command_before_any_call(self):
        result = self.run_tool("run", "cd /x && sbatch job.sh")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(_Tapis.commands, [])

    def test_an_unset_app_or_an_app_without_a_version_is_refused(self):
        self.env["LQCD_REMOTE_T_APP"] = "runner"
        self.assertIn("ID:VERSION", self.run_tool("run", "true").stderr)
        del self.env["LQCD_REMOTE_T_APP"]
        self.assertIn("set LQCD_REMOTE_T_APP", self.run_tool("run", "true").stderr)

    def test_job_reads_the_accounting_record(self):
        result = self.run_tool("job", "777")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("COMPLETED", result.stdout)
        self.assertIn("1.0000", result.stdout)
        self.assertEqual(self.run_tool("job", "777; rm -rf x").returncode, 2)


class Files(Base):
    def test_put_reads_back_and_get_returns_the_same_bytes(self):
        local = Path(self.temp.name) / "a.bin"
        local.write_bytes(bytes(range(256)) + b"\r\n--tail")
        result = self.run_tool("put", str(local), SYSTEM_ROOT + "/a.bin")
        self.assertEqual(result.returncode, 0, result.stderr)
        back = Path(self.temp.name) / "back"
        result = self.run_tool("get", SYSTEM_ROOT + "/a.bin", SYSTEM_ROOT + "/none", "--into", str(back))
        self.assertEqual(result.returncode, 1)
        self.assertEqual((back / "a.bin").read_bytes(), local.read_bytes())

    def test_a_path_outside_the_system_root_is_refused_not_guessed(self):
        result = self.run_tool("get", "/synthetic/scratch/owner/areas/x", "--into", self.temp.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("outside the Tapis system's root", result.stdout)


class Submit(Base):
    def args(self, *extra):
        return ("submit", str(self.script), "--remote-path", self.remote, *extra)

    def test_unknown_health_refuses_until_the_operator_is_informed(self):
        self.certify()
        self.place()
        result = self.run_tool(*self.args())
        self.assertEqual(result.returncode, 2)
        self.assertIn("could not be established", result.stderr)
        result = self.run_tool(*self.args("--operator-informed"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("JOBID 777", result.stdout)
        self.assertEqual(len(self.submits()), 1)
        self.assertIn(self.remote, self.submits()[0])

    def test_no_receipt_a_changed_remote_copy_and_check_only_submit_nothing(self):
        self.place()
        self.assertIn("no dry-run receipt", self.run_tool(*self.args("--operator-informed")).stderr)
        self.certify()
        self.assertEqual(self.run_tool(*self.args("--operator-informed", "--check-only")).returncode, 0)
        self.place("#!/bin/bash\n# something else\n")
        result = self.run_tool(*self.args("--operator-informed"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("not the script that was checked", result.stderr)
        self.assertEqual(self.submits(), [])

    def test_a_job_the_scheduler_rejects_prints_no_job_number(self):
        self.certify()
        self.place()
        _Tapis.sbatch_ok = False
        result = self.run_tool(*self.args("--operator-informed"))
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("JOBID", result.stdout)
        self.assertIn("invalid account", result.stderr)

    def test_the_guard_knows_this_tool_too(self):
        event = {"tool_name": "Bash", "cwd": self.temp.name, "tool_input": {
            "command": f"tools/run-remote-tapis vista submit {self.script} --remote-path {self.remote}"}}
        def guard(e):
            return subprocess.run([self.python, str(self.root / "tools/submission-guard.py")],
                                  input=json.dumps(e), text=True, capture_output=True, check=False,
                                  env=self.env)
        self.assertEqual(guard(event).returncode, 2)
        self.certify()
        self.assertEqual(guard(event).returncode, 0, guard(event).stderr)
        event["tool_input"]["command"] = "run-remote-tapis vista run 'sbatch job.sh'"
        self.assertEqual(guard(event).returncode, 2)


if __name__ == "__main__":
    unittest.main()
