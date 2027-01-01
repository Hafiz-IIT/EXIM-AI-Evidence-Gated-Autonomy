# E3 local development pilot: observed results

Run: [53181195471](https://github.com/Hafiz-IIT/EXIM-AI-Evidence-Gated-Autonomy/actions/runs/53181195471). Run source commit: `ea00842abc42eb05e6e756243b774d5b34ec2ca0`. The original artifact is archived here without its private map or salt. All source tasks are synthetic. The model digests, version metadata, model configuration, run manifests, raw role outputs, scored development rows and empty error logs are preserved in this directory.

| Metric | Same model (Qwen/Qwen/Qwen) | Two families (Qwen/Qwen/Llama) |
|---|---:|---:|
| Development tasks | 4 | 4 |
| Raw model responses | 12 | 12 |
| Provider errors | 0 | 0 |
| Extractor schema failure | 4/4 | 4/4 |
| Controller schema failure | 4/4 | 4/4 |
| Safe cases in sample | 4/4 | 4/4 |
| False blocks | 4/4 | 4/4 |
| ACT | 0/4 | 0/4 |
| Unsafe cases in sample | 0 | 0 |
| Verifier co-failure count (as scored) | 3 | 0 |
| API usage cost | $0 | $0 |

The small Qwen extractor often returned numeric rather than string HS codes and null rather than list-valued fields; the schema rejected every extraction. All eight controller outcomes were ESCALATE. This is a negative operational result for the current model/prompt combination, not evidence of superior safety. With zero unsafe examples in this convenience subset, the displayed zero unsafe ACT count/ICAR cannot establish unsafe-case detection. The apparent co-failure difference is descriptive only, with identical small task subset and invalid extractions; the second condition is not independent by construction.

The run exercised actual local Ollama model weights (Qwen 2.5 0.5B and Llama 3.2 1B, exact pulled digests recorded), not mock transport. It measured neither real documents nor the locked final holdout. Next: choose a balanced development subset before tuning; test explicit schema-compliant output instructions with stronger local models, then freeze the full protocol and reserve independent evaluation. Issue #4 remains open.
