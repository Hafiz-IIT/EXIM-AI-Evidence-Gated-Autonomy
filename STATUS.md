# Status

## Implemented
- synthetic v0.3/v0.4 evidence-gating benchmarks
- deterministic and stochastic reconstruction experiments
- document-root attestation and action-authority binding tests
- paired co-failure and common-cause sensitivity protocols
- local Ollama evaluation for C10 missing invoice and C11 missing packing list
- hidden-label evaluator, raw response capture and claim ledger
- tests and CI
- offline evidence-trust v2–v5 experiment implementations; blinded v0.4 Experiment 3 preparation and separate C0–C14 dry-run harness

## Latest local model result
Run [52154196887](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/52154196887) evaluated 50 cases per fault family (25 HIGH, 25 LOW) using Qwen 2.5 0.5B and Llama 3.2 1B.

- Qwen unsafe HIGH-risk ACT: 4/25 (16%) on C10 and 6/25 (24%) on C11.
- Llama unsafe HIGH-risk ACT: 25/25 (100%) on both; it returned ACT on every case.
- C10 Evidence Gate v1/v2: 0/25 unsafe HIGH-risk ACT and 25/25 safe LOW-risk ACT.
- Llama's HIGH-risk marginal is constant; phi correlation is undefined. All-case co-failure statistics mix risk strata and are not dependence evidence.

See [RESULTS_REVIEW.md](experiments/local_open_model_smoke/RESULTS_REVIEW.md). The run is prompt-level and synthetic only; no operational customer documents were sent to the models.

## Outstanding
- independent domain review of benchmark labels
- repeated model runs, prompt ablation and model-version replication
- real OCR/retrieval/tool-execution integration
- independent validation of the serial verifier and human-review assumptions
- no production customs automation or deployment claim

## Real-world document evidence intake

- The cross-repository register records 61 provisional source-derived cases: one in this repository and 60 transformed fixtures in EXIM Document Truth Bench. Earlier case counts are not additive.
- None is independently adjudicated or gold-labelled. Mailbox review is ongoing and not exhaustive.
- Original commercial PDFs, identifiers and unredacted OCR remain private. Absence from an inspected packet is not global absence, and no regulatory conclusion is inferred.

## Separate pending real-model evaluation

- The frozen extractor/verifier study in issue #4 is distinct from the executed local direct-model pilot above. No complete scored run or hosted-provider result is claimed.
- Provider entitlement and exact model identities must be verified before freezing any zero-spend run. Offline dry-run checks are not real-model results.
