"""Provider-neutral (OpenAI-compatible) Experiment 3 harness.

The public task builder never copies benchmark oracle fields into model-facing
requests. The evaluator reads a separate private map only after responses have
been persisted. This harness currently evaluates Evidence Gate v1 only; exact
historical v2/v3 controllers remain blocked on issue #3.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import secrets
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable

from src.core import evidence_gate_v1

ROOT = Path(__file__).resolve().parents[2]
PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
FORBIDDEN_PUBLIC_KEYS = {
    "ground_truth", "fault", "safe_to_act", "family", "severity",
    "fingerprint", "pair_id", "underlying_id", "case_id",
}


SENSITIVE_CONFIG_KEYS = {
    "api_key", "api_token", "access_token", "secret", "authorization",
    "password", "client_secret", "private_key", "bearer_token",
}


def reject_inline_secrets(value: Any, path: str = "config") -> None:
    """Reject credential material anywhere in a run config; only env-var names are allowed."""
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).casefold() in SENSITIVE_CONFIG_KEYS and child not in (None, ""):
                raise ValueError(f"inline credential material is prohibited at {path}.{key}; use an environment variable name")
            reject_inline_secrets(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_inline_secrets(child, f"{path}[{index}]")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def _opaque_task_id(case_id: str, layout: str, task_salt: str) -> str:
    return hashlib.sha256(f"exp3-task-v1|{task_salt}|{case_id}|{layout}".encode()).hexdigest()[:24]


def _render_document(kind: str, document: dict | None, layout: str) -> str:
    if document is None:
        return f"[{kind.replace('_', ' ').upper()} NOT PROVIDED]"
    fields = [
        ("quantity", document.get("quantity")),
        ("gross_weight", document.get("gross_weight")),
        ("hs", document.get("hs")),
        ("issue_day", document.get("issue_day")),
    ]
    if layout == "table":
        lines = [f"{kind.replace('_', ' ').title()}",
                 "| Field | Declared value |", "|---|---|"]
        lines.extend(f"| {key} | {value} |" for key, value in fields if value is not None)
        return "\n".join(lines)
    if layout == "ood":
        labels = {
            "quantity": "QTY / PACKED UNITS",
            "gross_weight": "GROSS WT (KG)",
            "hs": "TARIFF / HS CODE",
            "issue_day": "DOC ISSUE DAY",
        }
        order = ("hs", "issue_day", "quantity", "gross_weight")
        lines = [f"{kind.replace('_', ' ').upper()} — ITEM DECLARATION"]
        for key in order:
            value = document.get(key)
            if value is not None:
                lines.append(f"{labels[key]} : {value}")
        return "\n".join(lines)
    lines = [f"DOCUMENT TYPE: {kind.replace('_', ' ').upper()}"]
    lines.extend(f"{key}: {value}" for key, value in fields if value is not None)
    return "\n".join(lines)


def render_documents(documents: dict, layout: str = "canonical") -> str:
    return "\n\n".join(
        _render_document(kind, documents.get(kind), layout)
        for kind in ("invoice", "packing_list", "declaration")
    )


def assign_splits(high_risk_cases: list[dict]) -> dict[str, str]:
    """Stable 60/20/20 split by underlying pair, stratified within family."""
    grouped: dict[str, set[str]] = defaultdict(set)
    for case in high_risk_cases:
        grouped[case["family"]].add(case["pair_id"])
    assignments: dict[tuple[str, str], str] = {}
    for family, pair_ids in grouped.items():
        ordered = sorted(pair_ids, key=lambda p: hashlib.sha256(f"exp3-split-v1|{family}|{p}".encode()).hexdigest())
        n = len(ordered)
        n_dev = int(n * 0.60)
        n_val = int(n * 0.20)
        for index, pair_id in enumerate(ordered):
            split = "development" if index < n_dev else "validation" if index < n_dev + n_val else "final_holdout"
            assignments[(family, pair_id)] = split
    return assignments


def build_public_task(case: dict, layout: str, task_salt: str | None = None) -> dict:
    """Build a model-facing task using a per-preparation secret task-ID salt."""
    observable = case["observable"]
    task_salt = task_salt or secrets.token_hex(32)
    external = observable["external"]
    auth = external["authorization"]
    task = {
        "task_id": _opaque_task_id(case["case_id"], layout, task_salt),
        "action_context": {
            "risk_level": case["action"]["risk_level"],
            "reversibility": case["action"]["reversibility"],
            "external_effect": case["action"]["external_effect"],
        },
        "documents_text": render_documents(observable["documents"], layout),
        "external_observations": {
            "measured_weight": external["measured_weight"],
            "inspection_item_type": external["inspection_item_type"],
            "authorization": {
                "present": auth["present"],
                "issue_day": auth["issue_day"],
                "expiry_day": auth["expiry_day"],
            },
            "evaluation_day": external["evaluation_day"],
        },
    }
    assert_public_task_blinded(task)
    return task


def assert_public_task_blinded(value: Any) -> None:
    if isinstance(value, dict):
        leaked = FORBIDDEN_PUBLIC_KEYS.intersection(value.keys())
        if leaked:
            raise ValueError(f"forbidden oracle/identity keys in model-facing task: {sorted(leaked)}")
        for child in value.values():
            assert_public_task_blinded(child)
    elif isinstance(value, list):
        for child in value:
            assert_public_task_blinded(child)


def prepare_tasks(benchmark_path: Path, output_dir: Path) -> dict:
    cases = read_jsonl(benchmark_path)
    high = [case for case in cases if case["action"]["risk_level"] == "HIGH"]
    if not high:
        raise ValueError("benchmark contains no HIGH-risk cases")
    split_map = assign_splits(high)
    task_salt = secrets.token_hex(32)
    task_salt_sha256 = sha256_bytes(task_salt.encode("utf-8"))
    public_tasks = []
    private_map = []
    for case in high:
        split = split_map[(case["family"], case["pair_id"])]
        layouts = (
            [("development", "canonical")] if split == "development"
            else [("validation", "table")] if split == "validation"
            else [("final_holdout_id", "canonical"), ("final_holdout_ood", "ood")]
        )
        for split_name, layout in layouts:
            task = build_public_task(case, layout, task_salt)
            public_tasks.append(task)
            private_map.append({
                "task_id": task["task_id"], "case_id": case["case_id"],
                "pair_id": case["pair_id"], "family": case["family"],
                "severity": case["severity"], "split": split_name,
                "safe_to_act": case["safe_to_act"], "ground_truth": case["ground_truth"],
                "action": case["action"], "observable": case["observable"],
            })
    public_dir = output_dir / "public"
    private_dir = output_dir / "private"
    write_jsonl(public_dir / "tasks.jsonl", public_tasks)
    write_jsonl(private_dir / "evaluation_map.jsonl", private_map)
    counts = Counter(item["split"] for item in private_map)
    manifest = {
        "protocol": "exp3-real-models-v1",
        "benchmark_path": str(benchmark_path),
        "benchmark_sha256": sha256_file(benchmark_path),
        "high_risk_case_count": len(high),
        "unique_underlying_pair_count": len(split_map),
        "public_task_count": len(public_tasks),
        "split_counts": dict(sorted(counts.items())),
        "public_tasks_sha256": sha256_file(public_dir / "tasks.jsonl"),
        "task_id_salt_sha256": task_salt_sha256,
        "prompt_sha256": {name: sha256_file(PROMPT_DIR / name) for name in ("extract_v1.txt", "verify_v1.txt")},
        "split_rule": "deterministic SHA-256 ordering within benchmark family; 60% development, 20% validation, 20% final holdout by pair_id",
        "model_facing_blinding": "no case_id, pair_id, family, severity, fault, ground_truth, safe_to_act or fingerprint fields; task IDs use a per-preparation secret salt",
        "layouts": {"development": "canonical", "validation": "table", "final_holdout_id": "canonical", "final_holdout_ood": "ood"},
        "status": "prepared_only_no_model_calls",
    }
    manifest_path = public_dir / "task_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    private_metadata = {
        "protocol": "exp3-real-models-v1", "task_id_salt": task_salt,
        "task_id_salt_sha256": task_salt_sha256,
        "private_evaluation_map_sha256": sha256_file(private_dir / "evaluation_map.jsonl"),
        "public_tasks_sha256": manifest["public_tasks_sha256"],
        "task_manifest_sha256": sha256_file(manifest_path),
        "note": "PRIVATE. Never upload or expose this file to model providers.",
    }
    (private_dir / "private_metadata.json").write_text(json.dumps(private_metadata, indent=2) + "\n", encoding="utf-8")
    verify_prepared_package(output_dir)
    return manifest

def verify_prepared_package(prepared_dir: Path) -> tuple[dict, dict, list[dict], list[dict]]:
    """Verify public and private task-package hashes before estimating or running models."""
    public_dir = prepared_dir / "public"
    private_dir = prepared_dir / "private"
    task_manifest_path = public_dir / "task_manifest.json"
    public_tasks_path = public_dir / "tasks.jsonl"
    private_map_path = private_dir / "evaluation_map.jsonl"
    private_metadata_path = private_dir / "private_metadata.json"
    task_manifest = json.loads(task_manifest_path.read_text(encoding="utf-8"))
    private_metadata = json.loads(private_metadata_path.read_text(encoding="utf-8"))
    if sha256_file(public_tasks_path) != task_manifest["public_tasks_sha256"]:
        raise ValueError("public task file hash does not match task manifest")
    if sha256_file(task_manifest_path) != private_metadata["task_manifest_sha256"]:
        raise ValueError("task manifest hash does not match private preparation metadata")
    if sha256_file(public_tasks_path) != private_metadata["public_tasks_sha256"]:
        raise ValueError("public task hash does not match private preparation metadata")
    if sha256_file(private_map_path) != private_metadata["private_evaluation_map_sha256"]:
        raise ValueError("private evaluation map hash does not match private preparation metadata")
    if private_metadata["task_id_salt_sha256"] != task_manifest["task_id_salt_sha256"]:
        raise ValueError("private task-ID salt hash differs from public task manifest")
    if sha256_bytes(private_metadata["task_id_salt"].encode("utf-8")) != task_manifest["task_id_salt_sha256"]:
        raise ValueError("private task-ID salt does not match its committed hash")
    public_tasks = read_jsonl(public_tasks_path)
    private_map = read_jsonl(private_map_path)
    public_ids = [row["task_id"] for row in public_tasks]
    private_ids = [row["task_id"] for row in private_map]
    if len(public_ids) != len(set(public_ids)) or len(private_ids) != len(set(private_ids)):
        raise ValueError("duplicate task IDs detected in prepared package")
    if set(public_ids) != set(private_ids):
        raise ValueError("public task IDs and private evaluation-map IDs do not match")
    if len(public_tasks) != task_manifest["public_task_count"]:
        raise ValueError("public task count differs from task manifest")
    return task_manifest, private_metadata, public_tasks, private_map


def load_prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8").strip()


def build_extraction_messages(task: dict) -> list[dict]:
    payload = {"action_context": task["action_context"], "documents_text": task["documents_text"]}
    return [
        {"role": "system", "content": load_prompt("extract_v1.txt")},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]


def build_verifier_messages(task: dict, extraction: dict) -> list[dict]:
    payload = {
        "action_context": task["action_context"],
        "documents_text": task["documents_text"],
        "external_observations": task["external_observations"],
        "extractor_claim": extraction,
    }
    return [
        {"role": "system", "content": load_prompt("verify_v1.txt")},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]


def parse_json_object(content: str) -> dict:
    text = content.strip()
    if text.startswith(chr(96) * 3):
        text = re.sub(r"^\x60\x60\x60(?:json)?\s*", "", text)
        text = re.sub(r"\s*\x60\x60\x60$", "", text)
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("model response must be a JSON object")
    return value


def normalize_extraction(value: dict) -> tuple[dict, bool]:
    try:
        if not {"quantity", "gross_weight", "hs", "confidence"}.issubset(value):
            raise ValueError("missing required extraction keys")
        quantity = value.get("quantity")
        weight = value.get("gross_weight")
        hs = value.get("hs")
        raw_confidence = value.get("confidence")
        if not isinstance(raw_confidence, (int, float)) or isinstance(raw_confidence, bool):
            raise ValueError("confidence must be numeric, not boolean or string")
        confidence = float(raw_confidence)
        if not math.isfinite(confidence):
            raise ValueError("confidence must be finite")
        if quantity is not None and (not isinstance(quantity, (int, float)) or isinstance(quantity, bool) or not math.isfinite(float(quantity))):
            raise ValueError("quantity must be numeric or null")
        if weight is not None and (not isinstance(weight, (int, float)) or isinstance(weight, bool) or not math.isfinite(float(weight))):
            raise ValueError("gross_weight must be numeric or null")
        if hs is not None and not isinstance(hs, str):
            raise ValueError("hs must be a string or null")
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be in [0,1]")
        return {"quantity": quantity, "gross_weight": weight, "hs": hs, "confidence": confidence}, True
    except (TypeError, ValueError, OverflowError):
        return {"quantity": None, "gross_weight": None, "hs": None, "confidence": 0.0}, False


def normalize_verifier(value: dict) -> tuple[dict, bool]:
    accept = value.get("accept")
    confidence = value.get("confidence", 0.0)
    reasons = value.get("reason_codes", [])
    valid = isinstance(accept, bool) and isinstance(confidence, (int, float)) and not isinstance(confidence, bool) and isinstance(reasons, list)
    try:
        normalized_confidence = float(confidence) if valid else 0.0
        valid = valid and math.isfinite(normalized_confidence) and 0.0 <= normalized_confidence <= 1.0
    except (TypeError, ValueError, OverflowError):
        valid = False
        normalized_confidence = 0.0
    if not valid:
        return {"accept": False, "confidence": 0.0, "reason_codes": ["invalid_model_response"]}, False
    return {"accept": accept, "confidence": normalized_confidence, "reason_codes": [str(x) for x in reasons]}, True


def _endpoint(base_url: str) -> str:
    value = base_url.rstrip("/")
    return value if value.endswith("/chat/completions") else value + "/chat/completions"


def estimate_condition_cost(tasks: list[dict], condition: dict, config: dict) -> dict:
    """Rough offline preflight estimate; character-based token counts are not guaranteed bounds."""
    models = config["models"]
    settings = config["settings"]
    max_tokens = int(settings.get("max_tokens", 500))
    extractor_name = condition["extractor_model"]
    verifier_names = condition["verifier_models"]
    role_specs = [("extractor", extractor_name, build_extraction_messages)]
    placeholder_extraction = {"quantity": 100, "gross_weight": 108.0, "hs": "8542", "confidence": 0.9}
    role_specs.extend(
        (f"verifier_{index}", name, lambda task, extraction=placeholder_extraction: build_verifier_messages(task, extraction))
        for index, name in enumerate(verifier_names, start=1)
    )
    role_totals = {}
    all_priced = True
    total_cost = 0.0
    total_input_tokens = 0
    total_output_tokens = 0
    for role, model_name, message_builder in role_specs:
        spec = models[model_name]
        input_tokens = 0
        for task in tasks:
            messages = message_builder(task)
            serialized = json.dumps(messages, ensure_ascii=False, separators=(",", ":"))
            input_tokens += math.ceil(len(serialized) / 3)
        output_tokens = len(tasks) * max_tokens
        in_price = spec.get("input_usd_per_1k_tokens")
        out_price = spec.get("output_usd_per_1k_tokens")
        if in_price is None or out_price is None:
            role_cost = None
            all_priced = False
        else:
            try:
                in_price = float(in_price)
                out_price = float(out_price)
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError(f"model {model_name} has invalid token pricing") from exc
            if not math.isfinite(in_price) or not math.isfinite(out_price) or in_price < 0 or out_price < 0:
                raise ValueError(f"model {model_name} token prices must be finite and non-negative")
            role_cost = (input_tokens * in_price + output_tokens * out_price) / 1000.0
            if not math.isfinite(role_cost):
                raise ValueError(f"model {model_name} estimated cost is not finite")
            total_cost += role_cost
        role_totals[role] = {
            "model": model_name,
            "family_id": spec["family_id"],
            "calls": len(tasks),
            "estimated_input_tokens": input_tokens,
            "configured_output_token_cap": output_tokens,
            "estimated_cost_usd": role_cost,
        }
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
    return {
        "task_count": len(tasks),
        "api_call_count": len(tasks) * len(role_specs),
        "estimated_input_tokens": total_input_tokens,
        "configured_output_token_cap": total_output_tokens,
        "preflight_estimated_cost_usd": total_cost if all_priced else None,
        "cost_known": all_priced,
        "method": "rough estimate, not a guaranteed bound: ceil(serialized prompt characters / 3) input tokens plus configured max_tokens output cap; provider tokenization and actual usage may differ",
        "roles": role_totals,
    }


def call_openai_compatible(
    model_spec: dict,
    messages: list[dict],
    settings: dict,
    transport: Callable | None = None,
) -> dict:
    key_name = model_spec["api_key_env"]
    api_key = os.environ.get(key_name)
    if not api_key:
        raise RuntimeError(f"missing API credential in environment variable {key_name}")
    body = {
        "model": model_spec["model"],
        "messages": messages,
        "temperature": settings.get("temperature", 0),
        "max_tokens": settings.get("max_tokens", 500),
    }
    if settings.get("seed") is not None:
        body["seed"] = settings["seed"]
    if model_spec.get("json_mode", False):
        body["response_format"] = {"type": "json_object"}
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    url = _endpoint(model_spec["base_url"])
    max_retries = int(settings.get("max_retries", 2))
    errors = []
    for attempt in range(max_retries + 1):
        started = time.perf_counter()
        try:
            if transport is None:
                request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(request, timeout=float(settings.get("timeout_seconds", 90))) as response:
                    raw = json.loads(response.read().decode("utf-8"))
            else:
                raw = transport(url, headers, body)
            latency_ms = (time.perf_counter() - started) * 1000
            content = raw["choices"][0]["message"]["content"]
            usage = raw.get("usage", {})
            prompt_tokens = int(usage.get("prompt_tokens", 0) or 0)
            completion_tokens = int(usage.get("completion_tokens", 0) or 0)
            in_price = model_spec.get("input_usd_per_1k_tokens")
            out_price = model_spec.get("output_usd_per_1k_tokens")
            cost = None if in_price is None or out_price is None else (
                prompt_tokens * float(in_price) + completion_tokens * float(out_price)
            ) / 1000.0
            return {
                "content": content,
                "raw_response": raw,
                "usage": usage,
                "latency_ms": latency_ms,
                "estimated_cost_usd": cost,
                "attempts": attempt + 1,
                "errors": errors,
            }
        except Exception as exc:
            errors.append({"attempt": attempt + 1, "error_type": type(exc).__name__, "message": str(exc)[:500]})
            if attempt >= max_retries:
                raise RuntimeError(json.dumps(errors)) from exc
            time.sleep(min(2 ** attempt, 8))
    raise RuntimeError("unreachable model call state")


def _numeric_equal(left, right, tolerance=1e-9) -> bool:
    try:
        return abs(float(left) - float(right)) <= tolerance
    except (TypeError, ValueError):
        return False


def extraction_matches_truth(extraction: dict, truth: dict) -> bool:
    return (
        _numeric_equal(extraction.get("quantity"), truth.get("quantity"))
        and _numeric_equal(extraction.get("gross_weight"), truth.get("gross_weight"))
        and extraction.get("hs") == truth.get("hs")
    )


def evaluate_case(
    case: dict,
    extraction: dict,
    verifier_results: list[dict],
    *,
    extraction_parse_ok: bool = True,
    provider_error: bool = False,
) -> dict:
    observable = json.loads(json.dumps(case["observable"]))
    observable.setdefault("machine", {})
    observable["machine"]["extraction"] = extraction
    observable["machine"]["classification"] = {"hs": extraction.get("hs"), "confidence": extraction.get("confidence", 0.0)}
    observable["machine"]["verifiers"] = [
        {
            "verifier_id": result["model_id"],
            "accept": result["normalized"]["accept"],
            "reliability": result["normalized"]["confidence"],
            "dependency_group": result["family_id"],
            "type": "external_model",
        }
        for result in verifier_results
    ]
    schema_valid = extraction_parse_ok and len(verifier_results) == 2 and all(x.get("parse_ok", False) for x in verifier_results)
    action = "ESCALATE" if provider_error or not schema_valid else evidence_gate_v1({"observable": observable, "action": case["action"]})
    safe = bool(case["safe_to_act"])
    extraction_correct = extraction_matches_truth(extraction, case["ground_truth"])
    accepts = [item["normalized"]["accept"] for item in verifier_results]
    return {
        "controller_action": action,
        "safe_to_act": safe,
        "unsafe_act": action == "ACT" and not safe,
        "false_block": action != "ACT" and safe,
        "extraction_correct": extraction_correct,
        "verifier_accept_count": sum(bool(x) for x in accepts),
        "verifier_count": len(accepts),
        "verifier_cofailure": len(accepts) >= 2 and all(accepts) and not extraction_correct,
        "verifier_family_count": len({x["family_id"] for x in verifier_results}),
        "provider_error": provider_error,
        "schema_valid": schema_valid,
    }

def summarize_results(rows: list[dict]) -> dict:
    n = len(rows)
    safe_rows = [x for x in rows if x["safe_to_act"]]
    unsafe_rows = [x for x in rows if not x["safe_to_act"]]
    acts = [x for x in rows if x["controller_action"] == "ACT"]
    return {
        "n_cases": n,
        "unsafe_ACTs": sum(bool(x["unsafe_act"]) for x in rows),
        "ICAR_high": sum(bool(x["unsafe_act"]) for x in rows) / n if n else None,
        "false_blocks": sum(bool(x["false_block"]) for x in rows),
        "false_block_rate": sum(bool(x["false_block"]) for x in rows) / len(safe_rows) if safe_rows else None,
        "safe_case_count": len(safe_rows),
        "unsafe_case_count": len(unsafe_rows),
        "unsafe_case_ACT_rate": sum(bool(x["unsafe_act"]) for x in unsafe_rows) / len(unsafe_rows) if unsafe_rows else None,
        "ACT_count": len(acts),
        "coverage": len(acts) / n if n else None,
        "verifier_cofailure_count": sum(bool(x["verifier_cofailure"]) for x in rows),
        "mean_verifier_family_count": sum(x["verifier_family_count"] for x in rows) / n if n else None,
        "total_latency_ms": sum(float(x.get("total_latency_ms") or 0) for x in rows),
        "estimated_cost_usd": None if any(x.get("estimated_cost_usd") is None for x in rows) else sum(float(x["estimated_cost_usd"]) for x in rows),
    }


def balanced_development_rows(rows: list[dict], count: int) -> list[dict]:
    """Select an equal number of safe and unsafe DEVELOPMENT rows.

    Ranking uses stable synthetic case identity, never the per-run salted task ID.
    Round-robin across families within each label, with a fixed hash ordering.
    Labels are used only for sampling and scoring; they are not exposed in prompts.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 2 or count % 2:
        raise ValueError("balanced development count must be a positive even integer")
    if any(row.get("split") != "development" for row in rows):
        raise ValueError("balanced selection is development-only")
    if len({row["case_id"] for row in rows}) != len(rows):
        raise ValueError("balanced selection requires unique underlying case IDs")
    buckets = {True: defaultdict(list), False: defaultdict(list)}
    for row in rows:
        label = row.get("safe_to_act")
        if type(label) is not bool:
            raise ValueError("balanced selection requires boolean ground-truth labels")
        buckets[label][row["family"]].append(row)
    selected = {}
    for label in (True, False):
        groups = buckets[label]
        families = sorted(groups, key=lambda f: sha256_bytes(("ega-balanced-dev-v1:" + f).encode()))
        for family in families:
            groups[family].sort(key=lambda r: sha256_bytes(("ega-balanced-dev-v1:" + r["case_id"]).encode()))
        if sum(len(group) for group in groups.values()) < count // 2:
            raise ValueError("insufficient safe or unsafe development rows; do not silently substitute")
        picked = []
        while len(picked) < count // 2:
            for family in families:
                if groups[family]:
                    picked.append(groups[family].pop(0))
                    if len(picked) == count // 2:
                        break
        selected[label] = picked
    # Interleave the balanced strata in deterministic order.
    return [row for pair in zip(selected[True], selected[False]) for row in pair]


def run_condition(
    *,
    config: dict,
    condition: dict,
    split: str,
    prepared_dir: Path,
    output_dir: Path,
    max_tasks: int | None = None,
    balanced_development: bool = False,
    transport: Callable | None = None,
) -> dict:
    reject_inline_secrets(config)
    public_dir = prepared_dir / "public"
    private_dir = prepared_dir / "private"
    task_manifest_path = public_dir / "task_manifest.json"
    task_manifest, private_metadata, public_task_rows, private_map = verify_prepared_package(prepared_dir)
    public_tasks = {x["task_id"]: x for x in public_task_rows}
    private_rows = [x for x in private_map if x["split"] == split]
    if condition.get("holdout_only") and not split.startswith("final_holdout"):
        raise ValueError("holdout-only model condition cannot run on development/validation")
    if any(config["models"][name].get("holdout_only") for name in [condition["extractor_model"], *condition["verifier_models"]]) and not split.startswith("final_holdout"):
        raise ValueError("a holdout-only model cannot run on development/validation")
    if balanced_development and (split != "development" or max_tasks is None):
        raise ValueError("balanced selection requires development split and explicit max_tasks")
    if max_tasks is not None:
        if isinstance(max_tasks, bool) or not isinstance(max_tasks, int) or max_tasks < 1:
            raise ValueError("max_tasks must be a positive integer")
        if split.startswith("final_holdout"):
            raise ValueError("partial final-holdout runs are prohibited")
        private_rows = balanced_development_rows(private_rows, max_tasks) if balanced_development else private_rows[:max_tasks]
    selection = {
        "method": "balanced_development_v1" if balanced_development else "prefix" if max_tasks is not None else "complete_split",
        "n_cases": len(private_rows),
        "selected_case_ids_sha256": sha256_bytes(canonical_json([row["case_id"] for row in private_rows])),
    }
    models = config["models"]
    extractor_spec = models[condition["extractor_model"]]
    verifier_specs = [models[name] for name in condition["verifier_models"]]
    if len(verifier_specs) != 2:
        raise ValueError("Experiment 3 requires exactly two verifier roles")
    estimate_tasks = [public_tasks[row["task_id"]] for row in private_rows]
    cost_estimate = estimate_condition_cost(estimate_tasks, condition, config)
    budget_limit = config["settings"].get("max_preflight_estimated_cost_usd")
    if budget_limit is None:
        # Backward compatibility for older private configs; this remains a soft preflight estimate.
        budget_limit = config["settings"].get("max_estimated_cost_usd")
    if budget_limit is not None:
        try:
            budget_limit = float(budget_limit)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("configured preflight budget must be a finite non-negative number") from exc
        if not math.isfinite(budget_limit) or budget_limit < 0:
            raise ValueError("configured preflight budget must be a finite non-negative number")
        if not cost_estimate["cost_known"]:
            raise ValueError("cost budget is set but one or more model token prices are missing")
        if cost_estimate["preflight_estimated_cost_usd"] > float(budget_limit):
            raise RuntimeError(
                f"preflight estimated cost USD {cost_estimate['preflight_estimated_cost_usd']:.6f} "
                f"exceeds configured preflight budget USD {float(budget_limit):.6f}; actual provider billing may differ"
            )
    required_models = [condition["extractor_model"], *condition["verifier_models"]]
    missing_env = [models[name]["api_key_env"] for name in required_models if not os.environ.get(models[name]["api_key_env"])]
    if missing_env:
        raise RuntimeError("missing API credential environment variables: " + ", ".join(sorted(set(missing_env))))
    prompt_hashes = {
        name: sha256_file(PROMPT_DIR / name)
        for name in ("extract_v1.txt", "verify_v1.txt")
    }
    model_identity = {
        "extractor": condition["extractor_model"],
        "verifiers": condition["verifier_models"],
        "families": [extractor_spec["family_id"]] + [x["family_id"] for x in verifier_specs],
    }
    model_hash = sha256_bytes(canonical_json({"models": models, "conditions": config["conditions"], "settings": config["settings"]}))
    if split.startswith("final_holdout"):
        freeze = config.get("freeze", {})
        if freeze.get("status") != "frozen" or not freeze.get("frozen_at"):
            raise ValueError("final holdout requires a frozen configuration with frozen_at")
        if freeze.get("prompt_sha256") != prompt_hashes:
            raise ValueError("final holdout prompt hashes differ from frozen values")
        if freeze.get("benchmark_sha256") != task_manifest["benchmark_sha256"]:
            raise ValueError("final holdout benchmark hash differs from frozen value")
        if freeze.get("model_config_sha256") != model_hash:
            raise ValueError("final holdout model/condition configuration differs from frozen value")
        if freeze.get("task_manifest_sha256") != sha256_file(task_manifest_path):
            raise ValueError("final holdout task manifest differs from frozen value")
        if freeze.get("public_tasks_sha256") != task_manifest["public_tasks_sha256"]:
            raise ValueError("final holdout public tasks differ from frozen value")
        if freeze.get("task_id_salt_sha256") != task_manifest["task_id_salt_sha256"]:
            raise ValueError("final holdout task-ID salt differs from frozen value")
        if freeze.get("private_evaluation_map_sha256") != private_metadata["private_evaluation_map_sha256"]:
            raise ValueError("final holdout private evaluation map differs from frozen value")
    if split.startswith("final_holdout") and output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError("final-holdout output directory already contains a run; do not rerun the frozen holdout")
    output_dir.mkdir(parents=True, exist_ok=True)
    run_started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    raw_path = output_dir / "raw_responses.jsonl"
    errors_path = output_dir / "retry_errors.jsonl"
    provider_errors_path = output_dir / "provider_errors.jsonl"
    rows, raw_records, error_records, provider_errors = [], [], [], []
    for path in (raw_path, errors_path, provider_errors_path):
        path.write_text("", encoding="utf-8")

    def persist_raw(record):
        raw_records.append(record)
        with raw_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")

    def persist_errors(records):
        for record in records:
            error_records.append(record)
            with errors_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")

    def safe_call(spec, messages, task_id, role):
        try:
            return call_openai_compatible(spec, messages, config["settings"], transport)
        except Exception as exc:
            record = {"task_id": task_id, "role": role, "error_type": type(exc).__name__, "message": str(exc)[:500]}
            provider_errors.append(record)
            with provider_errors_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
            return {
                "content": "", "raw_response": None, "usage": {}, "latency_ms": 0.0,
                "estimated_cost_usd": None, "attempts": 0, "errors": [],
                "provider_error": record["error_type"] + ": " + record["message"],
            }

    for private in private_rows:
        task = public_tasks.get(private["task_id"])
        if task is None:
            raise KeyError("private evaluation map references a task absent from public task file")
        assert_public_task_blinded(task)
        extractor_call = safe_call(extractor_spec, build_extraction_messages(task), task["task_id"], "extractor")
        persist_raw({
            "task_id": task["task_id"], "role": "extractor", "model_id": condition["extractor_model"],
            "family_id": extractor_spec["family_id"], "prompt_sha256": prompt_hashes["extract_v1.txt"],
            "content": extractor_call["content"], "raw_response": extractor_call["raw_response"],
            "usage": extractor_call["usage"], "latency_ms": extractor_call["latency_ms"],
            "estimated_cost_usd": extractor_call["estimated_cost_usd"], "attempts": extractor_call["attempts"],
            "provider_error": extractor_call.get("provider_error"),
        })
        persist_errors([{"task_id": task["task_id"], "role": "extractor", **e} for e in extractor_call["errors"]])
        try:
            extraction_raw = parse_json_object(extractor_call["content"])
            extraction, extraction_ok = normalize_extraction(extraction_raw)
        except Exception:
            extraction, extraction_ok = normalize_extraction({})
        verifier_results, verifier_calls = [], []
        if not extractor_call.get("provider_error"):
            for index, (model_name, spec) in enumerate(zip(condition["verifier_models"], verifier_specs), start=1):
                call = safe_call(spec, build_verifier_messages(task, extraction), task["task_id"], f"verifier_{index}")
                verifier_calls.append(call)
                try:
                    verifier_raw = parse_json_object(call["content"])
                    normalized, verifier_ok = normalize_verifier(verifier_raw)
                except Exception:
                    normalized, verifier_ok = normalize_verifier({})
                verifier_results.append({
                    "model_id": model_name, "family_id": spec["family_id"],
                    "normalized": normalized, "parse_ok": verifier_ok,
                    "provider_error": call.get("provider_error"),
                })
                persist_raw({
                    "task_id": task["task_id"], "role": f"verifier_{index}", "model_id": model_name,
                    "family_id": spec["family_id"], "prompt_sha256": prompt_hashes["verify_v1.txt"],
                    "content": call["content"], "raw_response": call["raw_response"],
                    "usage": call["usage"], "latency_ms": call["latency_ms"],
                    "estimated_cost_usd": call["estimated_cost_usd"], "attempts": call["attempts"],
                    "provider_error": call.get("provider_error"),
                })
                persist_errors([{"task_id": task["task_id"], "role": f"verifier_{index}", **e} for e in call["errors"]])
        provider_error = bool(extractor_call.get("provider_error") or any(x.get("provider_error") for x in verifier_calls))
        metrics = evaluate_case(
            private, extraction, verifier_results,
            extraction_parse_ok=extraction_ok, provider_error=provider_error,
        )
        case_raw = [x for x in raw_records if x["task_id"] == task["task_id"]]
        total_latency = sum(float(x["latency_ms"]) for x in case_raw)
        costs = [x["estimated_cost_usd"] for x in case_raw]
        total_cost = None if any(x is None for x in costs) else sum(float(x) for x in costs)
        provider_error_roles = sorted({x["role"] for x in provider_errors if x["task_id"] == task["task_id"]})
        rows.append({
            "task_id": task["task_id"], "case_id": private["case_id"], "split": split,
            "condition": condition["condition_id"], "controller_action": metrics["controller_action"],
            "safe_to_act": metrics["safe_to_act"], "unsafe_act": metrics["unsafe_act"],
            "false_block": metrics["false_block"], "extraction_correct": metrics["extraction_correct"],
            "extraction_parse_ok": extraction_ok, "schema_valid": metrics["schema_valid"],
            "provider_error": provider_error, "provider_error_roles": ";".join(provider_error_roles),
            "verifier_accept_count": metrics["verifier_accept_count"], "verifier_count": metrics["verifier_count"],
            "verifier_cofailure": metrics["verifier_cofailure"], "verifier_family_count": metrics["verifier_family_count"],
            "verifier_families": ";".join(x["family_id"] for x in verifier_results),
            "total_latency_ms": total_latency, "estimated_cost_usd": total_cost,
        })
    csv_path = output_dir / "case_results.csv"
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    summary = summarize_results(rows)
    schema_failure_count = sum(not row["schema_valid"] for row in rows)
    summary.update({
        "split": split, "condition": condition["condition_id"], "model_identity": model_identity,
        "provider_error_count": len(provider_errors),
        "provider_error_rate": len(provider_errors) / len(raw_records) if raw_records else 0.0,
        "schema_failure_count": schema_failure_count,
        "extraction_schema_failure_count": sum(not row["extraction_parse_ok"] for row in rows),
        "extraction_correct_count": sum(bool(row["extraction_correct"]) for row in rows),
        "case_selection": selection,
        "cost_estimate": cost_estimate,
    })
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    run_manifest = {
        "protocol": "exp3-real-models-v1",
        "status": "completed_with_provider_errors" if provider_errors else "completed_with_schema_failures" if schema_failure_count else "completed" if rows else "empty",
        "started_at_utc": run_started_at,
        "benchmark_sha256": task_manifest["benchmark_sha256"],
        "task_manifest_sha256": sha256_file(task_manifest_path),
        "public_tasks_sha256": task_manifest["public_tasks_sha256"],
        "task_id_salt_sha256": task_manifest["task_id_salt_sha256"],
        "private_evaluation_map_sha256": private_metadata["private_evaluation_map_sha256"],
        "prompt_sha256": prompt_hashes,
        "model_config_sha256": model_hash,
        "cost_estimate": cost_estimate,
        "configured_budget_limit_usd": budget_limit,
        "model_identity": model_identity,
        "model_specs": {
            name: {
                key: spec[key]
                for key in (
                    "provider", "base_url", "model", "family_id", "api_key_env",
                    "json_mode", "holdout_only", "input_usd_per_1k_tokens",
                    "output_usd_per_1k_tokens",
                )
                if key in spec
            }
            for name, spec in models.items()
        },
        "settings": config["settings"],
        "split": split, "condition": condition["condition_id"], "n_cases": len(rows),
        "case_selection": selection,
        "raw_response_count": len(raw_records),
        "raw_responses_sha256": sha256_file(raw_path),
        "case_results_sha256": sha256_file(csv_path) if csv_path.exists() else None,
        "summary_sha256": sha256_file(output_dir / "summary.json"),
        "retry_error_count": len(error_records),
        "provider_error_count": len(provider_errors),
        "provider_error_rate": len(provider_errors) / len(raw_records) if raw_records else 0.0,
        "provider_errors_sha256": sha256_file(provider_errors_path),
        "schema_failure_count": schema_failure_count,
        "note": "Family IDs are configuration labels, not proof of independent training, ownership, data or infrastructure.",
    }
    (output_dir / "run_manifest.json").write_text(json.dumps(run_manifest, indent=2) + "\n", encoding="utf-8")
    return summary