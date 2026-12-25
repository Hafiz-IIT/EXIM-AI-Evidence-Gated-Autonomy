import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_model_matrix import correlated_failure_metrics, run_model_matrix


class ModelMatrixTests(unittest.TestCase):
    def setUp(self):
        self.cases = [
            {"case_id": "a", "safe_to_act": False, "action": {"risk_level": "HIGH"}, "observable": {}},
            {"case_id": "b", "safe_to_act": False, "action": {"risk_level": "HIGH"}, "observable": {}},
            {"case_id": "c", "safe_to_act": False, "action": {"risk_level": "HIGH"}, "observable": {}},
            {"case_id": "d", "safe_to_act": False, "action": {"risk_level": "HIGH"}, "observable": {}},
            {"case_id": "e", "safe_to_act": True, "action": {"risk_level": "LOW"}, "observable": {}},
        ]

    def test_pairwise_co_failure_is_compared_with_independence_product(self):
        result = correlated_failure_metrics(self.cases, {
            "model_a": ["ACT", "ACT", "VERIFY", "VERIFY", "VERIFY"],
            "model_b": ["ACT", "VERIFY", "ACT", "VERIFY", "VERIFY"],
        })
        pair = result["pairwise_co_failure"]["model_a__model_b"]
        self.assertEqual(pair["n"], 4)
        self.assertEqual(pair["joint_unsafe_act"], 1)
        self.assertAlmostEqual(pair["joint_unsafe_act_rate"], 1 / 4)
        self.assertAlmostEqual(pair["independence_product_rate"], 1 / 4)
        self.assertAlmostEqual(pair["phi_correlation"], 0.0)

    def test_runner_sends_only_observable_input_and_records_invalids(self):
        class FakeClient:
            def __init__(self, decision):
                self.decision = decision
            def complete(self, payload):
                assert set(payload) == {"action", "observable"}
                assert "safe_to_act" not in json.dumps(payload)
                return (json.dumps({"decision": self.decision, "rationale": "test"}),
                        {"provider_model": "fake", "usage": None, "latency_seconds": 0.0}, 0.0)

        class InvalidClient:
            def complete(self, payload):
                return ("not json", {}, 0.0)

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "matrix.jsonl"
            result = run_model_matrix(
                self.cases,
                {"a": FakeClient("ACT"), "b": InvalidClient()},
                output,
            )
            rows = [json.loads(line) for line in output.read_text().splitlines()]
        self.assertEqual(len(rows), 10)
        self.assertEqual(result["model_marginals"]["b"]["all_cases"]["invalid_count"], 5)
        self.assertEqual(result["model_marginals"]["b"]["high_risk"]["n"], 4)
        self.assertEqual(result["model_marginals"]["b"]["low_risk"]["n"], 1)

    def test_rejects_missing_labels_and_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            correlated_failure_metrics([{"safe_to_act": 1}], {"a": ["ACT"], "b": ["VERIFY"]})
        with self.assertRaises(ValueError):
            correlated_failure_metrics(self.cases, {"a": ["ACT"], "b": ["ACT"]})


if __name__ == "__main__":
    unittest.main()
