#!/usr/bin/env python3
"""Report a facility's health for one or more machines: status word, active and planned outages.

No login is used and nothing is changed. The calls come from each machine profile's
`remote_access.health` block, read through the runtime-data projection.

    facility-health.py MACHINE [MACHINE ...]

Exit status: 0, every machine named reads healthy and has no active outage; 1, there is
something to tell the operator (a status that is not a healthy one, or an active outage);
2, health could not be established for at least one machine (no call is recorded, or the
service could not be reached or read). 2 is not evidence about the facility. Planned
outages are always printed and never change the exit status: whether one matters depends on
the job. The text of an outage is the facility's own and is printed in full, because a
status word can read healthy through an outage in which no job starts.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime_data  # noqa: E402

UTC = dt.timezone.utc
TIMEOUT = 30
AGENT = "lqcd-agent-handbook facility-health"
CLOSED = {"completed", "cancelled", "canceled"}


class Unknown(Exception):
    """Health could not be established; the message says why."""


def fetch(url: str, timeout: float = TIMEOUT) -> Any:
    request = urllib.request.Request(url, headers={"Accept": "application/json",
                                                   "User-Agent": AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            text = reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        raise Unknown(f"{url} answered HTTP {exc.code}") from None
    except (urllib.error.URLError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise Unknown(
            f"could not reach {url}: {reason}. Inside an agent sandbox the host may need "
            "allowing; this says nothing about the facility") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise Unknown(f"{url} did not return JSON") from None


def new_report() -> dict[str, Any]:
    return {"status": None, "healthy": None, "active": [], "planned": [], "notes": []}


def read_iri(resources: Any, record: dict[str, Any]) -> dict[str, Any]:
    """The IRI `status/resources` list: one status word per resource, no outage notices."""
    report = new_report()
    wanted = str(record["resource"]).lower()
    if not isinstance(resources, list):
        raise Unknown("the resource list is not a list")
    for entry in resources:
        if isinstance(entry, dict) and str(entry.get("name", "")).lower() == wanted:
            status = entry.get("current_status")
            if not isinstance(status, str):
                raise Unknown(f"{record['resource']} carries no status word")
            report["status"] = status
            if entry.get("last_modified"):
                report["notes"].append(f"status last changed {entry['last_modified']}")
            break
    else:
        raise Unknown(f"{record['resource']} is not in the facility's resource list")
    report["healthy"] = report["status"].lower() in _healthy(record)
    return report


def _healthy(record: dict[str, Any]) -> set[str]:
    return {str(word).lower() for word in record.get("healthy_status", [])}


def _zone(record: dict[str, Any], report: dict[str, Any]) -> dt.tzinfo:
    name = record.get("assumed_timestamp_zone")
    if not name:
        return UTC
    try:
        zone = ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        report["notes"].append(f"time zone {name} is not available here; outage windows "
                               "were compared with now as UTC and may be hours off")
        return UTC
    report["notes"].append(f"outage times carry no time zone and are read as {name}")
    return zone


def _when(text: Any, zone: dt.tzinfo) -> dt.datetime:
    moment = dt.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    return moment if moment.tzinfo else moment.replace(tzinfo=zone)


def read_nersc(status: Any, outages: Any, record: dict[str, Any],
               now: dt.datetime) -> dict[str, Any]:
    """NERSC's status record and outage list for one resource."""
    report = new_report()
    if not isinstance(status, dict) or not isinstance(status.get("status"), str):
        raise Unknown("the status record carries no status word")
    if not isinstance(outages, list):
        raise Unknown("the outage list is not a list")
    report["status"] = status["status"]
    report["healthy"] = report["status"].lower() in _healthy(record)
    if status.get("description"):
        report["notes"].append(f"facility's description: {status['description']}")
    zone = _zone(record, report)
    stale = unread = 0
    for outage in outages:
        if not isinstance(outage, dict):
            unread += 1
            continue
        kind = str(outage.get("status") or "").lower()
        if kind in CLOSED:
            continue
        try:
            start, end = _when(outage["start_at"], zone), _when(outage["end_at"], zone)
        except (KeyError, ValueError):
            unread += 1
            continue
        text = (f"{outage.get('description') or '(no title)'}: "
                f"\"{outage.get('notes') or ''}\" ({outage['start_at']} to {outage['end_at']})")
        if end < now:
            stale += 1
        elif start <= now:
            if kind == "planned":
                text += " [listed as planned; its window includes now]"
            report["active"].append(text)
        else:
            hours = (start - now).total_seconds() / 3600
            report["planned"].append(f"{text} [starts in {hours:.0f} h]")
    if stale:
        report["notes"].append(f"{stale} outage record(s) are still listed as open although "
                               "their window has ended; not shown")
    if unread:
        report["notes"].append(f"{unread} outage record(s) could not be read; not shown")
    return report


def health(record: dict[str, Any] | None, now: dt.datetime, timeout: float) -> dict[str, Any]:
    if not record:
        raise Unknown("its profile records no health call (no remote_access.health block)")
    interface = record.get("interface")
    if interface == "none":
        raise Unknown("no health call is known for this facility"
                      + (f": {record['limits']}" if record.get("limits") else ""))
    base = str(record.get("base_url", "")).rstrip("/")
    if interface == "iri-status":
        report = read_iri(fetch(f"{base}/status/resources", timeout), record)
    elif interface == "nersc-superfacility-status":
        resource = record["resource"]
        report = read_nersc(fetch(f"{base}/status/{resource}", timeout),
                            fetch(f"{base}/status/outages/{resource}", timeout), record, now)
    else:
        raise Unknown(f"this tool does not know the interface {interface!r}")
    if record.get("limits"):
        report["notes"].append(str(record["limits"]))
    return report


def show(name: str, report: dict[str, Any]) -> None:
    print(f"{name}: {report['status'].upper()}"
          + ("" if report["healthy"] else "  <-- not a healthy status"))
    for line in report["active"]:
        print(f"  ACTIVE OUTAGE: {line}")
    for line in report["planned"]:
        print(f"  planned: {line}")
    for line in report["notes"]:
        print(f"  note: {line}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("machine", nargs="+", help="machine profile name")
    parser.add_argument("--timeout", type=float, default=TIMEOUT, help="seconds per call")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="handbook root (for tests)")
    args = parser.parse_args()
    now = dt.datetime.now(UTC)
    concern = unknown = False
    for name in args.machine:
        try:
            profile = runtime_data.machine(args.root, name)
            if profile is None:
                raise Unknown("the handbook has no profile for it")
            report = health((profile.get("remote_access") or {}).get("health"), now,
                            args.timeout)
        except runtime_data.RuntimeDataError as exc:
            print(f"{name}: UNKNOWN\n  note: {exc}")
            unknown = True
            continue
        except Unknown as exc:
            print(f"{name}: UNKNOWN\n  note: {exc}")
            unknown = True
            continue
        show(name, report)
        concern = concern or not report["healthy"] or bool(report["active"])
    return 1 if concern else 2 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
