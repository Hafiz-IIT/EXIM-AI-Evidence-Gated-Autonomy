# Development-only verifier prompt calibration

The balanced local development pilot reported 0/16 verifier accepts and four
false blocks on four safe cases with the three-family condition. This paired
ablation tests whether a concrete checklist reduces unsupported rejection.
It is exploratory, because the eight cases and original outputs were inspected.

- **Data:** exactly the eight previously selected synthetic development cases,
  four safe and four unsafe. The selection SHA, benchmark SHA and archived
  extractor-response SHA are verified. No operational records are used.
- **Control:** original verify_v1.txt. Treatment: verify_dev_v2.txt. The user
  evidence JSON, archived Qwen claims, decoding configuration, verifier
  weights and v1 controller are identical in both arms. Prompt order alternates
  by case. Model digest mismatches fail closed.
- **Models:** Llama 3.2 1B and Gemma 2 2B in local Ollama, same weights as prior
  run; no paid API. Exactly 32 intended verifier calls, no extractor reruns.
- **Measurements:** per-role safe/unsafe accepts, paired controller actions,
  false blocks, unsafe ACTs, coverage, schema and provider errors. A rejected
  provider response fails closed. Report negative results, not just improvements.
- **Boundaries:** no validation or holdout cases, no freeze changes, no claim
  of independence or operational safety. The treatment clarifies validity
  at the authorization date boundaries; it is not a replacement controller.
  A future test requires a new preregistered validation sample.

The workflow is synthetic-only and archives raw model outputs, their hashes,
and paired comparison results. It never publishes original commercial documents.
