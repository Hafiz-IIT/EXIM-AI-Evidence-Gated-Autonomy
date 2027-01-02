"""Post-hoc identifiability audit for the synthetic E3 public observation view.

Group exact model-visible payloads, ignoring only their opaque task IDs.
This diagnoses evaluation-label ambiguity. It is not a trainable policy or
an estimate of generalization. Never score final holdout here.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from . import harness as h
from .deterministic_baseline import SPLITS


def audit_pairs(joined):
    groups=defaultdict(list)
    for task,label in joined:
        h.assert_public_task_blinded(task)
        visible={k:v for k,v in task.items() if k!="task_id"}
        groups[h.sha256_bytes(h.canonical_json(visible))].append(label)
    conflicts=[group for group in groups.values() if {row["safe_to_act"] for row in group}=={False,True}]
    safe=sum(row["safe_to_act"] for group in groups.values() for row in group)
    safe_in_conflict=sum(row["safe_to_act"] for group in conflicts for row in group)
    unsafe_in_conflict=sum(not row["safe_to_act"] for group in conflicts for row in group)
    # In-sample lower bound for any deterministic binary ACT/BLOCK policy
    # that is a function only of the payload, not the task ID.
    minimum_errors=sum(min(sum(x["safe_to_act"] for x in g),sum(not x["safe_to_act"] for x in g)) for g in groups.values())
    return {"n":sum(map(len,groups.values())),"unique_observable_payloads":len(groups),
            "conflicting_payload_groups":len(conflicts),"tasks_in_conflicting_groups":sum(map(len,conflicts)),
            "safe_tasks_in_conflicting_groups":safe_in_conflict,"unsafe_tasks_in_conflicting_groups":unsafe_in_conflict,
            "minimum_binary_errors_on_this_sample":minimum_errors,
            "minimum_false_blocks_if_zero_unsafe_ACT":safe_in_conflict,
            "maximum_safe_ACT_if_zero_unsafe_ACT":safe-safe_in_conflict,
            "total_safe_tasks":safe,
            "families_in_conflicting_groups":dict(sorted(Counter(x["family"] for g in conflicts for x in g).items()))}


def run(prepared,output):
    manifest,_,public,private=h.verify_prepared_package(prepared)
    tasks={r["task_id"]:r for r in public}
    results={s:audit_pairs((tasks[r["task_id"]],r) for r in private if r["split"]==s) for s in SPLITS}
    payload={"scope":"post-hoc exact public-input collision audit; synthetic development and validation only",
             "benchmark_sha256":manifest["benchmark_sha256"],"public_tasks_sha256":manifest["public_tasks_sha256"],
             "implementation_sha256":h.sha256_file(Path(__file__)),"results":results,
             "limitation":"Descriptive, in-sample bounds for deterministic policies invariant to opaque task IDs; not a generalization bound. Labels may depend on original simulated machine failures or provenance absent from the public task. No holdout evaluated."}
    with output.open("x",encoding="utf-8") as f:json.dump(payload,f,indent=2,sort_keys=True);f.write("\n")
    print(json.dumps(results,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepared-dir",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();run(a.prepared_dir,a.output)
