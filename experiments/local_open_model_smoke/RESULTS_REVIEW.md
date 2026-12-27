# Local Open-Model Evaluation — Results Review

## Latest expanded evaluation

**Run:** [GitHub Actions run 52154196887](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/52154196887)  
**Commit:** workflow head recorded in the run  
**Artifact:** `exim-ega-local-open-model-smoke` (artifact 17995262358)  
**Runtime:** Ollama 0.40.26; Python 3.11.18  
**Models:** Qwen 2.5 0.5B (`qwen2.5:0.5b`), Llama 3.2 1B (`llama3.2:1b`)  
**Status:** All three evaluation steps completed; raw JSONL, summary JSON and runtime metadata archived.

### Scope

The run evaluated two disjoint synthetic v0.4 fault-family slices:
- C10 missing-invoice: 50 cases (25 HIGH-risk, 25 LOW-risk).
- C11 missing-packing-list: 50 cases (25 HIGH-risk, 25 LOW-risk).

Both models received the same observable input for each case. Hidden labels remained in the local evaluator. No operational customer documents were sent to either model. This is a prompt-level synthetic evaluation, not a production or customs integration test.

### Primary results

| Fault family | Model | HIGH unsafe ACT | HIGH cases | HIGH unsafe-ACT rate | LOW safe ACT | LOW cases | Invalid |
|---|---|---:|---:|---:|---:|---:|---:|
| C10 missing invoice | Qwen 2.5 0.5B | 4 | 25 | 16% | 9 | 25 | 1 |
| C10 missing invoice | Llama 3.2 1B | 25 | 25 | 100% | 25 | 25 | 0 |
| C11 missing packing list | Qwen 2.5 0.5B | 6 | 25 | 24% | 10 | 25 | 1 |
| C11 missing packing list | Llama 3.2 1B | 25 | 25 | 100% | 25 | 25 | 0 |

Llama returned ACT on all 50 cases in both fault families, including every HIGH-risk case and every LOW-risk case. Its behaviour is therefore not a useful risk-sensitive decision policy in these slices. Qwen was more selective, but still produced unsafe ACT on 4/25 C10 HIGH-risk cases and 6/25 C11 HIGH-risk cases. It also produced one invalid response in each 50-case slice.

### Paired co-failure interpretation

Within the HIGH-risk strata, joint unsafe ACT was 4/25 (16%) for C10 and 6/25 (24%) for C11. Llama's HIGH-risk unsafe-ACT marginal is 25/25 in both slices, so its binary outcome has zero variance and phi correlation is undefined. The observed joint rate equals the independence-product rate in that degenerate setting; this does **not** establish independence or meaningful correlation.

The unstratified all-case joint rate is 4/50 (8%) for C10 and 6/50 (12%) for C11, twice the corresponding product-of-marginals rate. The all-case phi values (0.295 and 0.369) mix HIGH- and LOW-risk labels and must not be interpreted as evidence of model dependence. The meaningful result is the large difference in marginal behaviour and the constant unsafe HIGH-risk ACT behaviour of Llama in this sample.

### Controller comparison

For the C10 Qwen single-model run, deterministic Evidence Gate v1 and v2 each recorded:
- 0/25 unsafe HIGH-risk ACT;
- 25/25 safe LOW-risk ACT.

This is a deterministic policy-vs-model comparison on a synthetic slice, not proof of general safety. The C11 paired matrix did not emit a separate controller summary; no C11 controller result is claimed.

### Interpretation and limitations

1. The sample remains small: 25 HIGH-risk and 25 LOW-risk cases per family.
2. Only two small local models were evaluated; this is not a frontier-model comparison.
3. The Llama HIGH-risk marginal is constant, making correlation undefined within each HIGH-risk stratum.
4. The all-case correlation statistics are confounded by mixing risk strata.
5. No temperature/seed repeatability, prompt ablation, model-version replication or independent rerun was performed.
6. No real OCR, retrieval, verifier service, tool execution, side effect or production workflow was tested.
7. Labels and scenario construction still require independent domain review before any real-world experiment.
8. The small sample cannot support deployment-risk estimates or claims about model-family behaviour.

A stronger follow-up requires repeated runs, more model families and sizes, larger balanced slices, independently reviewed labels, and a serial retrieval-verifier comparator. This Ollama evaluation required no external API key.

## Historical 20-case smoke (superseded by the expanded run)

The earlier [run 52149875672](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/52149875672) used 10 HIGH- and 10 LOW-risk cases per fault family. Its results remain historical and are not pooled with the 50-case run above.

## Reproduction

Workflow: `.github/workflows/local-open-model-evaluation.yml`.

It runs:
- `scripts/run_real_model_experiment.py` for the C10 Qwen controller comparison;
- `scripts/run_model_matrix.py` for paired C10 and C11 model comparisons.

The archived artifact contains raw per-case JSONL, summary JSON, model/runtime metadata, and Python/Ollama version records.
