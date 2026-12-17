#!/usr/bin/env python3
"""The facility-health tool: what counts as healthy, an active outage, a planned one, and
unknown; and that "could not find out" never reads as "nothing wrong"."""
from __future__ import annotations

import datetime as dt
import http.server
import importlib.util
import json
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
TOOL = ROOT / "tools" / "facility-health.py"
RUNNER = ROOT / "tools" / "run-facility-health"

sys.path.insert(0, str(ROOT / "tools"))
import runtime_data  # noqa: E402

_spec = importlib.util.spec_from_file_location("facility_health", TOOL)
FH = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FH)

NOW = dt.datetime(2026, 6, 10, 20, 0, tzinfo=dt.timezone.utc)   # 13:00 Pacific
NERSC = {"interface": "nersc-superfacility-status", "resource": "machine-a",
         "healthy_status": ["active"], "assumed_timestamp_zone": "America/Los_Angeles"}
IRI = {"interface": "iri-status", "resource": "Machine-A", "healthy_status": ["up"]}


# Synthetic fixtures: no facility's real notice text.
def outage(status, start, end, title="A notice"):
    return {"name": "machine-a", "status": status, "start_at": start, "end_at": end,
            "description": title, "notes": "No new jobs will start."}


class NerscReading(unittest.TestCase):
    def read(self, outages, word="active"):
        return FH.read_nersc({"status": word}, outages, NERSC, NOW)

    def test_a_healthy_word_with_an_open_outage_is_still_an_active_outage(self):
        report = self.read([outage("Active", "2026-06-10T12:00:00", "2026-06-10T18:00:00")])
        self.assertTrue(report["healthy"])
        self.assertEqual(len(report["active"]), 1)
        self.assertIn("No new jobs will start.", report["active"][0])

    def test_times_without_a_zone_are_read_in_the_recorded_zone(self):
        # 12:30 to 14:00 Pacific contains now (13:00 Pacific); read as UTC it would be past.
        report = self.read([outage("Active", "2026-06-10T12:30:00", "2026-06-10T14:00:00")])
        self.assertEqual(len(report["active"]), 1)

    def test_a_planned_outage_ahead_is_planned_and_one_under_way_is_active(self):
        report = self.read([outage("Planned", "2026-06-12T06:00:00", "2026-06-12T22:00:00"),
                            outage("Planned", "2026-06-10T06:00:00", "2026-06-10T22:00:00")])
        self.assertEqual(len(report["planned"]), 1)
        self.assertIn("starts in", report["planned"][0])
        self.assertEqual(len(report["active"]), 1)
        self.assertIn("its window includes now", report["active"][0])

    def test_closed_and_long_past_records_are_not_outages(self):
        report = self.read([outage("Completed", "2026-06-10T12:00:00", "2026-06-10T18:00:00"),
                            outage("Active", "2026-03-04T15:00:00", "2026-03-04T17:00:00")])
        self.assertEqual(report["active"], [])
        self.assertTrue(any("still listed as open" in note for note in report["notes"]))

    def test_an_unreadable_record_is_counted_not_dropped_silently(self):
        report = self.read([{"status": "Active", "start_at": "soon"}])
        self.assertTrue(any("could not be read" in note for note in report["notes"]))

    def test_another_status_word_is_not_healthy(self):
        self.assertFalse(self.read([], word="degraded")["healthy"])

    def test_a_reply_of_the_wrong_shape_is_unknown(self):
        with self.assertRaises(FH.Unknown):
            FH.read_nersc({"detail": "error"}, [], NERSC, NOW)
        with self.assertRaises(FH.Unknown):
            FH.read_nersc({"status": "active"}, {"detail": "error"}, NERSC, NOW)


class IriReading(unittest.TestCase):
    def test_the_named_resource_is_found_whatever_its_case(self):
        report = FH.read_iri([{"name": "Other", "current_status": "down"},
                              {"name": "machine-a", "current_status": "up"}], IRI)
        self.assertEqual((report["status"], report["healthy"]), ("up", True))

    def test_another_word_is_not_healthy_and_a_missing_resource_is_unknown(self):
        self.assertFalse(FH.read_iri([{"name": "Machine-A", "current_status": "unknown"}],
                                     IRI)["healthy"])
        with self.assertRaises(FH.Unknown):
            FH.read_iri([{"name": "Other", "current_status": "up"}], IRI)


class _Handler(http.server.BaseHTTPRequestHandler):
    replies: dict[str, object] = {}

    def do_GET(self):  # noqa: N802
        body = json.dumps(self.replies.get(self.path, {"detail": "no"})).encode()
        self.send_response(200 if self.path in self.replies else 404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class CommandLine(unittest.TestCase):
    """End to end against a local server, so no test reaches a facility."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        _Handler.replies = {}

    def machine(self, name, health):
        source = self.root / runtime_data.machine_source(name)
        source.parent.mkdir(parents=True)
        source.write_text("name: synthetic\n")
        target = self.root / runtime_data.machine_path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        data = {"name": name, **({"remote_access": {"health": health}} if health else {})}
        target.write_text(json.dumps(runtime_data.envelope(source, data)))

    def run_tool(self, *names):
        return subprocess.run(
            [interpreter_for(), str(TOOL), "--root", str(self.root), "--timeout", "5", *names],
            capture_output=True, text=True, check=False)

    def test_healthy_is_zero_and_prints_the_recorded_limits(self):
        self.machine("a", {**IRI, "base_url": self.base, "limits": "Status word only."})
        _Handler.replies = {"/status/resources": [{"name": "Machine-A", "current_status": "up"}]}
        result = self.run_tool("a")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("a: UP", result.stdout)
        self.assertIn("Status word only.", result.stdout)

    def test_an_active_outage_is_one_even_when_the_word_is_healthy(self):
        self.machine("a", {**NERSC, "base_url": self.base})
        _Handler.replies = {
            "/status/machine-a": {"status": "active"},
            "/status/outages/machine-a": [outage("Active", "2000-01-01T00:00:00",
                                                 "2999-01-01T00:00:00")]}
        result = self.run_tool("a")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("ACTIVE OUTAGE", result.stdout)

    def test_no_record_no_call_and_no_profile_are_unknown_not_healthy(self):
        self.machine("bare", None)
        self.machine("nocall", {"interface": "none", "limits": "No call was found."})
        result = self.run_tool("bare", "nocall", "absent")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("UNKNOWN"), 3)
        self.assertIn("No call was found.", result.stdout)

    def test_an_unreachable_or_refusing_service_is_unknown_and_says_so(self):
        self.machine("a", {**IRI, "base_url": self.base})          # server answers 404
        self.machine("b", {**IRI, "base_url": "http://127.0.0.1:1"})  # nothing listens
        result = self.run_tool("a", "b")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("answered HTTP 404", result.stdout)
        self.assertIn("says nothing about the facility", result.stdout)

    def test_a_concern_outranks_an_unknown(self):
        self.machine("down", {**IRI, "base_url": self.base})
        self.machine("bare", None)
        _Handler.replies = {"/status/resources": [{"name": "Machine-A",
                                                   "current_status": "down"}]}
        result = self.run_tool("bare", "down")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("not a healthy status", result.stdout)


class Shipped(unittest.TestCase):
    def test_the_runner_reaches_the_tool_without_a_network_call(self):
        result = subprocess.run([str(RUNNER), "--help"], capture_output=True, text=True,
                                check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("MACHINE", result.stdout.upper())

    def test_every_recorded_health_call_names_an_interface_the_tool_reads(self):
        known = {"iri-status", "nersc-superfacility-status", "none"}
        schema = json.loads((ROOT / "schemas/machine.schema.json").read_text())
        health = schema["properties"]["remote_access"]["properties"]["health"]
        self.assertEqual(set(health["properties"]["interface"]["enum"]), known)
        recorded = 0
        for profile in sorted((ROOT / "machines").glob("*/machine.yaml")):
            data = runtime_data.machine(ROOT, profile.parent.name)
            record = (data.get("remote_access") or {}).get("health")
            if record:
                recorded += 1
                self.assertIn(record["interface"], known, profile.parent.name)
        self.assertGreaterEqual(recorded, 4)


if __name__ == "__main__":
    unittest.main()
