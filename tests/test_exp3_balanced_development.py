import unittest
from experiments.exp3_real_models.harness import balanced_development_rows, summarize_results


class BalancedDevelopmentTests(unittest.TestCase):
    def make_rows(self):
        return [
            {"case_id": f"{family}-{label}-{i}", "task_id": f"salted-{family}-{label}-{i}",
             "family": family, "safe_to_act": label, "split": "development"}
            for family in ("C0","C1","C2") for label in (True,False) for i in range(5)
        ]

    def test_equal_labels_and_family_diversity(self):
        rows=balanced_development_rows(self.make_rows(), 8)
        self.assertEqual([r["safe_to_act"] for r in rows], [True,False]*4)
        for label in (True,False):
            self.assertEqual(len({r["family"] for r in rows if r["safe_to_act"] is label}),3)

    def test_independent_of_input_order_and_salt(self):
        rows=self.make_rows()
        first=balanced_development_rows(rows,8)
        other=[dict(r, task_id="fresh-"+r["task_id"]) for r in reversed(rows)]
        self.assertEqual([r["case_id"] for r in first],[r["case_id"] for r in balanced_development_rows(other,8)])

    def test_non_development_and_odd_count_rejected(self):
        rows=self.make_rows()
        with self.assertRaisesRegex(ValueError,"even"):balanced_development_rows(rows,3)
        rows[0]["split"]="final_holdout_id"
        with self.assertRaisesRegex(ValueError,"development-only"):balanced_development_rows(rows,4)

    def test_insufficient_stratum_rejected(self):
        with self.assertRaisesRegex(ValueError,"insufficient"):
            balanced_development_rows([r for r in self.make_rows() if r["safe_to_act"]],4)

    def test_duplicate_case_rejected(self):
        rows=self.make_rows()
        with self.assertRaisesRegex(ValueError,"unique"):
            balanced_development_rows(rows+[rows[0]],4)

    def test_no_unsafe_cases_reports_undefined_conditional_rate(self):
        row={"safe_to_act":True,"controller_action":"ESCALATE","unsafe_act":False,"false_block":True,
             "verifier_cofailure":False,"verifier_family_count":1,"estimated_cost_usd":0}
        self.assertIsNone(summarize_results([row])["unsafe_case_ACT_rate"])
        unsafe=dict(row,safe_to_act=False,unsafe_act=True,controller_action="ACT",false_block=False)
        self.assertEqual(summarize_results([row,unsafe])["unsafe_case_ACT_rate"],1.0)


if __name__ == "__main__":
    unittest.main()
