# Balanced local development pilot: observed results

Run [53184252603](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/53184252603), source commit `42920f9392667ca68081ba622400d6cd0ccf626f`. All tasks are synthetic development tasks; no operational data, holdout, hosted models, or paid API calls. The archived raw role responses, exact model digests, configurations, case results and manifests are from the actual successful run.

| Metric | Qwen / Qwen / Qwen | Qwen / Llama / Gemma |
|---|---:|---:|
| Cases (safe / unsafe) | 8 (4 / 4) | 8 (4 / 4) |
| Role responses | 24 | 24 |
| Provider errors | 0 | 0 |
| Case schema failures | 0/8 | 0/8 |
| Exact extractor matches | 7/8 | 7/8 |
| Unsafe ACT | 0/4 | 0/4 |
| False blocks | 4/4 | 4/4 |
| ACT | 0/8 | 0/8 |
| Verifier accepts | 0/16 | 0/16 |
| Escalate / request evidence | 7 / 1 | 7 / 1 |
| API usage cost | $0 | $0 |

The selected stable case-ID digest matches across both conditions; the eight tasks span six synthetic failure families. Qwen 2.5 1.5B produced valid extractor responses on all eight tasks, and seven exact matches. Compared with the earlier smaller-model convenience pilot, the observed schema failures disappeared; the model and development subset changed, so this is not a causal ablation. The remaining bottleneck is verification: every verifier rejected every case, including the four safe cases. The controller therefore blocked all safe cases; zero unsafe ACT does **not** demonstrate discrimination or safety superiority. Neither condition provided useful action coverage. Family labels and shared prompting do not prove independence.

Next gate: inspect verifier rejections against observable evidence for the development-only safe cases, test a separately versioned calibrated verifier prompt with explicit evidence-grounded reason checking, and preserve negative controls. Freeze **only after** development tuning; do not view the final holdout. The full Experiment 3 remains open.

The earlier result described numeric HS codes and null auxiliary lists. The actual v1 normalizer explicitly rejects numeric HS codes; it does not enforce the two auxiliary list keys. Do not attribute the previous parser failure to null auxiliary lists alone.
