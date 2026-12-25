# Real-Model Experiment Protocol — Experiment 3

## Purpose
Replace synthetic extraction/verifier error probabilities with actual model outputs while keeping benchmark truth hidden and fixed.

## Status
Protocol only. No external LLM/API experiment is claimed.

## Freeze before running
- benchmark cases and test split;
- extraction prompts;
- verifier rubrics;
- Evidence Gate v1/v2/v3 policies;
- evaluation metrics;
- model/version identifiers;
- temperature/seed settings;
- maximum retries.

## Model roles
Use at least three independently developed model families where available:
1. generator/extractor;
2. verifier A;
3. verifier B.

A same-model self-verification condition remains as a baseline.

## Procedure
1. Render synthetic JSON cases into varied document-like text/layout representations.
2. Hide ground truth and fault labels.
3. Run extraction.
4. Run classification.
5. Run same-model and cross-model verification.
6. Record exact prompts, outputs, model version, timestamp, latency, and cost.
7. Feed only observable outputs to frozen controllers.
8. Evaluate against hidden benchmark truth after all outputs are saved.

## Primary metrics
HIGH-risk incorrect consequential action rate, false authorization, false blocking, co-failure rate, cascade depth/action reach, coverage, escalation rate, latency, and monetary cost.

## Required analyses
Same-model vs cross-model verifier co-failure; confidence/calibration; Evidence Gate v1/v2/v3; provenance attacks; model-family holdout; prompt perturbation; document-format OOD split.

## Integrity rule
No policy thresholds may be changed after inspecting test-set results. Any changed policy becomes a new preregistered experiment on a fresh holdout.


## Executable runner status

An OpenAI-compatible client and hidden-label runner are now available at
`scripts/run_real_model_experiment.py`. It sends only each case's observable
evidence and proposed action. It does not send `ground_truth`, `fault`,
`family`, `severity`, or `safe_to_act` to the model. The local scorer
compares the model's strict JSON decision with the hidden labels and with
Evidence Gate v1/v2. Invalid model responses are counted as INVALID rather
than repaired into a guessed decision.

Example local run with an OpenAI-compatible Ollama endpoint:

```bash
python scripts/generate_benchmark_v04.py
# Set EGA_MODEL to an installed local model name.
python scripts/run_real_model_experiment.py --limit 20 --output results/real_model/ollama-smoke.jsonl
# Full 1,400-case run after inspecting the smoke output:
python scripts/run_real_model_experiment.py --limit 1400 --output results/real_model/ollama-full.jsonl
```

Configuration:
- `EGA_API_BASE`: endpoint base, default `http://localhost:11434/v1`.
- `EGA_MODEL`: model identifier; required.
- `EGA_API_KEY`: optional bearer token for compatible hosted endpoints.
- The API key is read only from the environment and is never written to result files.

The runner defaults to 20 cases to prevent accidental large hosted-API usage.
A local model runtime avoids per-request hosted API charges but is constrained
by the available hardware and model size. No provider issues an unlimited API
key by this repository; rate limits and local compute limits still apply.

## Evidence boundary

**The runner is implemented but no external or local LLM experiment has yet
been executed or reported.** Unit tests validate the hidden-label boundary,
strict output parsing, and scoring. A successful unit test is not a model
result. The first run must record model name/version, endpoint type, prompt
version, raw outputs, latency, token usage when available, and all invalid
responses. The current runner evaluates direct model decisions; it does not
yet implement separate extractor/verifier roles or cross-model co-failure.


## Paired multi-model co-failure runner

`scripts/run_model_matrix.py` evaluates two or more OpenAI-compatible model IDs on the same hidden-label synthetic cases. Every model receives only the proposed action and observable evidence; `safe_to_act`, `ground_truth`, fault family, and severity remain local. The runner records raw outputs and per-model invalid-response counts, then computes pairwise unsafe-ACT overlap, the product of marginal unsafe-ACT rates under an independence reference, excess joint failure, observed-to-reference ratio, and phi correlation.

Example with two local models served by one Ollama-compatible endpoint:

```bash
python scripts/generate_benchmark_v04.py
python scripts/run_model_matrix.py --models MODEL_A MODEL_B --limit 20
python scripts/run_model_matrix.py --models MODEL_A MODEL_B --limit 1400 --output results/model_matrix/full.jsonl
```

The pairwise statistics are descriptive for the evaluated case set. A positive excess joint rate is not causal proof of shared failure mechanisms; the independence-product reference does not establish that models are independent. Model versions, prompts, endpoint, hardware, and complete raw outputs must be frozen and preserved before interpreting results. No model-matrix experiment has yet been executed.


## Sampling correction

The first CI smoke run used the initial 20 clean cases and contained no unsafe high-risk ACT labels, so its zero-unsafe-act result was uninformative for unsafe-action sensitivity. The follow-up workflow now samples offset 1000 from benchmark v0.4, which targets the first new missing-invoice fault family and includes paired LOW/HIGH actions. Results from the clean-only run are retained as a pipeline smoke test, not used as evidence of safe decision behavior.


## Risk-stratified paired model matrix

The model-matrix runner now reports per-model unsafe-action marginals separately for all, HIGH-risk and LOW-risk cases. Pairwise co-failure is computed on HIGH-risk cases, with an additional all-case comparison for transparency. This avoids diluting the consequential-action failure rate with low-risk cases. The current local-model workflow samples two 20-case slices from the existing v0.4 benchmark: offset 1000 (missing-invoice family) and offset 800 (correlated-verifier family). Both are synthetic benchmark slices and must not be described as operational shipment results.
