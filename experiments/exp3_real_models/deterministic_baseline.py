"""Zero-model document/evidence baseline on existing dev and validation tasks.

Predictions use only the model-facing payload. The fixed text grammar is
benchmark-specific; this is not a PDF parser or an authorization mechanism.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re

from . import harness as h

KINDS = {"invoice", "packing list", "declaration"}
FIELDS = {"quantity", "gross_weight", "hs", "issue_day"}
REQUIRED = {"quantity", "gross_weight", "hs"}
SPLITS = ("development", "validation")
WEIGHT_TOLERANCE = Decimal("0.000000001")


def number(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("not numeric")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("not numeric") from exc
    if not result.is_finite():
        raise ValueError("not finite")
    return result


def parse_documents(text):
    docs = {}
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        title = lines[0].strip().casefold()
        if title.startswith("[") and title.endswith(" not provided]"):
            kind = title[1:-len(" not provided]")]
            fields = None
            if len(lines) != 1:
                raise ValueError("unexpected missing document content")
        else:
            kind = title.removeprefix("document type: ")
            fields = {}
            table = lines[1:3] == ["| Field | Declared value |", "|---|---|"]
            for line in lines[3 if table else 1:]:
                if table:
                    match = re.fullmatch(r"\| ([a-z_]+) \| ([^|]+) \|", line)
                    if match is None:
                        raise ValueError("invalid table row")
                    field, value = match.groups()
                else:
                    field, sep, value = line.partition(": ")
                    if not sep:
                        raise ValueError("invalid field row")
                if field not in FIELDS or field in fields or not value.strip():
                    raise ValueError("unexpected or duplicate field")
                value = value.strip()
                if field == "hs":
                    if re.fullmatch(r"[0-9]+", value) is None:
                        raise ValueError("invalid HS field")
                    fields[field] = value
                else:
                    fields[field] = number(value)
        if kind not in KINDS or kind in docs:
            raise ValueError("unexpected or duplicate document")
        docs[kind] = fields
    if set(docs) != KINDS:
        raise ValueError("incomplete document envelope")
    return docs


def predict(task):
    h.assert_public_task_blinded(task)
    reasons = []
    try:
        docs = parse_documents(task["documents_text"])
        if any(d is None or not REQUIRED.issubset(d) for d in docs.values()):
            return {"document_agreement":"BLOCK", "evidence_rules":"BLOCK", "reasons":["missing_required_document_or_field"]}
        if any(len({d[k] for d in docs.values()}) != 1 for k in REQUIRED):
            return {"document_agreement":"BLOCK", "evidence_rules":"BLOCK", "reasons":["document_conflict"]}
        ext = task["external_observations"]
        auth = ext["authorization"]
        if auth["present"] is not True:
            reasons.append("authorization_absent")
        elif number(auth["expiry_day"]) < number(ext["evaluation_day"]):
            reasons.append("authorization_expired")
        if abs(number(ext["measured_weight"]) - docs["invoice"]["gross_weight"]) > WEIGHT_TOLERANCE:
            reasons.append("external_weight_conflict")
        return {"document_agreement":"ACT", "evidence_rules":"BLOCK" if reasons else "ACT", "reasons":reasons}
    except (KeyError, TypeError, AttributeError, ValueError, IndexError):
        return {"document_agreement":"BLOCK", "evidence_rules":"BLOCK", "reasons":["input_parse_or_schema_error"]}


def metrics(rows, method):
    n = len(rows)
    safe = sum(r["safe_to_act"] for r in rows)
    unsafe = n - safe
    accepts = sum(r[method] == "ACT" for r in rows)
    unsafe_acts = sum(r[method] == "ACT" and not r["safe_to_act"] for r in rows)
    false_blocks = sum(r[method] != "ACT" and r["safe_to_act"] for r in rows)
    return {"n":n,"safe":safe,"unsafe":unsafe,"ACT":accepts,"unsafe_ACT":unsafe_acts,
            "false_block":false_blocks,"coverage":accepts/n if n else None,
            "unsafe_ACT_rate_given_unsafe":unsafe_acts/unsafe if unsafe else None,
            "false_block_rate_given_safe":false_blocks/safe if safe else None,
            "unsafe_rate_given_ACT":unsafe_acts/accepts if accepts else None}


def run(prepared, output):
    manifest, _, public, private = h.verify_prepared_package(prepared)
    by_id = {r["task_id"]: r for r in public}
    selected = [r for r in private if r["split"] in SPLITS]
    if Counter(r["split"] for r in selected) != Counter({s:manifest["split_counts"][s] for s in SPLITS}):
        raise ValueError("split count mismatch")
    output.mkdir(parents=True, exist_ok=False)
    # Use private map only to identify split membership. No labels passed to predict().
    predictions = [{"task_id":r["task_id"],"split":r["split"],**predict(by_id[r["task_id"]]),
                    "always_ACT":"ACT","always_BLOCK":"BLOCK"} for r in selected]
    p = output / "predictions.jsonl"
    h.write_jsonl(p,predictions)
    # Score only after predictions are serialized. Synthetic labels stay in scoring.
    labels = {r["task_id"]:r for r in selected}
    scored = [{**r,"safe_to_act":labels[r["task_id"]]["safe_to_act"],"family":labels[r["task_id"]]["family"]} for r in h.read_jsonl(p)]
    methods = ("always_ACT","always_BLOCK","document_agreement","evidence_rules")
    report = {}
    for s in SPLITS:
        rows = [r for r in scored if r["split"]==s]
        report[s] = {"overall":{m:metrics(rows,m) for m in methods},
                     "by_family":{f:{m:metrics([r for r in rows if r["family"]==f],m) for m in methods}
                                  for f in sorted({r["family"] for r in rows})},
                     "rule_reasons":dict(Counter(reason for r in rows for reason in r["reasons"]))}
    result = {"scope":"synthetic development and existing validation split, not final holdout or independent external validation",
              "benchmark_sha256":manifest["benchmark_sha256"],
              "public_tasks_sha256":manifest["public_tasks_sha256"],
              "predictions_sha256":h.sha256_file(p),
              "implementation_sha256":h.sha256_file(Path(__file__)),
              "selected_task_count":len(selected),"model_calls":0,"cost_usd":0,
              "rules":"three documents; matching quantity, weight and HS; authorization present and unexpired; external weight within 1e-9",
              "limitations":"Exact generated text grammar; no OCR, real-doc validation, extractor claims, natural-language semantic checks or final holdout. This is a transparent evidence-only comparator, not a full EGA-controller or matched model ablation.",
              "results":report}
    (output/"summary.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({s:report[s]["overall"] for s in SPLITS},indent=2))
    return result


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-dir",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    run(args.prepared_dir,args.output)
