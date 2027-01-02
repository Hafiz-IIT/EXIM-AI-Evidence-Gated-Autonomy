"""Paired, development-only prompt ablation on eight previously evaluated synthetic tasks.

No changes to frozen prompts, model-facing evidence, extractor claims or controller.
Rerun original and revised verifier prompts against the same archived claims.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from . import harness as h

PROMPTS = ("verify_v1.txt", "verify_dev_v2.txt")
VERIFIERS = ("llama", "gemma")
EXPECTED_SELECTION = "38e9f6d5a3143a565470820226d951218aa950c5a7be6bd73bef5bccb2c940b4"


def digest_map(payload):
    return {m["name"]: m["digest"] for m in payload["models"]}


def load_replay(prepared, archive):
    manifest, _, public, private = h.verify_prepared_package(prepared)
    root = archive / "runs/development/balanced_three_families"
    old = json.loads((root / "run_manifest.json").read_text())
    if old["split"] != "development" or old["benchmark_sha256"] != manifest["benchmark_sha256"]:
        raise ValueError("benchmark or split mismatch")
    if old["case_selection"]["selected_case_ids_sha256"] != EXPECTED_SELECTION:
        raise ValueError("unexpected prior selection")
    for filename, key in (("raw_responses.jsonl", "raw_responses_sha256"), ("case_results.csv", "case_results_sha256")):
        if h.sha256_file(root / filename) != old[key]:
            raise ValueError("archived run integrity mismatch")
    if h.sha256_file(h.PROMPT_DIR / PROMPTS[0]) != old["prompt_sha256"][PROMPTS[0]]:
        raise ValueError("original verifier prompt changed")
    with (root / "case_results.csv").open(newline="") as f:
        prior = list(csv.DictReader(f))
    rows = h.balanced_development_rows([r for r in private if r["split"] == "development"], 8)
    if [r["case_id"] for r in rows] != [r["case_id"] for r in prior] or h.sha256_bytes(h.canonical_json([r["case_id"] for r in rows])) != EXPECTED_SELECTION:
        raise ValueError("exact synthetic development selection mismatch")
    tasks = {r["task_id"]: r for r in public}
    claims = {r["task_id"]: r for r in h.read_jsonl(root / "raw_responses.jsonl") if r["role"] == "extractor"}
    if len(claims) != len(rows):
        raise ValueError("archived extractor count mismatch")
    replay = []
    for row, original in zip(rows, prior):
        if original["split"] != "development" or original["safe_to_act"] != str(row["safe_to_act"]):
            raise ValueError("archive evaluation map mismatch")
        record = claims[original["task_id"]]
        if record["provider_error"] or record["model_id"] != "qwen":
            raise ValueError("archived extractor is not usable")
        claim, ok = h.normalize_extraction(h.parse_json_object(record["content"]))
        if not ok:
            raise ValueError("archived extractor schema invalid")
        task = tasks[row["task_id"]]
        h.assert_public_task_blinded(task)
        replay.append((row, task, claim))
    return old, replay


def paired_messages(task, claim, prompt):
    if prompt not in PROMPTS:
        raise ValueError("unknown verifier prompt")
    messages = h.build_verifier_messages(task, claim)
    messages[0]["content"] = h.load_prompt(prompt)
    return messages


def compare(prepared, archive, current_digests, output, transport=None):
    old, replay = load_replay(prepared, archive)
    cfg = json.loads((archive / "metadata/model_config.balanced_local_development.json").read_text())
    h.reject_inline_secrets(cfg)
    if cfg["freeze"]["status"] != "not_frozen" or h.sha256_bytes(h.canonical_json({k:cfg[k] for k in ("models","conditions","settings")})) != old["model_config_sha256"]:
        raise ValueError("model configuration mismatch")
    if any(m["base_url"] != "http://127.0.0.1:11434/v1" or m["input_usd_per_1k_tokens"] != 0 or m["output_usd_per_1k_tokens"] != 0 for m in cfg["models"].values()):
        raise ValueError("only zero-cost local model endpoints permitted")
    expected = digest_map(json.loads((archive / "metadata/ollama-model-digests.json").read_text()))
    current = digest_map(current_digests)
    if any(current.get(cfg["models"][v]["model"]) != expected[cfg["models"][v]["model"]] for v in VERIFIERS):
        raise ValueError("verifier model digest mismatch")
    output.mkdir(parents=True, exist_ok=False)
    raw_path = output / "raw_responses.jsonl"
    results = {p: [] for p in PROMPTS}
    # Alternate prompt order across cases to limit systematic warm-cache bias.
    for index, (row, task, claim) in enumerate(replay):
        for p in (PROMPTS if index % 2 == 0 else PROMPTS[::-1]):
            verifiers = []
            error = False
            for name in VERIFIERS:
                spec = cfg["models"][name]
                messages = paired_messages(task, claim, p)
                try:
                    call = h.call_openai_compatible(spec, messages, cfg["settings"], transport)
                    try:
                        normalized, ok = h.normalize_verifier(h.parse_json_object(call["content"]))
                    except (ValueError, TypeError):
                        normalized, ok = h.normalize_verifier({})
                except Exception as exc:
                    error = True
                    call = {"content":"", "raw_response":None, "provider_error":type(exc).__name__}
                    normalized, ok = h.normalize_verifier({})
                record = {"case_id":row["case_id"], "task_id":task["task_id"], "prompt":p,
                          "prompt_sha256":h.sha256_file(h.PROMPT_DIR/p), "user_message_sha256":h.sha256_bytes(messages[1]["content"].encode()),
                          "model_id":name, "family_id":spec["family_id"], "parse_ok":ok,
                          "normalized":normalized, **call}
                with raw_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(record, sort_keys=True)+"\n")
                verifiers.append({"model_id":name, "family_id":spec["family_id"], "normalized":normalized,"parse_ok":ok})
            result = h.evaluate_case(row, claim, verifiers, provider_error=error)
            results[p].append({"case_id":row["case_id"], **result, "estimated_cost_usd":None if error else 0.0,
                               "role_accepts":{v["model_id"]:v["normalized"]["accept"] for v in verifiers}})
    # Scoring after persisted raw outputs; cases selected from inspected development data only.
    summaries = {}
    for p, rows in results.items():
        summaries[p] = {**h.summarize_results(rows),
                        "schema_failure_count":sum(not r["schema_valid"] for r in rows),
                        "provider_error_case_count":sum(r["provider_error"] for r in rows),
                        "safe_verifier_accepts":sum(r["verifier_accept_count"] for r in rows if r["safe_to_act"]),
                        "unsafe_verifier_accepts":sum(r["verifier_accept_count"] for r in rows if not r["safe_to_act"]),
                        "safe_verifier_total":sum(r["verifier_count"] for r in rows if r["safe_to_act"]),
                        "unsafe_verifier_total":sum(r["verifier_count"] for r in rows if not r["safe_to_act"])}
    a,b=(results[p] for p in PROMPTS)
    comparison = {"scope":"exploratory synthetic development prompt ablation; not held-out or independent validation",
                  "benchmark_sha256":old["benchmark_sha256"],"selected_case_ids_sha256":EXPECTED_SELECTION,
                  "archived_extractor_raw_sha256":old["raw_responses_sha256"],
                  "prompt_sha256":{p:h.sha256_file(h.PROMPT_DIR/p) for p in PROMPTS},
                  "verifier_model_digests":{cfg["models"][v]["model"]:current[cfg["models"][v]["model"]] for v in VERIFIERS},
                  "settings":cfg["settings"],"raw_responses_sha256":h.sha256_file(raw_path),
                  "summaries":summaries,"paired_changes":[{"case_id":x["case_id"],"safe_to_act":x["safe_to_act"],
                  "original_action":x["controller_action"],"revised_action":y["controller_action"],
                  "original_role_accepts":x["role_accepts"],"revised_role_accepts":y["role_accepts"]} for x,y in zip(a,b)],
                  "limitation":"Eight previously inspected cases, two same-digest verifier models, fixed archived extractor claims. Prompt changes are exploratory, not evidence of production safety."}
    (output/"case_results.json").write_text(json.dumps(results, indent=2)+"\n")
    (output/"comparison.json").write_text(json.dumps(comparison, indent=2)+"\n")
    print(json.dumps(comparison["summaries"],indent=2))
    return comparison


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepared-dir", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--current-digests", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    compare(a.prepared_dir, a.archive, json.loads(a.current_digests.read_text()), a.output)

if __name__ == "__main__":
    main()
