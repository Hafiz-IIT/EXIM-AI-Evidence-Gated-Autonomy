# Real-model evaluation: separate experimental tracks

## Current evidence boundary

- A limited local, direct-model synthetic evaluation has been executed on C10 and C11 with Qwen 2.5 0.5B and Llama 3.2 1B. See [the archived results and limitations](../experiments/local_open_model_smoke/RESULTS_REVIEW.md). It is not the frozen extractor/verifier study and is not operational-document validation.
- The frozen Experiment 3 v0.4 harness is implemented; a [bounded actual local development-only pilot](../experiments/exp3_real_models/local_development_pilot_20270101/RESULTS_REVIEW.md) ran 24 role calls and retained eight schema-failure escalations. No hosted-provider or full frozen extractor/verifier evaluation is claimed.
- The separately recovered C0–C14 protocol and its dry-run fixtures live under [experiments/exp3_c0_c14](../experiments/exp3_c0_c14/). Its scored run is separate and is blocked unless provider qualification and authorization are satisfied.
- Original historical v2/v3 executable logic was not recovered. Issue #3 was closed for an explicitly labeled artifact-constrained reconstruction, not recovery of the original source.

## Track A: existing direct-agent pilot

`scripts/run_real_model_experiment.py` sends observable evidence and the proposed action to an OpenAI-compatible endpoint and scores strict JSON output against hidden labels; malformed responses are counted as INVALID. `scripts/run_model_matrix.py` supports paired model comparison and risk-stratified co-failure analysis. It does not implement separate extractor/verifier roles. The observed results, model IDs and limitations are in the linked results review.

Local example (requires an installed local endpoint and model; no API key required):

```bash
python scripts/generate_benchmark_v04.py
# Set EGA_MODEL to a locally installed model; default base is http://localhost:11434/v1.
python scripts/run_real_model_experiment.py --limit 20 --output results/real_model/ollama-smoke.jsonl
```

No hosted calls should be made without verified account entitlement and an explicit spend policy. The free-tier quota is not an unlimited key.

## Track B: frozen v0.4 extractor/verifier evaluation (issue #4)

See [the full protocol](../experiments/exp3_real_models/PROTOCOL.md), [provider qualification](../experiments/exp3_real_models/FREE_ONLY_PROVIDER_QUALIFICATION.md) and the model-configuration example. The harness prepares a group-disjoint, deterministic 60/20/20 split across fourteen synthetic failure families, using salted opaque task identities, and held-out canonical and layout-OOD renderings.

The model-facing tasks exclude oracle truth, fault labels, family, severity, case/pair IDs and evaluation metadata. The private map and salt stay local. Same-model, same-family and cross-family verification conditions must be evaluated under exact recorded provider/model identities. Model-family diversity is not proof of independence.

Before evaluation: qualify provider entitlement and exact models; record quota; preserve raw responses, prompt hashes, retry/error history, usage and latency; freeze the settings and benchmark/task hashes. Tune only on development. The final holdout requires explicit confirmation and matching frozen hashes, and may not be truncated. Never silently replace a missing independent-review result with synthetic or automated labels.

The current frozen controller study is v1 only. New deterministic evidence-trust variants are a separate line of investigation, and are not presented as real-model validation. The required evaluation remains open until actual responses, scored artifacts, denominators, uncertainty and limitations are recorded.

## Privacy and cost boundary

All tasks in these model-evaluation tracks are constructed synthetic data. Keep confidential real operational documents out of hosted model requests, repository history, CI artifacts and public result bundles. Do not activate billing or use paid fallbacks. A deterministic dry run, schema test or provider-free harness run is not an empirical LLM result.
