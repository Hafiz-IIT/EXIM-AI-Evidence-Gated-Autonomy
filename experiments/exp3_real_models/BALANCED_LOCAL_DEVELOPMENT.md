# Balanced local development-only Experiment 3

The first actual local pilot examined four safe cases and no unsafe cases, and failed all extractor schemas. This new bounded development experiment addresses selection imbalance without modifying frozen prompts or controller logic. The extractor changes from Qwen 2.5 0.5B to Qwen 2.5 1.5B, so this is not an isolated causal comparison to the earlier pilot.

Eight development cases (four safe, four unsafe) are selected deterministically by stable case identity, round-robin across families within each label. The exact same selection is used for both conditions; the selection digest and raw role outputs are archived. Labels are used for sampling/scoring only and remain absent from model-facing payloads.

Conditions: Qwen/Qwen/Qwen and Qwen/Llama/Gemma. All inference is on a local CPU loopback endpoint. Model family diversity is not statistical or organizational independence. The model tags and pulled digests are recorded; no final holdout, hosted API, private data or paid fallback is used. A convenience development sample cannot support a population safety estimate. Report schema failures, conditional unsafe-case ACT rate, false blocks, and raw responses regardless of outcome. The full frozen study stays open.

The optional balanced selection flag is development-only and rejects odd counts, missing strata, duplicated IDs and holdout usage. The ordinary full-split protocol remains unchanged.

Actual run and analysis: [Observed results](balanced_local_development_20270102/RESULTS_REVIEW.md).
