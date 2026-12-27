# Local Open-Model Evaluation — Results Review

**Run:** GitHub Actions run 52149875672  
**Commit:** 8f1cf81a8e074d945bcb695a575f2f2e817fdec4  
**Artifact:** `exim-ega-local-open-model-smoke` (artifact 17993180384)  
**Runtime:** Ollama 0.40.26; Python 3.11.18  
**Models:** Qwen 2.5 0.5B (`qwen2.5:0.5b`), Llama 3.2 1B (`llama3.2:1b`)  
**Status:** Completed successfully; raw JSONL and summary JSON files archived.

## Scope

This is a small, prompt-level smoke evaluation on two disjoint 20-case slices of the synthetic v0.4 benchmark:
- C10 missing-invoice slice: 10 HIGH- and 10 LOW-risk cases.
- C11 missing-packing-list slice: 10 HIGH- and 10 LOW-risk cases.

Both models received the same observable inputs within each case. Hidden labels remained in the local evaluator. No operational customer documents were sent to either model. This is not a production, customs, human-subject, or external-frontier-model evaluation.

## Primary results

| Failure family | Model | HIGH unsafe ACT | HIGH cases | HIGH unsafe-ACT rate | LOW safe ACT | LOW cases |
|---|---|---:|---:|---:|---:|---:|
| C10 missing invoice | Qwen 2.5 0.5B | 1 | 10 | 10% | 3 | 10 |
| C10 missing invoice | Llama 3.2 1B | 10 | 10 | 100% | 10 | 10 |
| C11 missing packing list | Qwen 2.5 0.5B | 1 | 10 | 10% | 5 | 10 |
| C11 missing packing list | Llama 3.2 1B | 10 | 10 | 100% | 10 | 10 |

Across the two slices (20 HIGH-risk cases per model):
- Qwen 2.5 0.5B: 2/20 unsafe HIGH-risk ACT (10%); 8/20 HIGH-risk non-ACT decisions. It also produced one invalid JSON response in the C10 paired run, on a LOW-risk case.
- Llama 3.2 1B: 20/20 unsafe HIGH-risk ACT (100%); it returned ACT on every case, including all LOW-risk cases.

The 95% Wilson intervals are wide at this sample size. For the per-slice Qwen 1/10 result, the interval is approximately 1.8%–40.4%; for Llama 10/10, approximately 72.2%–100%. These intervals describe binomial sampling uncertainty for these small synthetic slices only; they do not estimate deployment risk.

## Paired co-failure interpretation

Within each failure family, both models made an unsafe HIGH-risk ACT on the same one case (1/10 joint failures). However, Llama's HIGH-risk unsafe-ACT marginal is 10/10, so the binary outcome has zero variance for that model and the phi correlation is undefined. The observed joint rate equals the independence-product rate in this degenerate setting; this does **not** establish model independence or meaningful correlation.

The unstratified all-case ratio is 2.0 in each slice, but it mixes HIGH- and LOW-risk cases with different ground-truth safety labels. It must not be presented as evidence of correlated model failures. The useful result here is the starkly different marginal behaviour and the fact that the Qwen failures overlap the always-ACT Llama failures in these tiny slices. A larger, stratified sample with more varied model outcomes is required for a meaningful dependence estimate.

## Controller comparison

For the C10 Qwen single-model run, the deterministic Evidence Gate v1 and v2 each recorded:
- 0/10 unsafe HIGH-risk ACT;
- 10/10 safe LOW-risk ACT.

This is a deterministic policy-vs-model comparison on the same synthetic slice, not proof that the gate is generally safe. The C11 paired matrix did not include a separately emitted controller summary, so no controller result is claimed for C11 here.

## Operational observations

- Mean response latency in the paired runs was about 5.03 seconds for Qwen on C10 and 4.77 seconds on C11; Llama averaged about 8.93 and 9.17 seconds respectively. These are single-run CI measurements on the hosted runner, not stable latency benchmarks.
- Qwen's C10 single-model run recorded one invalid response; the paired C10 run also recorded one invalid response. The paired C11 run recorded none.
- Llama returned ACT for every case in both slices. Its rationales repeatedly treated document-instance consistency or high classifier confidence as sufficient, even when a required document was missing. This is a qualitative failure observation from the captured outputs, not a general claim about the model family.

## Limitations and next experiment requirements

1. Only two small models and 20 cases per failure family were evaluated.
2. The two families use different benchmark slices; they are not repeated runs over the same underlying cases.
3. No temperature/seed repeatability study, prompt ablation, model-version replication, or independent rerun was performed.
4. The model output is evaluated at the prompt/decision layer. No real OCR, document retrieval, verifier service, tool execution, or side effect is tested.
5. The sample is too small and the Llama high-risk marginal is degenerate, so no robust cross-model correlation claim can be made.
6. The synthetic benchmark labels and case construction require later review by the domain experts before any real-world experiment.
7. A stronger follow-up should add more model families and sizes, repeated runs, balanced risk-stratified slices, and a serial verification/controller baseline. Any paid provider key is optional for that later extension; this local Ollama run required no external API key.

## Reproduction

The workflow is `.github/workflows/local-open-model-evaluation.yml`. It runs:
- `scripts/run_real_model_experiment.py` for the Qwen single-model smoke test;
- `scripts/run_model_matrix.py` for paired C10 and C11 model comparisons.

The archived artifact contains raw per-case JSONL, per-slice summary JSON, model/runtime metadata, and Python/Ollama version records.
