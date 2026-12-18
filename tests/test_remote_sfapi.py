#!/usr/bin/env python3
"""The Superfacility route tool and the guard's view of a remote submission. A remote job has
one way in, and it is shut unless the checked script is the one on the machine. Every service
is a local stand-in; no test contacts a facility."""
from __future__ import annotations

import base64
import hashlib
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
TOOL = ROOT / "tools" / "remote-sfapi.py"
GUARD = ROOT / "tools" / "submission-guard.py"
HARNESS = ROOT / "tools" / "dry-run-batch-script.py"
HOOK = ROOT / "tools" / "submission-guard-hook.sh"
REMOTE_DIR = "/synthetic/scratch/trial"

CLEAN = """#!/usr/bin/env bash
#SBATCH -A PLACEHOLDER_ACCOUNT
#SBATCH --chdir={jobdir}
#SBATCH --output={jobdir}/job.out
#SBATCH -N 1
set -euo pipefail
here=$(pwd -P)
[ -r "$here/inputs/job.in" ] || exit 1
grep -q "^mass 0.1$" inputs/job.in || exit 1
srun -N 1 ./app inputs/job.in
"""


class _Machine(http.server.BaseHTTPRequestHandler):
    """Stands in for the token endpoint and the API of one machine."""
    files: dict[str, bytes] = {}
    calls: list[tuple[str, str, dict[str, str]]] = []
    status = "active"
    outages: list[dict] = []
    accept_job = True
    tasks: dict[str, dict] = {}
    no_token: set[str] = set()       # clients the token endpoint turns away
    forbidden: set[str] = set()      # clients given a token that every call then refuses

    def _reply(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(raw)

    def _task(self, result):
        number = str(len(self.tasks) + 1)
        type(self).tasks[number] = {"status": "completed", "result": json.dumps(result)}
        self._reply(200, {"task_id": number})

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        form = dict(urllib.parse.parse_qsl(body.decode("latin-1"))) if self.command == "POST" else {}
        type(self).calls.append((self.command, path, form))
        if path == "/token":
            claims = form["client_assertion"].split(".")[1]
            client = json.loads(base64.urlsafe_b64decode(claims + "=" * (-len(claims) % 4)))["iss"]
            if client in self.no_token:
                return self._reply(401, {"error": "invalid_client"})
            return self._reply(200, {"access_token": f"stand-in.{client}"})
        if path == "/api/status/m":
            return self._reply(200, {"status": self.status})
        if path == "/api/status/outages/m":
            return self._reply(200, self.outages)
        bearer = self.headers.get("Authorization", "")
        if "stand-in." not in bearer or bearer.rsplit(".", 1)[1] in self.forbidden:
            return self._reply(403, {"detail": "Forbidden"})
        if path.startswith("/api/tasks/"):
            return self._reply(200, self.tasks[path.rsplit("/", 1)[1]])
        if path == "/api/utilities/command/m":
            line = form["executable"]
            if "sha256sum" in line:
                name = line.split("-- ", 1)[1].strip("'\" ")
                if name not in self.files:
                    return self._task({"exit_code": 1, "output": "", "error": "No such file"})
                digest = hashlib.sha256(self.files[name]).hexdigest()
                return self._task({"exit_code": 0, "output": f"{digest}  {name}\n", "error": ""})
            return self._task({"exit_code": 3 if "fail" in line else 0, "output": "ran\n",
                               "error": ""})
        if path.startswith("/api/utilities/upload/m/"):
            payload = body.split(b"\r\n\r\n", 1)[1].rsplit(b"\r\n--", 1)[0]
            type(self).files[path[len("/api/utilities/upload/m/"):]] = payload
            return self._reply(200, {"status": "OK"})
        if path.startswith("/api/utilities/download/m/"):
            name = path[len("/api/utilities/download/m/"):]
            if name not in self.files:
                return self._reply(200, {"status": "ERROR", "error": "No such file"})
            return self._reply(200, {"status": "OK", "is_binary": True,
                                     "file": base64.b64encode(self.files[name]).decode()})
        if path == "/api/compute/jobs/m":
            return self._task({"status": "ok", "jobid": "4242"} if self.accept_job
                              else {"status": "error", "error": "invalid account"})
        if path == "/api/compute/jobs/m/4242":
            return self._reply(200, {"status": "OK", "output": [
                {"jobid": "4242", "state": "COMPLETED", "exitcode": "0:0", "elapsedraw": "1800",
                 "allocnodes": "2", "account": "placeholder"}]})
        return self._reply(404, {"detail": "no such call"})

    do_GET = do_POST = do_PUT = _handle  # noqa: N815

    def log_message(self, *args):
        pass


@unittest.skipUnless(shutil.which("openssl"), "needs the openssl command")
class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        work = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Machine)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        base = f"http://127.0.0.1:{self.server.server_port}"
        _Machine.files, _Machine.calls, _Machine.tasks = {}, [], {}
        _Machine.status, _Machine.outages, _Machine.accept_job = "active", [], True
        _Machine.no_token, _Machine.forbidden = set(), set()

        # A handbook copy whose one machine, "perlmutter", points at the stand-in: the checker
        # and the harness still read the real profile's scheduler facts.
        self.root = work / "handbook"
        shutil.copytree(ROOT / "tools", self.root / "tools")
        shutil.copytree(ROOT / "machines" / "perlmutter", self.root / "machines" / "perlmutter")
        projection = self.root / "tools/generated/machines/perlmutter.json"
        data = json.loads(projection.read_text())
        access = {"check": "nersc-superfacility-client", "label": "stand-in", "resource": "m",
                  "base_url": base + "/api", "token_url": base + "/token", "renew": "renew it"}
        data["data"]["remote_access"] = {
            "health": {"interface": "nersc-superfacility-status", "base_url": base + "/api",
                       "resource": "m", "healthy_status": ["active"]},
            "access": [{**access, "grants": ["read"], "variables": {"key_file": "LQCD_REMOTE_T_READ"}},
                       {**access, "grants": ["read", "write", "command", "submit"],
                        "variables": {"key_file": "LQCD_REMOTE_T_SUBMIT"}}]}
        projection.write_text(json.dumps(data))
        self.tool = self.root / "tools" / "remote-sfapi.py"
        self.guard_tool = self.root / "tools" / "submission-guard.py"

        key = subprocess.run(["openssl", "genrsa", "2048"], capture_output=True, text=True,
                             check=True).stdout
        (work / "client.pem").write_text("synthetic-client\n" + key)
        (work / "reader.pem").write_text("synthetic-reader\n" + key)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("LQCD_REMOTE_")}
        self.env.update(LQCD_REMOTE_T_READ=str(work / "reader.pem"),
                        LQCD_REMOTE_T_SUBMIT=str(work / "client.pem"), TMPDIR=self.temp.name)

        self.jobdir = work / "trial"
        (self.jobdir / "inputs").mkdir(parents=True)
        (self.jobdir / "inputs" / "job.in").write_text("mass 0.1\n")
        self.script = self.jobdir / "job.sbatch"
        self.script.write_text(CLEAN.format(jobdir=REMOTE_DIR))
        self.remote = f"{REMOTE_DIR}/job.sbatch"
        self.python = interpreter_for("yaml")

    def run_tool(self, *args):
        return subprocess.run([self.python, str(self.tool), "perlmutter", *args], text=True,
                              capture_output=True, check=False, env=self.env, cwd=self.temp.name)

    def dry_run(self, *extra):
        return subprocess.run([self.python, str(self.root / "tools/dry-run-batch-script.py"),
                               str(self.script), "--machine", "perlmutter", *extra], text=True,
                              capture_output=True, check=False, env=self.env, cwd=self.temp.name)

    def certify(self, remote=True):
        where = ["--job-dir-as", REMOTE_DIR] if remote else []
        self.assertEqual(self.dry_run(*where).returncode, 0)
        self.assertEqual(self.dry_run(*where, "--negative", "inputs/job.in",
                                      "s/^mass 0.1$/mass 0.2/").returncode, 0)

    def place(self, text=None):
        _Machine.files[self.remote] = (text or self.script.read_text()).encode()

    def submitted(self):
        return [c for c in _Machine.calls if c[1] == "/api/compute/jobs/m" and c[0] == "POST"]

    def guard(self, command):
        event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": self.temp.name}
        return subprocess.run([self.python, str(self.guard_tool)], input=json.dumps(event),
                              text=True, capture_output=True, check=False, env=self.env)


class Submit(Base):
    def test_a_checked_script_that_matches_the_remote_copy_is_submitted_by_path(self):
        self.certify()
        self.place()
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("JOBID 4242", result.stdout)
        self.assertIn("ledger", result.stdout)
        self.assertEqual(self.submitted()[0][2], {"isPath": "true", "job": self.remote})

    def test_no_receipt_is_refused_before_any_call(self):
        self.place()
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 2)
        self.assertIn("no dry-run receipt", result.stderr)
        self.assertEqual(_Machine.calls, [])

    def test_a_dry_run_not_modelled_on_the_machine_is_refused(self):
        self.script.write_text(CLEAN.format(jobdir=self.jobdir))
        self.certify(remote=False)
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--job-dir-as", result.stderr)
        self.assertEqual(self.submitted(), [])

    def test_a_different_remote_copy_or_none_is_refused(self):
        self.certify()
        self.place(self.script.read_text() + "# edited on the machine\n")
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not the script that was checked", result.stderr)
        _Machine.files = {}
        self.assertEqual(self.run_tool("submit", str(self.script), "--remote-path",
                                       self.remote).returncode, 2)
        self.assertEqual(self.submitted(), [])

    def test_an_outage_refuses_until_the_operator_is_informed(self):
        self.certify()
        self.place()
        _Machine.outages = [{"status": "Active", "start_at": "2000-01-01T00:00:00",
                             "end_at": "2999-01-01T00:00:00", "description": "A notice",
                             "notes": "No new jobs will start."}]
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 2)
        self.assertIn("No new jobs will start.", result.stdout)
        self.assertIn("--operator-informed", result.stderr)
        self.assertEqual(self.submitted(), [])
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote,
                               "--operator-informed")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unknown_health_also_refuses(self):
        self.certify()
        self.place()
        _Machine.status = None                      # the status record carries no word
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 2)
        self.assertIn("could not be established", result.stderr)

    def test_check_only_checks_everything_and_submits_nothing(self):
        self.certify()
        self.place()
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote,
                               "--check-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("nothing was submitted", result.stdout)
        self.assertEqual(self.submitted(), [])

    def test_a_job_the_machine_rejects_is_one_and_prints_no_job_number(self):
        self.certify()
        self.place()
        _Machine.accept_job = False
        result = self.run_tool("submit", str(self.script), "--remote-path", self.remote)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("JOBID", result.stdout)
        self.assertIn("invalid account", result.stderr)


class OtherActions(Base):
    def test_run_reports_the_remote_exit_and_refuses_a_submit_command(self):
        self.assertEqual(self.run_tool("run", "true").returncode, 0)
        self.assertEqual(self.run_tool("run", "fail").returncode, 1)
        before = len(_Machine.calls)
        for line in ("sbatch job.sh", "cd /x && sbatch job.sh", "bash -c 'sbatch job.sh'"):
            result = self.run_tool("run", line)
            self.assertEqual(result.returncode, 2, line)
            self.assertIn("submit", result.stderr)
        self.assertEqual(len(_Machine.calls), before)
        self.assertEqual(self.run_tool("run", "command -v sbatch").returncode, 0)

    def test_put_verifies_and_get_returns_the_same_bytes(self):
        local = Path(self.temp.name) / "a.bin"
        local.write_bytes(bytes(range(256)) + b"\r\n--tail")
        result = self.run_tool("put", str(local), "/synthetic/scratch/a.bin")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("checksum matches", result.stdout)
        back = Path(self.temp.name) / "back"
        result = self.run_tool("get", "/synthetic/scratch/a.bin", "/synthetic/none",
                               "--into", str(back))
        self.assertEqual(result.returncode, 1)
        self.assertEqual((back / "a.bin").read_bytes(), local.read_bytes())
        self.assertIn("FAILED /synthetic/none", result.stdout)

    def test_a_relative_remote_path_and_an_unset_variable_are_refused(self):
        self.assertEqual(self.run_tool("get", "relative/x", "--into", self.temp.name).returncode, 2)
        del self.env["LQCD_REMOTE_T_SUBMIT"]
        result = self.run_tool("run", "true")
        self.assertEqual(result.returncode, 2)
        self.assertIn("set LQCD_REMOTE_T_SUBMIT", result.stderr)
        self.assertEqual(self.run_tool("job", "4242").returncode, 0)   # the read client suffices

    def test_job_prints_the_record_and_node_hours(self):
        result = self.run_tool("job", "4242")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("COMPLETED", result.stdout)
        self.assertIn("1.0000", result.stdout)


class ARefusedClient(Base):
    def test_a_read_moves_to_the_next_client_when_the_first_is_refused(self):
        plain = self.run_tool("job", "4242")
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertNotIn("next recorded client", plain.stderr)      # the control: no refusal
        for refusal in ("forbidden", "no_token"):
            setattr(_Machine, refusal, {"synthetic-reader"})
            result = self.run_tool("job", "4242")
            self.assertEqual(result.returncode, 0, refusal + result.stderr)
            self.assertIn("COMPLETED", result.stdout)
            self.assertIn("trying the next recorded client that may read", result.stderr)
            setattr(_Machine, refusal, set())

    def test_refused_by_every_client_is_still_a_refusal(self):
        _Machine.forbidden = {"synthetic-reader", "synthetic-client"}
        result = self.run_tool("job", "4242")
        self.assertEqual(result.returncode, 2)
        self.assertIn("HTTP 403", result.stderr)
        self.assertIn("next recorded client", result.stderr)

    def test_an_action_the_read_client_may_not_make_never_reaches_it(self):
        _Machine.forbidden = {"synthetic-client"}
        result = self.run_tool("run", "true")
        self.assertEqual(result.returncode, 2)
        self.assertIn("HTTP 403", result.stderr)
        self.assertNotIn("next recorded client", result.stderr)


class GuardSeesRemote(Base):
    def test_a_remote_submit_is_judged_like_a_local_one(self):
        command = f"tools/run-remote-sfapi perlmutter submit {self.script} --remote-path {self.remote}"
        refused = self.guard(command)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("no dry-run receipt", refused.stderr)
        self.certify()
        self.assertEqual(self.guard(command).returncode, 0, self.guard(command).stderr)
        self.assertEqual(self.guard(f"python3 tools/remote-sfapi.py perlmutter submit {self.script} "
                                    f"--remote-path {self.remote} --check-only").returncode, 0)

    def test_a_remote_submit_without_a_local_script_is_refused(self):
        result = self.guard(f"run-remote-sfapi perlmutter submit --remote-path {self.remote}")
        self.assertEqual(result.returncode, 2)
        self.assertIn("exactly one existing local script", result.stderr)

    def test_a_submit_command_inside_a_remote_command_is_refused(self):
        for command in ("run-remote-sfapi perlmutter run 'sbatch job.sh'",
                        "run-remote-sfapi perlmutter run 'cd /x; nohup sbatch job.sh'",
                        "run-remote-sfapi perlmutter run sbatch job.sh",
                        "bash -c \"run-remote-sfapi perlmutter run 'sbatch job.sh'\"",
                        "run-remote-sfapi perlmutter run --wait 5 'bash -c \"sbatch job.sh\"'"):
            result = self.guard(command)
            self.assertEqual(result.returncode, 2, command)
            self.assertIn("remote command may not", result.stderr)

    def test_other_uses_of_the_tool_are_not_submissions(self):
        for command in ("run-remote-sfapi perlmutter run 'squeue --me'",
                        "run-remote-sfapi perlmutter run 'command -v sbatch'",
                        "run-remote-sfapi perlmutter job 4242",
                        "run-remote-sfapi perlmutter put a.txt /x/a.txt",
                        "cat tools/remote-sfapi.py", "git add tools/run-remote-sfapi",
                        "run-remote-sfapi --help"):
            self.assertEqual(self.guard(command).returncode, 0, command)

    def test_the_hook_prefilter_lets_a_route_tool_reach_the_guard(self):
        """With a handbook that has the surface file and no guard, the shim can only refuse
        what its prefilter passes on; a route tool must be passed on."""
        bare = Path(self.temp.name) / "bare"
        (bare / "conventions").mkdir(parents=True)
        shutil.copy2(ROOT / "conventions/scheduler-surfaces.yaml", bare / "conventions")
        def hook(command):
            event = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
            return subprocess.run(["bash", str(HOOK)], input=event, text=True, capture_output=True,
                                  check=False, env={**self.env, "LQCD_HANDBOOK": str(bare)})
        self.assertEqual(hook("run-remote-sfapi perlmutter submit job.sh").returncode, 2)
        self.assertEqual(hook("ls -l").returncode, 0)


if __name__ == "__main__":
    unittest.main()
