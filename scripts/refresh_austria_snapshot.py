#!/usr/bin/env python3
"""Refresh the Austrian fallback from the authoritative DORAPP public feed.
Never restamp, infer dates, silently drop still-current events, or publish candidates.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/austria-events-snapshot.json"
SOURCES = (
    "https://www.diaszporaterkep.hu/data/global-events.json",
    "https://raw.githubusercontent.com/880rzz/DORAPP/main/data/global-events.json",
)
MAX_AGE = timedelta(days=7)
REFRESH_AGE = timedelta(days=3)
FUTURE_TOLERANCE = timedelta(hours=12)
VIENNA = ZoneInfo("Europe/Vienna")
FIELDS = ("id", "country", "countryLabel", "name", "startDate", "endDate", "city", "region", "venue", "organizer", "organizerId", "categories", "sourceUrl", "href")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def moment(value, *, end=False):
    require(isinstance(value, str) and bool(value), "Missing event date")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if len(value) == 10:
        dt = dt.replace(tzinfo=VIENNA)
        if end:
            dt += timedelta(days=1, microseconds=-1)
    else:
        require(dt.tzinfo is not None, "Timed event lacks timezone")
    return dt.astimezone(timezone.utc)


def date_stamp(value, now):
    require(isinstance(value, str) and "T" in value, "Missing source generation timestamp")
    stamp = moment(value)
    require(-FUTURE_TOLERANCE <= now - stamp <= MAX_AGE, "Calendar fallback requires real source refresh (7-day limit)")
    return stamp


def https_url(value):
    if not isinstance(value, str):
        return False
    try:
        u = urlsplit(value)
        return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password
    except ValueError:
        return False


def validate_events(events):
    require(isinstance(events, list), "Invalid events array")
    ids = set()
    for event in events:
        require(isinstance(event, dict) and event.get("country") == "at", "Non-Austrian event in snapshot")
        require(all(isinstance(event.get(k), str) and event[k].strip() for k in ("id", "name", "organizerId")), "Missing event identity")
        require(event["id"] not in ids, "Duplicate event ID")
        ids.add(event["id"])
        require(https_url(event.get("sourceUrl")), "Unverified source URL")
        require(not str(event.get("eventStatus", "")).endswith("EventCancelled"), "Cancelled event in active snapshot")
        start = moment(event["startDate"])
        if event.get("endDate"):
            require(moment(event["endDate"], end=True) >= start, "Event end before start")
    return ids


def validate_snapshot(snapshot, now):
    require(snapshot.get("schemaVersion") == 1 and snapshot.get("sourceRepository") == "880rzz/DORAPP" and snapshot.get("country") == "at", "Unexpected snapshot provenance")
    require(snapshot.get("source") in SOURCES, "Unexpected source URL")
    events = snapshot.get("events")
    validate_events(events)
    require(type(snapshot.get("count")) is int and snapshot["count"] == len(events), "Snapshot count mismatch")
    require(type(snapshot.get("upstreamCount")) is int and snapshot["upstreamCount"] >= len(events), "Invalid upstream count")
    digest = snapshot.get("sourceSha256", "")
    require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "Missing exact source digest")
    return date_stamp(snapshot.get("generatedAt"), now)


def identity(event):
    return (event.get("organizerId"), event.get("sourceUrl"), moment(event["startDate"]), moment(event.get("endDate") or event["startDate"], end=True))


def build(raw, source, previous, now):
    require(source in SOURCES, "Unapproved DORAPP endpoint")
    data = json.loads(raw)
    require(data.get("schemaVersion") == 1 and isinstance(data.get("events"), list), "Invalid DORAPP schema")
    require(type(data.get("count")) is int and data["count"] == len(data["events"]), "Truncated DORAPP calendar")
    require(all(isinstance(e, dict) and isinstance(e.get("country"), str) and e.get("id") for e in data["events"]), "Unscoped source record")
    all_ids = [(e["country"], e["id"]) for e in data["events"]]
    require(len(all_ids) == len(set(all_ids)), "Duplicate upstream event identity")
    stamp = date_stamp(data.get("generatedAt"), now)
    old_stamp = moment(previous["generatedAt"]) if previous else None
    if old_stamp:
        require(stamp >= old_stamp, "Source older than stored fallback")
    austrian = [e for e in data["events"] if e["country"] == "at"]
    validate_events(austrian)
    new_ids = {e["id"] for e in austrian}
    new_keys = {identity(e) for e in austrian}
    for old in previous.get("events", []) if previous else []:
        if moment(old.get("endDate") or old["startDate"], end=True) >= now:
            require(old["id"] in new_ids or identity(old) in new_keys,
                    "Still-current event missing from source; review before publishing: " + old["id"])
    # The published fallback uses only the existing calendar presentation fields.
    # Do not import contact information, raw leads, or arbitrary new fields.
    events = [{k: e[k] for k in FIELDS if k in e} for e in austrian]
    snapshot = {"schemaVersion": 1, "generatedAt": data["generatedAt"], "source": source,
                "sourceRepository": "880rzz/DORAPP", "country": "at", "count": len(events),
                "upstreamCount": data["count"], "sourceSha256": hashlib.sha256(raw).hexdigest(), "events": events}
    validate_snapshot(snapshot, now)
    return snapshot


def fetch(source):
    with urlopen(Request(source, headers={"User-Agent": "FederationCalendar/1.0", "Accept": "application/json"}), timeout=20) as r:
        require(r.geturl() == source, "Unexpected source redirect")
        raw = r.read(4_000_001)
    require(len(raw) <= 4_000_000, "Calendar exceeds input limit")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Use an explicitly captured original public feed; no fabricated data")
    parser.add_argument("--source", choices=SOURCES, default=SOURCES[0])
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8")) if SNAPSHOT.exists() else {}
    if args.input:
        result = build(args.input.read_bytes(), args.source, previous, now)
    else:
        errors = []
        for source in SOURCES:
            try:
                result = build(fetch(source), source, previous, now)
                break
            except (OSError, ValueError, KeyError) as error:
                errors.append(f"{source}: {error}")
        else:
            raise SystemExit("No verified fresh source; existing snapshot is unchanged. " + "; ".join(errors))
    if previous.get("events") == result["events"]:
        try:
            if now - validate_snapshot(previous, now) < REFRESH_AGE:
                print("Calendar content unchanged; valid snapshot retained.")
                return
        except ValueError:
            pass
    temp = SNAPSHOT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(SNAPSHOT)
    print(f"Calendar snapshot refreshed from {result['source']}: {result['count']}/{result['upstreamCount']} Austrian events; source date {result['generatedAt']}")


if __name__ == "__main__":
    main()
