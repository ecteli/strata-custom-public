#!/usr/bin/env python3
"""Run the deterministic virtual-tool campaign against an already-running Strata API."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import pathlib
import signal
import sys
import time

from agent_loop import atomic_json, run_agent_case
from api_client import StrataClient
from fixture_builder import build_all
from offline_checks import run as offline_checks
from scoring import score_result
from tokenizer_utils import QwenTokenizer

ROOT = pathlib.Path(__file__).resolve().parent
STOP = False


def request_stop(_signum, _frame):
    global STOP
    STOP = True


def canonical_sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kv", choices=("q4_0", "int8"), required=True,
                        help="the KV mode already selected in the serving runtime")
    parser.add_argument("--max-context", type=int, required=True,
                        help="the active server's verified maximum context; this runner never changes it")
    parser.add_argument("--context-targets", default="8000,30000,60000")
    parser.add_argument("--seeds", default="42,123")
    parser.add_argument("--efforts", default="low,high")
    parser.add_argument("--limit", type=int, default=0, help="optional cap on new cases")
    parser.add_argument("--output-dir", type=pathlib.Path, default=ROOT / ".local-results")
    parser.add_argument("--model-id", default=os.environ.get("STRATA_MODEL_ID", "qwen4"))
    parser.add_argument("--model-sha256", required=True)
    parser.add_argument("--engine-sha256", required=True)
    parser.add_argument("--runtime-config-sha256", required=True)
    args = parser.parse_args()
    contexts = [int(x) for x in args.context_targets.split(",") if x]
    seeds = [int(x) for x in args.seeds.split(",") if x]
    efforts = [x.strip().lower() for x in args.efforts.split(",") if x.strip()]
    if not contexts or any(x <= 0 or x >= args.max_context for x in contexts):
        parser.error("context targets must be positive and leave output room below --max-context")
    if not seeds or not efforts or any(x not in ("low", "high") for x in efforts):
        parser.error("seeds must be nonempty and efforts may only be low,high")
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, request_stop)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    lock_file = (args.output_dir / "campaign.lock").open("a+")
    try:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another benchmark runner holds campaign.lock", file=sys.stderr)
        return 2

    checks = offline_checks()
    if not checks.get("passed"):
        raise RuntimeError("deterministic virtual-tool checks failed; no model requests sent")
    fixture_manifest_path = ROOT / "fixtures" / "main-manifest.json"
    if not fixture_manifest_path.exists():
        build_all()
    fixture_manifest = json.loads(fixture_manifest_path.read_text(encoding="utf-8"))
    tokenizer = QwenTokenizer.load()
    api = StrataClient()
    status, models = api.get_json("/v1/models")
    model_ids = {row.get("id") for row in (models.get("data") or []) if isinstance(row, dict)} \
        if isinstance(models, dict) else set()
    if status != 200 or args.model_id not in model_ids:
        raise RuntimeError(f"Strata API did not report requested model id {args.model_id!r}")

    identity = {
        "schema_version": 1,
        "kv": args.kv,
        "maximum_context_tokens": args.max_context,
        "model_id": args.model_id,
        "model_sha256": args.model_sha256,
        "engine_sha256": args.engine_sha256,
        "runtime_config_sha256": args.runtime_config_sha256,
        "fixture_manifest_sha256": fixture_manifest.get("manifest_sha256"),
        "tokenizer_sha256": tokenizer.token_files_sha256(),
        "source_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("agent_loop.py", "api_client.py", "scenarios.py", "scoring.py",
                         "virtual_tools.py", "tokenizer_utils.py", "fixture_builder.py", "run.py")
        },
        "sampling": {"temperature": 0.0, "top_p": 1.0, "seeds": seeds,
                     "efforts": efforts, "max_tokens_per_request": 6144,
                     "max_completion_tokens_per_run": 24576, "max_agent_steps": 16},
        "note": "The operator verifies the serving profile before launch; the runner never changes models or runtime settings.",
    }
    identity_sha = canonical_sha(identity)
    manifest_path = args.output_dir / "campaign-manifest.json"
    if manifest_path.exists():
        prior = json.loads(manifest_path.read_text(encoding="utf-8"))
        if prior.get("identity_sha256") != identity_sha:
            raise RuntimeError("campaign identity changed; refusing to overwrite or resume")
    else:
        atomic_json(manifest_path, {**identity, "identity_sha256": identity_sha, "created_at": time.time()})

    cases = [(f"S{i:02d}", context, seed, effort)
             for context in contexts
             for i in range(1, 11)
             for seed in seeds
             for effort in efforts]
    completed_new = 0
    for index, (scenario_id, context, seed, effort) in enumerate(cases, start=1):
        if STOP or (args.limit > 0 and completed_new >= args.limit):
            break
        fixture_path = ROOT / "fixtures" / scenario_id / f"{context // 1000}k.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        fixture_sha = fixture.get("fixture_sha256")
        name = f"{scenario_id}-{context // 1000}k-seed{seed}-{effort}.json"
        output = args.output_dir / args.kv / effort / name
        checkpoint = output.with_suffix(".checkpoint.json")
        if output.exists():
            saved = json.loads(output.read_text(encoding="utf-8"))
            if saved.get("profile_manifest_sha256") != identity_sha or saved.get("fixture_sha256") != fixture_sha:
                raise RuntimeError(f"existing result identity differs: {name}")
            continue
        resume = json.loads(checkpoint.read_text(encoding="utf-8")) if checkpoint.exists() else None
        if resume and (resume.get("profile_manifest_sha256") != identity_sha or resume.get("fixture_sha256") != fixture_sha):
            raise RuntimeError(f"checkpoint identity differs: {name}")
        result = run_agent_case(
            kv=args.kv, effort=effort, seed=seed, scenario_id=scenario_id,
            context_target=context, user_prompt=fixture["user_message"],
            fixture_sha256=fixture_sha, profile_manifest_sha256=identity_sha,
            api=api, tokenizer=tokenizer, checkpoint_path=checkpoint,
            resume=resume, profile_max_context=args.max_context,
            stop_requested=lambda: STOP,
        )
        result["score"] = score_result(result)
        result["campaign_case_index"] = index
        atomic_json(output, result)
        completed_new += 1
        print(f"[{index}/{len(cases)}] {scenario_id} {context} seed={seed} {effort}: {result['classification']} score={result['score']['raw_score']}", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
