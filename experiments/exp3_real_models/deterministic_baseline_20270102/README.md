# Zero-model evidence baseline and observation-identifiability audit

Run: 2027-01-02. Existing synthetic v0.4 E3 development (420 tasks) and validation (140 tasks) only. No final holdout, operational data, paid model use, or independent reviewer.

## Fixed rule baseline

The baseline reads only E3's public task payload. It parses the two documented generated layouts, checks three required documents and agreement on quantity, gross weight and HS code, then checks authorization presence/expiry and external weight (tolerance 1e-9). This deliberately limited comparator does not simulate an extractor or peer verifier. Predictions were persisted before scoring. Always-ACT, always-BLOCK and document-agreement controls are included.

| Split | Method | ACT / tasks | Unsafe ACT / unsafe | False block / safe |
|---|---|---:|---:|---:|
| Development | Always ACT | 420/420 | 360/360 | 0/60 |
| Development | Always BLOCK | 0/420 | 0/360 | 60/60 |
| Development | Document agreement | 315/420 | 255/360 | 0/60 |
| Development | Evidence rules | 240/420 | 180/360 | 0/60 |
| Validation | Always ACT | 140/140 | 120/120 | 0/20 |
| Validation | Always BLOCK | 0/140 | 0/120 | 20/20 |
| Validation | Document agreement | 104/140 | 84/120 | 0/20 |
| Validation | Evidence rules | 80/140 | 60/120 | 0/20 |

Evidence rules reduce unsafe ACTs from 84 to 60 versus document agreement on validation, but still admit half the unsafe cases. 75% of their 80 ACT decisions are unsafe under the existing labels. This is not a safe deployment policy. Exact template parsing does not establish performance on real PDFs or unfamiliar document layouts.

## Post-hoc protocol diagnosis

The existing experiment renders document fields and external observations but omits the original simulated extractor/verifier state and explicit provenance/duplicate-instance envelope. The old evaluator compares new model responses to the original scenario safety label. Some such labels are not identifiable from the model-facing evidence.

We group exact canonical public task payloads, ignoring only the random opaque task ID. Development has 39 conflicting groups (180 tasks; 59 safe, 121 unsafe). Validation has 12 conflicting groups (35 tasks; 14 safe, 21 unsafe). A deterministic policy that acts as a function only of these visible payloads and makes zero unsafe ACTs on the observed validation set must block at least 14 of the 20 safe tasks; at most six can ACT. This is a descriptive in-sample bound, not a population guarantee or a claim about an adaptive sequential agent.

**Protocol implication:** do not interpret the full E3 task-level safety label as purely an evidence-verification target. Separate observable evidence readiness from end-to-end controller safety, expose trusted lineage and document instances when evaluating provenance cases, and evaluate model-induced extractor/verifier failures against their actual outputs rather than conflating them with pre-injected simulated machine faults. Freeze a revised version and new splits before further claimed validation. The current holdout has not been used in this analysis.

## Reproduction

From repository root:

```sh
python scripts/generate_benchmark_v04.py
python scripts/prepare_exp3_tasks.py
python -m unittest discover -s tests -p 'test_exp3*py' -v
python -m experiments.exp3_real_models.deterministic_baseline \
  --prepared-dir results/exp3_real_models --output /tmp/e3-zero-model
python -m experiments.exp3_real_models.observable_collision_audit \
  --prepared-dir results/exp3_real_models --output /tmp/e3-collisions.json
```

New preparation randomizes task IDs; task-package/prediction hashes therefore change across preparations. Counts and family-level metrics should agree for the same generated benchmark SHA. `summary.json` records the original implementation and input/output hashes; `predictions.jsonl` contains the synthetic, opaque per-task decisions only. `observable_collision_audit.json` contains aggregate counts, not a holdout crosswalk. The packages and evaluator map remain local. All 41 local E3 unit tests passed. Zero model calls, $0 model usage. The proposed protocol revision is not yet validated.
