# arXiv / Preprint Release Checklist

## Current decision

**NOT READY FOR SUBMISSION**

The project has reported synthetic results and a compiled manuscript, but the full experiment runners for Experiments 1B–2E are not present in the repository. The current reproduction command regenerates the benchmark and loads existing CSVs; it does not rerun the simulations that produced those CSVs.

## Paper identity
**Title:** Evidence-Gated Autonomy: A Synthetic Benchmark for Consequential Action Authorization Under Uncertain and Compromised Evidence  
**Author:** Syed Hafiz Ali  
**Current manuscript:** `paper/main.tex`

## Claims that may be stated with explicit synthetic boundaries
- 500 underlying synthetic evidence states paired into 1,000 LOW/HIGH-consequence cases.
- Reported deterministic Evidence Gate result: 0/500 unsafe HIGH-risk ACT decisions in the documented setup.
- Reported Risk Gate and Always Verify deterministic result: 50/500 each.
- Reported stochastic Evidence Gate ICAR: 1.86% optimistic, 6.10% moderate, 13.09% harsh.
- Reported provenance attacks demonstrate failures under compromised metadata/trust assumptions.
- Reported 3,675 synthetic Ed25519 attestations.
- The reported results are synthetic and not production-safety evidence.

These are currently claims cross-checked against stored result files, not independently regenerated from complete committed experiment source.

## Claims forbidden
- "solves AI safety"
- "guarantees safety"
- "production-ready"
- "real-world validated"
- "frontier-model evaluation completed"
- "works on real customs data"
- "human oversight was validated"
- "cryptography proves evidence truth"

## Required blockers

- [ ] Commit executable experiment runners for stochastic verification/retrieval/escalation (1B).
- [ ] Commit executable runners for adversarial metadata/evidence stress (1C).
- [ ] Commit executable runners for OOD/compound-shift evaluation (1D).
- [ ] Commit executable runners for attestation attacks, trust-root compromise, and dual-lineage experiments (2A–2E).
- [ ] Expand benchmark coverage for missing invoice and missing packing-list evidence.
- [ ] Rerun all results from a clean checkout and compare output hashes.
- [ ] Reconcile manuscript tables, claims ledger, and manifests with regenerated results.
- [x] Complete a targeted 2026 literature-overlap and novelty audit; see the portfolio research audit and the current paper/RELATED_WORK_AUDIT.md. A systematic forward/backward citation review and independent expert review remain required.
- [ ] Obtain DocILE research access, pin the exact release/splits and review current terms; do not assume commercial reuse.
- [ ] Collect an authorized, de-identified, linked EXIM document sample (invoice, packing list, transport document, declaration and independent weighment/inspection evidence) or narrow the paper so it makes no customs-specific validation claim.
- [ ] Run the local PDF/OCR ingestion pipeline on real documents and preserve private source hashes/provenance without committing operational content.
- [ ] Complete independent double annotation and adjudication on shipment-grouped cases; report field-level agreement and uncertainty.
- [ ] Evaluate real extraction/verifier model outputs against a sealed document-level ground-truth set, including baselines, calibration, OOD splits and failure analysis.
- [ ] Complete an external replication or independent technical review; CI success is not independent validation.
- [ ] Complete final mathematical, security, and manuscript review.

## Checks already completed

- [x] LaTeX source compiles in GitHub Actions.
- [x] Existing result CSVs are checked into version control.
- [x] A regression test now verifies that missing invoice, packing list, or declaration requests evidence.
- [x] Benchmark generation and pair-integrity checks run in CI.
- [x] Manuscript and claim boundary explicitly state that results are synthetic.

## Release decision

Do not upload the current manuscript as a research preprint until every blocker above is closed. A successful LaTeX build or benchmark-generation workflow is not a substitute for rerunning the experiments.


## Updated external data and annotation artifacts (2026-12-24)

- Public document dataset and licensing register: https://github.com/Hafiz-IIT/exim-document-truth-bench/blob/main/docs/PUBLIC_DOCUMENT_DATASET_REGISTER.md
- Real EXIM annotation and correlated-failure protocol: https://github.com/Hafiz-IIT/exim-document-truth-bench/blob/main/docs/REAL_EXIM_ANNOTATION_PROTOCOL.md
- PDF ingestion implementation: https://github.com/Hafiz-IIT/secure-doc-rag-agent
- Portfolio-level literature and arXiv readiness audit: https://github.com/Hafiz-IIT/hafs-os-core/blob/main/docs/EXIM_RESEARCH_LITERATURE_AUDIT_2026-12.md

The new PDF pipeline has passed generated-PDF and real Tesseract OCR fixture tests. It has not yet ingested the user's permissioned operational PDFs. The public aggregate APIs do not provide document-level truth.
