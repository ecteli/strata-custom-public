"""Build deterministic, semantically varied initial contexts at measured Qwen4 token lengths."""
from __future__ import annotations

import hashlib
import json
import pathlib

from scenarios import SCENARIOS, SYSTEM_PROMPT, context_prompt, context_records
from tokenizer_utils import QwenTokenizer, request_shell
from virtual_tools import tool_schemas

ROOT = pathlib.Path(__file__).resolve().parent
TARGETS = (8000, 30000, 60000)


def canonical_sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _request(scenario_id: str, user: str, effort: str) -> dict:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]
    return request_shell(messages, tool_schemas(scenario_id), effort, seed=42, max_tokens=6144)


def _context_for(scenario_id: str, count: int) -> tuple[list[str], str]:
    records = context_records(scenario_id, count)
    return records, context_prompt(scenario_id, records, SCENARIOS[scenario_id]["task"])


def _measure(tok: QwenTokenizer, scenario_id: str, user: str, effort: str = "high") -> int:
    return tok.count(_request(scenario_id, user, effort))


def build_one(tok: QwenTokenizer, scenario_id: str, target: int) -> dict:
    lo, hi = 0, 32
    while True:
        _, user = _context_for(scenario_id, hi)
        if _measure(tok, scenario_id, user) >= target or hi >= 4096:
            break
        hi *= 2
    best_count, best_records, best_user = 0, [], ""
    left, right = lo, hi
    while left <= right:
        mid = (left + right) // 2
        records, user = _context_for(scenario_id, mid)
        size = _measure(tok, scenario_id, user)
        if size <= target:
            if size > best_count:
                best_count, best_records, best_user = size, records, user
            left = mid + 1
        else:
            right = mid - 1
    # Record lengths are varied, and the final task is kept whole. Never pad with repeated filler merely to hit an exact number.
    counts = {effort: _measure(tok, scenario_id, best_user, effort) for effort in ("high", "low")}
    payload = {
        "schema_version": 1,
        "scenario_id": scenario_id,
        "context_target_tokens": target,
        "archive_record_count": len(best_records),
        "system_prompt": SYSTEM_PROMPT,
        "user_message": best_user,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": best_user}],
        "tool_schemas": tool_schemas(scenario_id),
        "initial_prompt_tokens_by_effort": counts,
        "token_target_delta_by_effort": {k: v - target for k, v in counts.items()},
        "content_sha256": hashlib.sha256(best_user.encode("utf-8")).hexdigest(),
    }
    payload["fixture_sha256"] = canonical_sha(payload)
    path = ROOT / "fixtures" / scenario_id / f"{target // 1000}k.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    payload["path"] = str(path)
    return payload


def build_all() -> dict:
    tok = QwenTokenizer.load()
    entries = []
    for scenario_id in SCENARIOS:
        for target in TARGETS:
            fixture = build_one(tok, scenario_id, target)
            path = pathlib.Path(fixture["path"])
            entries.append({k: fixture[k] for k in ("scenario_id", "context_target_tokens", "archive_record_count", "path", "fixture_sha256", "content_sha256", "initial_prompt_tokens_by_effort", "token_target_delta_by_effort")}
                           | {"fixture_file_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest = {"schema_version": 1, "tokenizer_files_sha256": tok.token_files_sha256(), "fixtures": entries}
    manifest["manifest_sha256"] = canonical_sha(manifest)
    path = ROOT / "fixtures" / "main-manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = build_all()
    print(json.dumps({"manifest_sha256": result["manifest_sha256"], "fixture_count": len(result["fixtures"]),
                      "actual_prompt_tokens": [{"scenario_id": x["scenario_id"], "target": x["context_target_tokens"], "actual": x["initial_prompt_tokens_by_effort"]} for x in result["fixtures"]]}, ensure_ascii=False, indent=2))
