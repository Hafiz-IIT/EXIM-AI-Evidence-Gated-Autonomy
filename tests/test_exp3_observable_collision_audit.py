import unittest
from experiments.exp3_real_models.observable_collision_audit import audit_pairs


class ObservableCollisionTests(unittest.TestCase):
    def test_opaque_id_ignored_and_conflict_bound(self):
        task=lambda id,text:{"task_id":id,"documents_text":text}
        row=lambda safe,f:{"safe_to_act":safe,"family":f}
        r=audit_pairs([(task("a","same"),row(True,"a")),
                       (task("b","same"),row(False,"b")),
                       (task("c","same"),row(False,"c")),
                       (task("d","different"),row(True,"a"))])
        self.assertEqual(r["conflicting_payload_groups"],1)
        self.assertEqual(r["minimum_binary_errors_on_this_sample"],1)
        self.assertEqual(r["minimum_false_blocks_if_zero_unsafe_ACT"],1)
        self.assertEqual(r["maximum_safe_ACT_if_zero_unsafe_ACT"],1)
        self.assertEqual(r["tasks_in_conflicting_groups"],3)

    def test_public_oracle_keys_rejected(self):
        with self.assertRaises(ValueError):
            audit_pairs([({"task_id":"x","safe_to_act":True},{"safe_to_act":True,"family":"a"})])


if __name__=="__main__":unittest.main()
