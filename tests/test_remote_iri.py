#!/usr/bin/env python3
"""The IRI route tool: the job specification is built from the script's own directives and
from nothing else, an untranslatable directive is refused, and a submission passes the same
tests as on every other route. The service is a local stand-in; no test contacts a facility."""
from __future__ import annotations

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
REMOTE_DIR = "/synthetic/flare/projects/area/trial"
PRINTED_NEVER = "-".join(["stand", "in", "value"])

SCRIPT = """#!/usr/bin/env bash
#PBS -A <project>
#PBS -q debug
#PBS -N trial-job
#PBS -l select=2
#PBS -l walltime=00:05:00
#PBS -l filesystems=home:flare
#PBS -o {jobdir}/job.out
#PBS -e {jobdir}/job.err
set -euo pipefail
cd {jobdir}
here=$(pwd -P)
[ -r "$here/inputs/job.in" ] || {{ echo "FATAL: $here is not the job directory"; exit 1; }}
grep -q "^mass 0.1$" inputs/job.in || exit 1
mpiexec -n 1 -ppn 1 ./app inputs/job.in
"""


class _Api(http.server.BaseHTTPRequestHandler):
    files: dict[str, bytes] = {}
    posted: list[dict] = []
    tasks: dict[str, dict] = {}
    status = "up"
    accept = True

    def _reply(self, code, body):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        path = urllib.parse.urlsplit(self.path).path
        if path == "/status/resources":
            return self._reply(200, [{"name": "Machine", "id": "id-m", "current_status": self.status},
                                     {"name": "Store", "id": "id-s", "current_status": "unknown"}])
        if PRINTED_NEVER not in self.headers.get("Authorization", ""):
            return self._reply(401, {"detail": "no"})
        if path == "/filesystem/checksum/id-s":
            name = json.loads(body)["path"]
            number = str(len(self.tasks) + 1)
            type(self).tasks[number] = (
                {"status": "completed", "result": {"output": {
                    "algorithm": "SHA256", "checksum": hashlib.sha256(self.files[name]).hexdigest()}}}
                if name in self.files else
                {"status": "failed", "result": {"error": f"Path does not exist: {name}"}})
            return self._reply(200, {"task_id": number})
        if path.startswith("/task/"):
            return self._reply(200, self.tasks[path.rsplit("/", 1)[1]])
        if path == "/compute/job/id-m":
            if "Idempotency-Key" in self.headers:
                return self._reply(501, {"detail": "no idempotency store is configured"})
            type(self).posted.append(json.loads(body))
            if not self.accept:
                return self._reply(500, {"detail": "user has no access to suballocation"})
            return self._reply(200, {"id": "4242.synthetic", "status": {"state": "queued"}})
        if path == "/compute/status/id-m/4242":
            return self._reply(200, {"status": {"state": "completed", "exit_code": 0}})
        return self._reply(404, {"detail": "no such call"})

    do_GET = do_POST = _handle  # noqa: N815

    def log_message(self, *args):
        pass


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        work = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Api)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        base = f"http://127.0.0.1:{self.server.server_port}"
        _Api.files, _Api.posted, _Api.tasks, _Api.status, _Api.accept = {}, [], {}, "up", True

        self.root = work / "handbook"
        shutil.copytree(ROOT / "tools", self.root / "tools")
        shutil.copytree(ROOT / "machines" / "aurora", self.root / "machines" / "aurora")
        projection = self.root / "tools/generated/machines/aurora.json"
        data = json.loads(projection.read_text())
        data["data"]["remote_access"] = {
            "health": {"interface": "iri-status", "base_url": base, "resource": "Machine",
                       "healthy_status": ["up"]},
            "access": [{"check": "token-helper", "label": "stand-in", "base_url": base,
                        "resource": "Machine", "files_resource": "Store",
                        "grants": ["read", "submit"], "helper_arguments": ["get-token", "x"],
                        "variables": {"token_helper": "LQCD_REMOTE_T_HELPER"}}]}
        projection.write_text(json.dumps(data))
        helper = work / "helper"
        helper.write_text(f"#!/usr/bin/env bash\necho {PRINTED_NEVER}\n")
        helper.chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("LQCD_REMOTE_")}
        self.env.update(LQCD_REMOTE_T_HELPER=str(helper), TMPDIR=self.temp.name)
        self.jobdir = work / "trial"
        (self.jobdir / "inputs").mkdir(parents=True)
        (self.jobdir / "inputs" / "job.in").write_text("mass 0.1\n")
        self.script = self.jobdir / "job.sh"
        self.remote = REMOTE_DIR + "/job.sh"
        self.write(SCRIPT)
        self.python = interpreter_for("yaml")

    def write(self, text):
        self.script.write_text(text.format(jobdir=REMOTE_DIR))

    def run_tool(self, *args):
        result = subprocess.run([self.python, str(self.root / "tools/remote-iri.py"), "aurora",
                                 *args], text=True, capture_output=True, check=False,
                                env=self.env, cwd=self.temp.name)
        self.assertNotIn(PRINTED_NEVER, result.stdout + result.stderr)
        return result

    def certify(self):
        for extra in ([], ["--negative", "inputs/job.in", "s/^mass 0.1$/mass 0.2/"]):
            result = subprocess.run(
                [self.python, str(self.root / "tools/dry-run-batch-script.py"), str(self.script),
                 "--machine", "aurora", "--job-dir-as", REMOTE_DIR, *extra], text=True,
                capture_output=True, check=False, env=self.env, cwd=self.temp.name)
            self.assertEqual(result.returncode, 0, result.stdout[-800:] + result.stderr[-300:])

    def place(self, text=None):
        _Api.files[self.remote] = (text or self.script.read_text()).encode()

    def submit(self, *extra):
        return self.run_tool("submit", str(self.script), "--remote-path", self.remote, *extra)


class Specification(Base):
    def test_the_specification_is_the_script_s_directives_and_nothing_else(self):
        self.certify()
        self.place()
        result = self.submit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("JOBID 4242.synthetic", result.stdout)
        self.assertEqual(_Api.posted, [{
            "executable": "/bin/bash", "arguments": ["-l", self.remote], "name": "trial-job",
            "directory": REMOTE_DIR, "stdout_path": REMOTE_DIR + "/job.out",
            "stderr_path": REMOTE_DIR + "/job.err", "resources": {"node_count": 2},
            "attributes": {"duration": 300, "queue_name": "debug", "account": "<project>",
                           "custom_attributes": {"filesystems": "home:flare"}}}])
        self.assertIn('"queue_name": "debug"', result.stdout)      # shown before it is sent

    def test_a_directive_that_cannot_be_translated_is_refused_not_dropped(self):
        for extra in ("#PBS -l place=scatter", "#PBS -l select=2:ncpus=8", "#PBS -j oe",
                      "#PBS -m abe", "#PBS -W depend=afterok:1"):
            self.write(SCRIPT.replace("#PBS -q debug\n", f"#PBS -q debug\n{extra}\n")
                       .replace("#PBS -l select=2\n", "" if "select" in extra else "#PBS -l select=2\n"))
            self.certify()
            self.place()
            result = self.submit()
            self.assertEqual(result.returncode, 2, extra + result.stdout)
            self.assertIn("cannot be carried into a job specification", result.stderr, extra)
        self.assertEqual(_Api.posted, [])

    def test_a_missing_directive_is_named_and_a_relative_output_path_is_refused(self):
        self.write(SCRIPT.replace("#PBS -l walltime=00:05:00\n", "")
                   .replace("#PBS -e {jobdir}/job.err", "#PBS -e job.err"))
        self.certify()
        self.place()
        result = self.submit()
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not state a walltime", result.stderr)
        self.assertIn("-e must be an absolute path", result.stderr)
        self.assertEqual(_Api.posted, [])


class Submit(Base):
    def test_no_receipt_and_a_changed_remote_copy_submit_nothing(self):
        self.place()
        self.assertIn("no dry-run receipt", self.submit().stderr)
        self.certify()
        self.place("#!/bin/bash\n# something else\n")
        result = self.submit()
        self.assertEqual(result.returncode, 2)
        self.assertIn("not the script that was checked", result.stderr)
        _Api.files = {}
        self.assertIn("no checksum", self.submit().stderr)
        self.assertEqual(_Api.posted, [])

    def test_an_unhealthy_facility_refuses_until_the_operator_is_informed(self):
        self.certify()
        self.place()
        _Api.status = "down"
        self.assertEqual(self.submit().returncode, 2)
        self.assertEqual(_Api.posted, [])
        self.assertEqual(self.submit("--operator-informed").returncode, 0)

    def test_check_only_prints_the_specification_and_sends_nothing(self):
        self.certify()
        self.place()
        result = self.submit("--check-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"node_count": 2', result.stdout)
        self.assertEqual(_Api.posted, [])

    def test_a_job_the_facility_rejects_prints_no_identifier(self):
        self.certify()
        self.place()
        _Api.accept = False
        result = self.submit()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("JOBID", result.stdout)
        self.assertIn("suballocation", result.stderr)

    def test_the_guard_knows_this_tool_too(self):
        event = {"tool_name": "Bash", "cwd": self.temp.name, "tool_input": {
            "command": f"tools/run-remote-iri aurora submit {self.script} --remote-path {self.remote}"}}
        def guard():
            return subprocess.run([self.python, str(self.root / "tools/submission-guard.py")],
                                  input=json.dumps(event), text=True, capture_output=True,
                                  check=False, env=self.env)
        self.assertEqual(guard().returncode, 2)
        self.certify()
        self.assertEqual(guard().returncode, 0, guard().stderr)


class OtherActions(Base):
    def test_job_and_checksum(self):
        result = self.run_tool("job", "4242")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("completed", result.stdout)
        self.place()
        result = self.run_tool("checksum", self.remote, REMOTE_DIR + "/absent")
        self.assertEqual(result.returncode, 1)
        self.assertIn(hashlib.sha256(self.script.read_bytes()).hexdigest(), result.stdout)
        self.assertIn("FAILED", result.stdout)

    def test_an_unset_helper_and_one_that_cannot_write_its_cache(self):
        helper = Path(self.env.pop("LQCD_REMOTE_T_HELPER"))
        self.assertIn("set LQCD_REMOTE_T_HELPER", self.run_tool("job", "4242").stderr)
        helper.write_text("#!/usr/bin/env bash\necho 'attempt to write a readonly database' >&2\nexit 1\n")
        self.env["LQCD_REMOTE_T_HELPER"] = str(helper)
        result = self.run_tool("job", "4242")
        self.assertEqual(result.returncode, 2)
        self.assertIn("agent sandbox", result.stderr)
        helper.write_text("#!/usr/bin/env bash\necho 'ConnectionError on request' >&2\nexit 1\n")
        result = self.run_tool("job", "4242")
        self.assertIn("could not reach its service", result.stderr)
        self.assertNotIn("expired", result.stderr)


if __name__ == "__main__":
    unittest.main()
