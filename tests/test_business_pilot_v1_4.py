"""Synthetic-only business pilot scenarios; no actual business data."""
import unittest
from datetime import date, timedelta
from test_publication_preview_v1_2 import fixture, preview

class BusinessPilotTests(unittest.TestCase):
    def check(self, changes, expected):
        r = fixture("JAM-BIZ")
        r.update(changes)
        result = preview(r, synthetic=True)
        self.assertEqual(result["status"], "hold")
        self.assertIn(expected, result["errors"])
        self.assertIsNone(result["public_preview"])
        self.assertFalse(result["publication_authorized"])

    def test_owner_missing(self):
        self.check({"owner_authorization_reference":""}, "missing:owner_authorization_reference")

    def test_closed(self):
        self.check({"business_operating_status":"closed"}, "operation_unverified")

    def test_registration_unknown(self):
        self.check({"business_registration_status":"unknown"}, "registration_unverified")

    def test_withdrawn(self):
        self.check({"withdrawal_status":"requested"}, "withdrawal_hold")

    def test_redistribution_missing(self):
        self.check({"consent_redistribution":"not_granted"}, "scope_missing:consent_redistribution")

    def test_stale_registration(self):
        self.check({"registration_checked_date":(date.today()-timedelta(days=91)).isoformat()}, "stale_or_future:registration_checked_date")

    def test_future_operation(self):
        self.check({"operating_checked_date":(date.today()+timedelta(days=1)).isoformat()}, "stale_or_future:operating_checked_date")

    def test_preview_excludes_evidence(self):
        result=preview(fixture("JAM-BIZ"), synthetic=True)
        self.assertEqual(result["status"],"synthetic_preview_only")
        self.assertFalse(result["publication_authorized"])
        for k in ("owner_authorization_reference","registration_evidence_reference","operating_evidence_reference","reviewer_code"):
            self.assertNotIn(k,result["public_preview"])
