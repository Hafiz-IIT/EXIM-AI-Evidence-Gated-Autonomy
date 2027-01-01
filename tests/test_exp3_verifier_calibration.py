import unittest
from experiments.exp3_real_models.verifier_calibration import paired_messages, PROMPTS, digest_map
from experiments.exp3_real_models.harness import assert_public_task_blinded, parse_json_object, normalize_verifier

class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.task={"task_id":"opaque","action_context":{"risk_level":"HIGH"},
                   "documents_text":"invoice quantity: 120","external_observations":{"measured_weight":120}}
        self.claim={"quantity":120,"gross_weight":120,"hs":"1234","confidence":.9}
    def test_only_system_prompt_changes(self):
        a,b=(paired_messages(self.task,self.claim,p) for p in PROMPTS)
        self.assertEqual(a[1],b[1])
        self.assertNotEqual(a[0],b[0])
        assert_public_task_blinded(parse_json_object(a[1]["content"]))
    def test_unknown_prompt_rejected(self):
        with self.assertRaises(ValueError): paired_messages(self.task,self.claim,"holdout.txt")
    def test_verifier_schema_unchanged(self):
        value,ok=normalize_verifier({"accept":True,"confidence":.9,"reason_codes":[]})
        self.assertTrue(ok)
        self.assertTrue(value["accept"])
        self.assertFalse(normalize_verifier({"accept":"true","confidence":.9,"reason_codes":[]})[1])
    def test_digest_map(self):
        self.assertEqual(digest_map({"models":[{"name":"a","digest":"exact"}]}),{"a":"exact"})

if __name__=="__main__":
    unittest.main()
