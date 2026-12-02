"""Synthetic-only domain gate. Never authorizes real publication."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from validate_contributor_intake import validate

SCHEMA = Path(__file__).resolve().parents[1]/"metadata/contributor_intake_schema_v1_2.json"
COMMON = ("dataset","submission_type","source_reference","source_retrieval_date","last_reviewed_date","rights_status","licence_status","licence_evidence_url","source_attribution","confidence","verification_status")
DOMAIN = {
 "JAM-LANG": ("original_form","english_gloss","usage_context","usage_example"),
 "JAM-CULT": ("culture_title","culture_description","culture_claim_type","culture_attribution","culture_evidence_summary"),
 "JAM-BIZ": ("business_name","business_industry","business_parish","business_registration_status","business_operating_status","registration_checked_date","operating_checked_date")
}
TYPES = {"JAM-LANG":{"lexeme","grammar"},"JAM-CULT":{"documented_history","oral_tradition","interpretation","contemporary_practice"},"JAM-BIZ":{"business_owner_submission"}}

def preview(record, *, synthetic=False):
    if synthetic is not True or not isinstance(record,dict) or not str(record.get("submission_id","")).startswith("SUB-TEST-") or any(not isinstance(v,str) for v in record.values()):
        raise ValueError("synthetic string records only")
    errors=validate(record,json.loads(SCHEMA.read_text()))
    def require(*keys):
        for k in keys:
            if not record.get(k,"").strip(): errors.append("missing:"+k)
    d=record.get("dataset")
    require(*COMMON,*DOMAIN.get(d,()))
    if record.get("submission_type") not in TYPES.get(d,set()): errors.append("dataset_type_mismatch")
    if record.get("public_release_decision")!="approved_by_human_reviewer": errors.append("approval_required")
    if record.get("withdrawal_status") not in ("none","not_applicable"): errors.append("withdrawal_hold")
    if record.get("confidence") not in ("medium","high"): errors.append("confidence_hold")
    for k in ("source_reference","licence_evidence_url"):
        try:
            u=urlsplit(record.get(k,""))
            if u.scheme!="https" or u.netloc!="example.invalid" or u.query or u.fragment: errors.append("synthetic_url_required:"+k)
        except ValueError: errors.append("invalid_url:"+k)
    rights={"open_licence_verified":{"CC-BY-4.0","CC-BY-SA-4.0","CC0-1.0"},"public_domain_verified":{"public_domain"},"verified_scope_specific_grant":{"scope_specific_grant"}}
    if record.get("licence_status") not in rights.get(record.get("rights_status"),set()): errors.append("licence_mismatch")
    if record.get("rights_status")=="verified_scope_specific_grant":
        if record.get("consent_evidence_status")!="restricted_evidence_recorded": errors.append("consent_evidence_required")
        for k in ("consent_public_text","consent_redistribution"):
            if record.get(k)!="granted_scope_specific": errors.append("scope_missing:"+k)
    try:
        retrieved=date.fromisoformat(record["source_retrieval_date"])
        reviewed=date.fromisoformat(record["last_reviewed_date"])
        if not retrieved<=reviewed<=date.today(): errors.append("date_order")
        if d=="JAM-BIZ":
            for k in ("registration_checked_date","operating_checked_date"):
                checked=date.fromisoformat(record[k])
                if checked>reviewed or (reviewed-checked).days>90 or (date.today()-checked).days>90: errors.append("stale_or_future:"+k)
    except (KeyError,ValueError): errors.append("invalid_dates")
    if d=="JAM-CULT":
        if record.get("culture_claim_type")!=record.get("submission_type"): errors.append("claim_type_mismatch")
        require("community_review_reference")
        clearance=record.get("community_clearance")
        if clearance not in ("not_required_reviewed","cleared_restricted_evidence"): errors.append("community_review_hold")
        if record.get("culture_claim_type")=="oral_tradition" and clearance!="cleared_restricted_evidence": errors.append("oral_tradition_clearance_required")
    if d=="JAM-BIZ":
        require("owner_authorization_reference","registration_evidence_reference","operating_evidence_reference")
        if record.get("registration_evidence_reference")==record.get("operating_evidence_reference"): errors.append("separate_evidence_required")
        if record.get("rights_status")!="verified_scope_specific_grant": errors.append("owner_grant_required")
        if record.get("business_registration_status")!="verified_registered": errors.append("registration_unverified")
        if record.get("business_operating_status")!="independently_verified_operating": errors.append("operation_unverified")
    return {"status":"hold" if errors else "synthetic_preview_only","errors":sorted(set(errors)),"public_preview":None if errors else {k:record[k] for k in COMMON+DOMAIN[d]},"publication_authorized":False}
