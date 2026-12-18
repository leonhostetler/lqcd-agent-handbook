#!/usr/bin/env python3
"""The remote-access status tool: four states that must not be confused, and no secret in
its output. Every service is a local stand-in; no test contacts a facility."""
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from support import interpreter_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "remote-access-status.py"
RUNNER = ROOT / "tools" / "run-remote-access-status"

sys.path.insert(0, str(ROOT / "tools"))
import runtime_data  # noqa: E402

# Stands in for a credential; built at run time so no literal resembles one.
MARKER = "-".join(["synthetic", "value", "never", "printed"])


class _Service(http.server.BaseHTTPRequestHandler):
    """Stands in for a token endpoint and an API. `mode` picks what it answers."""
    mode = "ok"
    seen: list[tuple[str, dict[str, str], bytes]] = []

    def _reply(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(raw)

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        type(self).seen.append((self.path, dict(self.headers), self.rfile.read(length)))
        if self.path == "/token":
            if self.mode == "expired":
                return self._reply(401, {"error": "invalid_client"})
            return self._reply(200, {"access_token": MARKER, "scope": "x"})
        if self.path == "/v3/oauth2/tokens":
            if self.mode == "expired":
                return self._reply(401, {"message": "expired"})
            return self._reply(200, {"result": {"access_token": {"access_token": MARKER}}})
        sent = self.headers.get("Authorization", "") + self.headers.get("X-Tapis-Token", "")
        if MARKER not in sent or self.mode == "forbidden":
            return self._reply(403, {"detail": "Forbidden"})
        if self.path in ("/v3/systems/absent", "/v3/apps/absent/1.0"):
            return self._reply(404, {"message": "not found"})
        if self.path.startswith("/v3/apps/"):
            return self._reply(200, {"result": {"id": "a", "enabled": "off" not in self.path}})
        if self.mode == "broken":
            return self._reply(500, {"detail": "boom"})
        return self._reply(200, [{"name": "a-project", "contact": "private-field"}])

    do_GET = do_POST = _handle  # noqa: N815

    def log_message(self, *args):
        pass


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Service)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        _Service.mode, _Service.seen = "ok", []
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("LQCD_REMOTE_")}

    def machine(self, name, *routes):
        source = self.root / runtime_data.machine_source(name)
        source.parent.mkdir(parents=True)
        source.write_text("name: synthetic\n")
        target = self.root / runtime_data.machine_path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        data = {"name": name, **({"remote_access": {"access": list(routes)}} if routes else {})}
        target.write_text(json.dumps(runtime_data.envelope(source, data)))

    def script(self, name, body):
        path = self.root / name
        path.write_text("#!/usr/bin/env bash\n" + body)
        path.chmod(0o755)
        return str(path)

    def run_tool(self, *names):
        result = subprocess.run([interpreter_for(), str(TOOL), "--root", str(self.root), *names],
                                capture_output=True, text=True, check=False, env=self.env)
        self.assertNotIn(MARKER, result.stdout + result.stderr)
        self.assertNotIn("private-field", result.stdout + result.stderr)
        return result


class TokenHelper(Base):
    def route(self):
        return {"check": "token-helper", "label": "An API", "base_url": self.base,
                "variables": {"token_helper": "LQCD_REMOTE_T_HELPER"},
                "helper_arguments": ["get-token", "x"], "renew": "log in again"}

    def test_unset_is_not_configured_and_names_the_variable(self):
        self.machine("m", self.route())
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("not configured", result.stdout)
        self.assertIn("set LQCD_REMOTE_T_HELPER", result.stdout)
        self.assertEqual(_Service.seen, [])

    def test_a_token_that_is_answered_works(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_HELPER"] = self.script("helper", f'[ "$1 $2" = "get-token x" ] && echo {MARKER}\n')
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("works", result.stdout)

    def test_a_refusal_is_refused_and_prints_how_to_renew(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_HELPER"] = self.script("helper", f"echo {MARKER}\n")
        _Service.mode = "forbidden"
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("refused", result.stdout)
        self.assertIn("log in again", result.stdout)

    def test_a_helper_that_cannot_write_its_cache_is_not_a_refused_login(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_HELPER"] = self.script(
            "helper", "echo 'OperationalError: attempt to write a readonly database' >&2; exit 1\n")
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("could not check", result.stdout)
        self.assertNotIn("refused", result.stdout)

    def test_a_helper_with_no_token_and_no_such_excuse_is_refused(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_HELPER"] = self.script("helper", "echo 'not logged in' >&2; exit 1\n")
        self.assertEqual(self.run_tool("m").returncode, 1)

    def test_a_missing_program_an_unreachable_host_and_a_server_fault_are_unchecked(self):
        self.machine("gone", self.route())
        self.env["LQCD_REMOTE_T_HELPER"] = str(self.root / "no-such-helper")
        self.assertIn("could not check", self.run_tool("gone").stdout)
        self.env["LQCD_REMOTE_T_HELPER"] = self.script("helper", f"echo {MARKER}\n")
        _Service.mode = "broken"
        result = self.run_tool("gone")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HTTP 500", result.stdout)
        self.machine("far", {**self.route(), "base_url": "http://127.0.0.1:1"})
        result = self.run_tool("far")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("could not reach", result.stdout)


@unittest.skipUnless(shutil.which("openssl"), "needs the openssl command")
class Superfacility(Base):
    def setUp(self):
        super().setUp()
        key = subprocess.run(["openssl", "genrsa", "2048"], capture_output=True, text=True,
                             check=True).stdout
        self.key = self.root / "client.pem"
        self.key.write_text("synthetic-client-id\n" + key)
        self.machine("m", {"check": "nersc-superfacility-client", "label": "A client",
                           "variables": {"key_file": "LQCD_REMOTE_T_KEY"},
                           "base_url": self.base, "token_url": self.base + "/token"})
        self.env["LQCD_REMOTE_T_KEY"] = str(self.key)

    def test_a_signed_request_gets_a_token_and_the_call_works(self):
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        form = dict(pair.split("=", 1) for pair in _Service.seen[0][2].decode().split("&"))
        self.assertEqual(len(form["client_assertion"].split(".")), 3)
        self.assertNotIn("PRIVATE", _Service.seen[0][2].decode())

    def test_an_expired_client_is_refused_and_a_foreign_address_is_hinted(self):
        _Service.mode = "expired"
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("may have expired", result.stdout)
        _Service.mode = "forbidden"
        self.assertIn("address", self.run_tool("m").stdout)

    def test_a_key_file_without_its_identifier_line_is_unchecked(self):
        self.key.write_text(self.key.read_text().split("\n", 1)[1])
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("identifier", result.stdout)


class Tapis(Base):
    def setUp(self):
        super().setUp()
        self.login = self.root / "login"
        self.login.mkdir()
        self.machine("m", {"check": "tapis-login", "label": "Tapis", "base_url": self.base,
                           "variables": {"login_directory": "LQCD_REMOTE_T_LOGIN",
                                         "system": "LQCD_REMOTE_T_SYSTEM"}})
        self.env.update(LQCD_REMOTE_T_LOGIN=str(self.login), LQCD_REMOTE_T_SYSTEM="mine")

    def stored(self):
        (self.login / "client.json").write_text(json.dumps({"client_id": "c", "client_key": "k"}))
        (self.login / "credential.json").write_text(
            json.dumps({"refresh_token": {"refresh_token": "r"}}))

    def test_a_stored_login_is_renewed_in_memory_and_nothing_is_written(self):
        self.stored()
        before = sorted(path.name for path in self.login.iterdir())
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sorted(path.name for path in self.login.iterdir()), before)

    def test_a_token_file_alone_works(self):
        (self.login / "token").write_text(MARKER + "\n")
        self.assertEqual(self.run_tool("m").returncode, 0)

    def test_an_expired_login_and_an_unknown_system_are_refused(self):
        self.stored()
        self.env["LQCD_REMOTE_T_SYSTEM"] = "absent"
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("system was not found", result.stdout)
        _Service.mode = "expired"
        self.assertIn("not renewed", self.run_tool("m").stdout)

    def test_a_recorded_command_app_is_looked_for(self):
        self.stored()
        self.machine("app", {"check": "tapis-login", "label": "Tapis", "base_url": self.base,
                             "variables": {"login_directory": "LQCD_REMOTE_T_LOGIN",
                                           "system": "LQCD_REMOTE_T_SYSTEM",
                                           "command_app": "LQCD_REMOTE_T_APP"}})
        result = self.run_tool("app")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("not configured", result.stdout)
        self.assertIn("the login and the system work; set LQCD_REMOTE_T_APP", result.stdout)
        expected = {"mine:1.0": (0, "the command app exists"), "absent:1.0": (1, "was not found"),
                    "off:1.0": (1, "is disabled"), "no-version": (2, "must hold ID:VERSION")}
        for value, (status, text) in expected.items():
            self.env["LQCD_REMOTE_T_APP"] = value
            result = self.run_tool("app")
            self.assertEqual(result.returncode, status, value + result.stdout)
            self.assertIn(text, result.stdout, value)

    def test_an_empty_directory_and_one_unset_variable_are_not_refusals(self):
        self.assertIn("holds no stored login", self.run_tool("m").stdout)
        del self.env["LQCD_REMOTE_T_SYSTEM"]
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("set LQCD_REMOTE_T_SYSTEM", result.stdout)


class Globus(Base):
    AT = chr(64)
    TABLE = ("Username          | ID   | Auth Time\n----------------- | ---- | ---------\n"
             f"person{AT}site.example | id-1 | sometime\n"
             f"person{AT}other.example | id-2 | sometime\n")

    def client(self, age_seconds):
        import time
        shown = json.dumps({"authentications": {
            "id-1": {"auth_time": int(time.time()) - age_seconds},
            "id-2": {"auth_time": int(time.time())}}})
        return self.script("globus", f"""if [ "$*" = "session show" ]; then cat <<'T'
{self.TABLE}T
else echo '{shown}'; fi
""")

    def route(self, **extra):
        return {"check": "globus-sign-in", "label": "Globus", "identity_domain": "site.example",
                "variables": {"cli": "LQCD_REMOTE_T_GLOBUS"}, **extra}

    def test_a_sign_in_with_the_facility_identity_works_and_shows_time_left(self):
        self.machine("m", self.route(sign_in_lifetime_days=3))
        self.env["LQCD_REMOTE_T_GLOBUS"] = self.client(3600)
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("h left of 3 days", result.stdout)
        self.assertNotIn("person" + self.AT, result.stdout)

    def test_past_the_limit_or_no_such_identity_is_refused(self):
        self.machine("m", self.route(sign_in_lifetime_days=3))
        self.env["LQCD_REMOTE_T_GLOBUS"] = self.client(4 * 86400)
        self.assertEqual(self.run_tool("m").returncode, 1)
        self.machine("n", self.route(identity_domain="nowhere.example"))
        self.assertIn("no sign-in with an identity at nowhere.example", self.run_tool("n").stdout)

    def test_a_client_that_cannot_reach_its_service_is_unchecked_not_refused(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_GLOBUS"] = self.script(
            "globus", "echo 'error_type: GlobusConnectionError' >&2\n"
                      "echo 'message: ConnectionError on request' >&2\nexit 1\n")
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("could not reach its service", result.stdout)
        self.assertNotIn("refused", result.stdout)

    def test_a_client_that_cannot_write_its_store_is_unchecked(self):
        self.machine("m", self.route())
        self.env["LQCD_REMOTE_T_GLOBUS"] = self.script(
            "globus", "echo 'OperationalError: attempt to write a readonly database'\n")
        result = self.run_tool("m")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("could not check", result.stdout)


class Shipped(Base):
    def test_no_route_and_no_profile_are_reported_and_are_not_success(self):
        self.machine("bare")
        result = self.run_tool("bare", "absent")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("no profile", result.stdout)

    def test_a_refusal_outranks_everything_else(self):
        helper = {"check": "token-helper", "label": "An API", "base_url": self.base,
                  "variables": {"token_helper": "LQCD_REMOTE_T_HELPER"},
                  "helper_arguments": ["get-token"]}
        self.machine("m", helper, {**helper, "variables": {"token_helper": "LQCD_REMOTE_T_UNSET"}})
        self.env["LQCD_REMOTE_T_HELPER"] = self.script("helper", "echo 'no' >&2; exit 1\n")
        self.assertEqual(self.run_tool("m").returncode, 1)

    def test_the_runner_reaches_the_tool(self):
        result = subprocess.run([str(RUNNER), "--help"], capture_output=True, text=True,
                                check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_recorded_route_names_a_check_the_tool_has_and_only_variables(self):
        spec = __import__("importlib.util").util.spec_from_file_location("ras", TOOL)
        module = __import__("importlib.util").util.module_from_spec(spec)
        spec.loader.exec_module(module)
        schema = json.loads((ROOT / "schemas/machine.schema.json").read_text())
        entry = schema["properties"]["remote_access"]["properties"]["access"]["items"]
        self.assertEqual(set(entry["properties"]["check"]["enum"]), set(module.CHECKS))
        recorded = 0
        for profile in sorted((ROOT / "machines").glob("*/machine.yaml")):
            data = runtime_data.machine(ROOT, profile.parent.name)
            for route in (data.get("remote_access") or {}).get("access") or []:
                recorded += 1
                self.assertIn(route["check"], module.CHECKS)
                for variable in route["variables"].values():
                    self.assertRegex(variable, r"^LQCD_REMOTE_[A-Z0-9_]+$")
        self.assertGreaterEqual(recorded, 7)


if __name__ == "__main__":
    unittest.main()
