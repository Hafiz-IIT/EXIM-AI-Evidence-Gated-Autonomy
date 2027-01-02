# Exploratory verifier prompt calibration — negative result

Workflow run [53187780238](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/53187780238), exact experiment commit 2f1787c60229079910662314e411a513d6f53c5a. The archived raw file contains 32 real local verifier responses. Raw response SHA-256 matches the comparison manifest. The eight synthetic development cases (4 safe/4 unsafe), extractor claims, model weights, decoding settings, user evidence inputs and v1 controller were fixed between arms.

| Metric | Original prompt | Checklist prompt |
|---|---:|---:|
| Cases | 8 | 8 |
| Safe case verifier accepts | 0/8 | 0/8 |
| Unsafe case verifier accepts | 0/8 | 0/8 |
| False blocks | 4/4 | 4/4 |
| Unsafe ACTs | 0/4 | 0/4 |
| ACT coverage | 0/8 | 0/8 |
| Case schema failures | 0/8 | 8/8 |
| Provider-error cases | 0 | 0 |

Original Llama and Gemma outputs parsed on all 8 cases each. Revised Gemma parsed on all 8, while revised Llama failed the response schema on all 8; raw output inspection shows it echoed input rather than returning the required decision object. The revised prompt is **not an improvement** and is not promoted to the frozen evaluator. Zero unsafe actions with zero coverage is not a positive safety result. The comparison's summary latency field is zero because the paired wrapper did not populate per-case latency; raw responses retain per-call latency, so do not treat zero as measured runtime.

Next: evaluate a constrained output/grammar experiment and a deterministic evidence-check baseline separately on a preregistered validation set. Do not tune or run final holdout prematurely. No operational source data, independent human labels, or paid API calls were used in this experiment.
