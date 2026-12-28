#!/usr/bin/env python3
"""Deterministic source integrity and fallback freshness tests; no network."""
import copy
import json
import unittest
from datetime import datetime, timezone
from refresh_austria_snapshot import build, validate_snapshot, SOURCES

NOW = datetime(2026, 12, 28, 12, tzinfo=timezone.utc)
BASE = {"id":"a", "country":"at", "name":"Tesztprogram", "organizerId":"fiction", "sourceUrl":"https://example.org/program", "startDate":"2026-12-29", "endDate":"2026-12-31"}


def raw(rows, **changes):
    obj = {"schemaVersion":1,"generatedAt":"2026-12-28T02:55:45Z","count":len(rows),"events":rows}
    obj.update(changes)
    return json.dumps(obj).encode()


class CalendarContract(unittest.TestCase):
    def build(self, rows, previous=None, **changes):
        return build(raw(rows, **changes), SOURCES[0], previous or {}, NOW)

    def test_exact_projection_and_timestamp_not_restamped(self):
        other = {**BASE,"id":"foreign","country":"de"}
        result = self.build([{**BASE,"address":"not needed","contact":"not needed"}, other])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["upstreamCount"], 2)
        self.assertEqual(result["generatedAt"], "2026-12-28T02:55:45Z")
        self.assertEqual(result["events"], [BASE])
        validate_snapshot(result, NOW)

    def test_expired_events_can_fall_out_and_corrected_id_is_preserved(self):
        old = {"generatedAt":"2026-11-17T05:16:32Z","events":[BASE,{**BASE,"id":"expired","startDate":"2026-12-01","endDate":"2026-12-02"}]}
        corrected = {**BASE,"id":"corrected-id","name":"Javított cím"}
        self.assertEqual(self.build([corrected], previous=old)["events"], [corrected])
        with self.assertRaisesRegex(ValueError,"Still-current"):
            self.build([{**corrected,"sourceUrl":"https://example.org/other"}],previous=old)

    def test_truncated_duplicate_invalid_or_stale_input_rejected(self):
        for rows,changes in [([BASE],{"count":55}),([BASE,BASE],{}),([BASE],{"generatedAt":"2026-11-17T05:16:32Z"}),([BASE],{"generatedAt":"2026-12-30T00:00:00Z"}),([{**BASE,"sourceUrl":"http://example.org/program"}],{}),([{**BASE,"startDate":"2026-12-29T19:00:00"}],{}),([{**BASE,"endDate":"2026-12-27"}],{}),([{**BASE,"eventStatus":"https://schema.org/EventCancelled"}],{})]:
            with self.subTest(rows=rows,changes=changes):
                with self.assertRaises(ValueError):
                    self.build(rows,**changes)

    def test_snapshot_age_matches_browser_and_immutable_source(self):
        snapshot=self.build([BASE])
        with self.assertRaises(ValueError):
            validate_snapshot(snapshot,datetime(2027,1,5,12,tzinfo=timezone.utc))
        previous={**snapshot,"generatedAt":"2026-12-28T09:00:00Z"}
        with self.assertRaisesRegex(ValueError,"older than"):
            self.build([BASE],previous=previous)
        wrong=copy.deepcopy(snapshot);wrong["count"]=40
        with self.assertRaisesRegex(ValueError,"count mismatch"):
            validate_snapshot(wrong,NOW)


if __name__ == "__main__":
    unittest.main()
