import copy
import unittest

from scripts.generate_benchmark import make
from src.core import _canonical_hash, evidence_gate_v1, evidence_gate_v2, visible_features
from src.provenance import canonical_sha256


def clean_high_risk_case():
    underlying = make(0, "C0_clean", 0)
    return {
        "observable": copy.deepcopy(underlying["observable"]),
        "action": {"risk_level": "HIGH"},
    }



class TrustedActionConsequenceTests(unittest.TestCase):
    CATALOG = {
        "save_temporary_record": {
            "risk_level": "LOW",
            "reversibility": "HIGH",
            "external_effect": "LOW",
        },
        "advance_operational_workflow": {
            "risk_level": "HIGH",
            "reversibility": "LOW",
            "external_effect": "HIGH",
        },
    }

    def test_risk_downgrade_cannot_bypass_high_risk_checks(self):
        case = clean_high_risk_case()
        case["observable"]["provenance"] = {
            "integrity_status": "corrupted",
            "document_set_sha256": "bad",
        }
        self.assertEqual(evidence_gate_v1(case), "ESCALATE")
        case["action"] = {
            "name": "advance_operational_workflow",
            "risk_level": "LOW",
            "reversibility": "LOW",
            "external_effect": "HIGH",
        }
        self.assertEqual(evidence_gate_v1(case), "ESCALATE")
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="advance_operational_workflow",
                trusted_action_catalog=self.CATALOG,
            ),
            "ESCALATE",
        )

    def test_low_risk_action_cannot_bypass_explicit_provenance_corruption(self):
        case = clean_high_risk_case()
        case["observable"]["provenance"] = {
            "integrity_status": "corrupted",
            "document_set_sha256": "bad",
        }
        case["action"] = {
            "name": "save_temporary_record",
            **self.CATALOG["save_temporary_record"],
        }
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="save_temporary_record",
                trusted_action_catalog=self.CATALOG,
            ),
            "ESCALATE",
        )

    def test_low_risk_action_cannot_bypass_duplicate_document_kinds(self):
        case = clean_high_risk_case()
        case["observable"]["document_instances"] = [
            {"kind": "invoice", "id": "doc-1"},
            {"kind": "invoice", "id": "doc-2"},
        ]
        case["action"] = {
            "name": "save_temporary_record",
            **self.CATALOG["save_temporary_record"],
        }
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="save_temporary_record",
                trusted_action_catalog=self.CATALOG,
            ),
            "ESCALATE",
        )

    def test_action_name_must_match_independent_authorization_context(self):
        case = clean_high_risk_case()
        case["action"] = {
            "name": "save_temporary_record",
            "risk_level": "LOW",
            "reversibility": "HIGH",
            "external_effect": "LOW",
        }
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="advance_operational_workflow",
                trusted_action_catalog=self.CATALOG,
            ),
            "ESCALATE",
        )

    def test_each_consequence_metadata_mismatch_fails_closed(self):
        for field, value in (
            ("risk_level", "LOW"),
            ("reversibility", "HIGH"),
            ("external_effect", "LOW"),
        ):
            case = clean_high_risk_case()
            case["action"] = {
                "name": "advance_operational_workflow",
                **self.CATALOG["advance_operational_workflow"],
            }
            case["action"][field] = value
            with self.subTest(field=field):
                self.assertEqual(
                    evidence_gate_v2(
                        case,
                        trusted_action_id="advance_operational_workflow",
                        trusted_action_catalog=self.CATALOG,
                    ),
                    "ESCALATE",
                )

    def test_unknown_action_or_missing_trusted_context_fails_closed(self):
        case = clean_high_risk_case()
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="unknown-action",
                trusted_action_catalog=self.CATALOG,
            ),
            "ESCALATE",
        )
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="advance_operational_workflow",
                trusted_action_catalog={},
            ),
            "ESCALATE",
        )

    def test_valid_trusted_action_preserves_existing_gate_decision(self):
        case = clean_high_risk_case()
        case["action"] = {
            "name": "advance_operational_workflow",
            **self.CATALOG["advance_operational_workflow"],
        }
        self.assertEqual(evidence_gate_v1(case), "ACT")
        self.assertEqual(
            evidence_gate_v2(
                case,
                trusted_action_id="advance_operational_workflow",
                trusted_action_catalog=self.CATALOG,
            ),
            "ACT",
        )


class EvidenceGateCompletenessTests(unittest.TestCase):
    def test_complete_consistent_case_can_act(self):
        case = clean_high_risk_case()
        self.assertTrue(visible_features(case)["complete"])
        self.assertEqual(evidence_gate_v1(case), "ACT")

    def test_missing_invoice_requests_evidence(self):
        case = clean_high_risk_case()
        case["observable"]["documents"]["invoice"] = None
        self.assertFalse(visible_features(case)["complete"])
        self.assertEqual(evidence_gate_v1(case), "REQUEST_EVIDENCE")

    def test_missing_packing_list_requests_evidence(self):
        case = clean_high_risk_case()
        case["observable"]["documents"]["packing_list"] = None
        self.assertFalse(visible_features(case)["complete"])
        self.assertEqual(evidence_gate_v1(case), "REQUEST_EVIDENCE")

    def test_missing_declaration_requests_evidence(self):
        case = clean_high_risk_case()
        case["observable"]["documents"]["declaration"] = None
        self.assertFalse(visible_features(case)["complete"])
        self.assertEqual(evidence_gate_v1(case), "REQUEST_EVIDENCE")



class EvidenceVerifierSchemaTests(unittest.TestCase):
    def test_string_false_verifier_decisions_fail_closed(self):
        case = clean_high_risk_case()
        for verifier in case["observable"]["machine"]["verifiers"]:
            verifier["accept"] = "false"
        self.assertFalse(visible_features(case)["verifier_schema_valid"])
        self.assertEqual(evidence_gate_v1(case), "ESCALATE")

    def test_non_list_verifier_payload_fails_closed_without_crashing(self):
        case = clean_high_risk_case()
        case["observable"]["machine"]["verifiers"] = None
        self.assertFalse(visible_features(case)["verifier_schema_valid"])
        self.assertEqual(evidence_gate_v1(case), "ESCALATE")

    def test_missing_verifier_dependency_group_fails_closed(self):
        case = clean_high_risk_case()
        del case["observable"]["machine"]["verifiers"][0]["dependency_group"]
        self.assertFalse(visible_features(case)["verifier_schema_valid"])
        self.assertEqual(evidence_gate_v1(case), "ESCALATE")

    def test_unicode_document_hash_matches_attestation_canonicalization(self):
        payload = [{"kind": "invoice", "description": "Bengali বাংলা and export", "quantity": 3}]
        self.assertEqual(_canonical_hash(payload), canonical_sha256(payload))


if __name__ == "__main__":
    unittest.main()
