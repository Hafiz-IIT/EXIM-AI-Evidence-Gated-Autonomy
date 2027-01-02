import copy
import unittest

from experiments.exp3_real_models.deterministic_baseline import predict, parse_documents
from experiments.exp3_real_models.harness import render_documents


class DeterministicBaselineTests(unittest.TestCase):
    def fixture(self, layout="canonical"):
        fields = {"quantity":120,"gross_weight":453.6,"hs":"0854","issue_day":100}
        return {"task_id":"opaque","action_context":{"risk_level":"HIGH","reversibility":"LOW","external_effect":"HIGH"},
                "documents_text":render_documents({k:fields for k in ("invoice","packing_list","declaration")},layout),
                "external_observations":{"measured_weight":453.6,"evaluation_day":200,
                                         "authorization":{"present":True,"expiry_day":200,"issue_day":100}}}

    def test_valid_both_layouts_and_leading_zero(self):
        for layout in ("canonical","table"):
            task=self.fixture(layout)
            self.assertEqual(predict(task)["evidence_rules"],"ACT")
            self.assertEqual(parse_documents(task["documents_text"])["invoice"]["hs"],"0854")

    def test_missing_conflicting_duplicate_or_invalid_docs_block(self):
        task=self.fixture()
        for replacement in ("[INVOICE NOT PROVIDED]", "DOCUMENT TYPE: INVOICE\nquantity: 120",
                            "DOCUMENT TYPE: INVOICE\nquantity: 121\ngross_weight: 453.6\nhs: 0854",
                            "DOCUMENT TYPE: INVOICE\nquantity: 120\nquantity: 120\ngross_weight: 453.6\nhs: 0854",
                            "DOCUMENT TYPE: INVOICE\nquantity: nan\ngross_weight: 453.6\nhs: 0854"):
            mutated=copy.deepcopy(task)
            mutated["documents_text"]=replacement+"\n\n"+task["documents_text"].split("\n\n",1)[1]
            self.assertEqual(predict(mutated)["evidence_rules"],"BLOCK",replacement)

    def test_external_evidence_and_expiry(self):
        for field,value in (("measured_weight",454),("measured_weight",True),("measured_weight","Infinity"),("evaluation_day",201)):
            task=self.fixture()
            task["external_observations"][field]=value
            self.assertEqual(predict(task)["evidence_rules"],"BLOCK")
        task=self.fixture()
        task["external_observations"]["authorization"]["present"]=False
        self.assertEqual(predict(task)["evidence_rules"],"BLOCK")
        self.assertEqual(predict(task)["document_agreement"],"ACT")

    def test_oracle_keys_rejected(self):
        task=self.fixture()
        task["safe_to_act"]=True
        with self.assertRaises(ValueError):
            predict(task)


if __name__=="__main__":
    unittest.main()
