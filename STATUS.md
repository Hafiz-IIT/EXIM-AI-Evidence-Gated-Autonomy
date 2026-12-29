# Status

## Implemented
- synthetic v0.3/v0.4 evidence-gating benchmarks
- deterministic and stochastic reconstruction experiments
- document-root attestation and action-authority binding tests
- paired co-failure and common-cause sensitivity protocols
- local Ollama evaluation for C10 missing invoice and C11 missing packing list
- hidden-label evaluator, raw response capture and claim ledger
- tests and CI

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

- 27 cross-referenced real-source case records are now registered across the flagship intake and companion document-truth benchmark: RWD-EXIM-001 is maintained here; RWD-EXIM-002–027 are represented by 26 redacted/transformed fixtures in the companion repository.
- Source packets are documented with unresolved evidence requests; none is independently adjudicated or gold-labelled. The mailbox review is ongoing, not exhaustive.
- Recent additions include a September 2025 duplicate invoice/receipt identifier case, an October 2025 fresh-invoice one-cent correction and original-receipt presentation case, and an October 2024 cross-LC proforma goods-rate conflict with an email attachment-manifest mismatch.
- Raw commercial PDFs and unredacted OCR remain private. Absence from an email packet is not treated as global absence; no fraud, customs-compliance or regulatory conclusion is inferred.
