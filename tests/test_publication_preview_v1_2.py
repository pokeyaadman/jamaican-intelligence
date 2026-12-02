import sys
import unittest
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publication_preview_v1_2 import preview

def fixture(dataset):
    today=date.today().isoformat()
    r=dict(submission_id="SUB-TEST-000001",dataset=dataset,source_reference="https://example.invalid/source",source_retrieval_date=today,last_reviewed_date=today,rights_status="verified_scope_specific_grant",licence_status="scope_specific_grant",licence_evidence_url="https://example.invalid/licence",source_attribution="Synthetic attribution",verification_status="human_verified",confidence="high",public_release_decision="approved_by_human_reviewer",publication_approval_reference="TEST-APPROVAL",consent_notice_version="1.0",consent_evidence_status="restricted_evidence_recorded",consent_public_text="granted_scope_specific",consent_redistribution="granted_scope_specific",withdrawal_status="none")
    if dataset=="JAM-CULT":
        r.update(submission_type="documented_history",culture_claim_type="documented_history",culture_title="Synthetic topic",culture_description="Synthetic description",culture_attribution="Synthetic community",culture_evidence_summary="Synthetic evidence",community_clearance="not_required_reviewed",community_review_reference="TEST-COMMUNITY")
    else:
        r.update(submission_type="business_owner_submission",business_name="Synthetic business",business_industry="Synthetic industry",business_parish="Synthetic parish",business_registration_status="verified_registered",business_operating_status="independently_verified_operating",registration_checked_date=today,operating_checked_date=today,owner_authorization_reference="TEST-OWNER",registration_evidence_reference="TEST-REG",operating_evidence_reference="TEST-OPS")
    return r

class GateTests(unittest.TestCase):
    def test_domains(self):
        for d in ("JAM-CULT","JAM-BIZ"):
            result=preview(fixture(d),synthetic=True)
            self.assertEqual(result["status"],"synthetic_preview_only",result)
            self.assertFalse(result["publication_authorized"])
            self.assertNotIn("publication_approval_reference",result["public_preview"])
    def test_oral_tradition(self):
        r=fixture("JAM-CULT");r.update(submission_type="oral_tradition",culture_claim_type="oral_tradition")
        self.assertIn("oral_tradition_clearance_required",preview(r,synthetic=True)["errors"])
    def test_registration_not_operation(self):
        r=fixture("JAM-BIZ");r["business_operating_status"]="owner_claimed_operating"
        self.assertIn("operation_unverified",preview(r,synthetic=True)["errors"])
    def test_stale(self):
        r=fixture("JAM-BIZ");r["operating_checked_date"]="2000-01-01"
        self.assertIn("stale_or_future:operating_checked_date",preview(r,synthetic=True)["errors"])
    def test_licence(self):
        r=fixture("JAM-CULT");r["licence_status"]="unknown"
        self.assertIn("licence_mismatch",preview(r,synthetic=True)["errors"])
    def test_real_disabled(self):
        with self.assertRaises(ValueError): preview(fixture("JAM-CULT"))
    def test_same_evidence(self):
        r=fixture("JAM-BIZ");r["operating_evidence_reference"]=r["registration_evidence_reference"]
        self.assertIn("separate_evidence_required",preview(r,synthetic=True)["errors"])
