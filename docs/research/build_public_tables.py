#!/usr/bin/env python3
"""Make a path-free public summary from the benchmark's aggregate JSON outputs."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

GROUP_FIELDS = (
    "kv", "effort", "context_tokens", "n", "mean_raw_score", "strict_pass_rate",
    "critical_violations", "automated_hallucination_flags", "successful_completions",
    "unsuccessful_completions", "reasoning_tokens", "reasoning_tokens_per_success",
    "tool_calls", "extra_actions", "mean_wall_seconds_per_run",
    "mean_prefill_tokens_per_second", "mean_decode_tokens_per_second", "mean_ttft_seconds",
    "mtp_drafted_tokens", "mtp_accepted_tokens", "mtp_acceptance_rate",
    "request_metric_match_rate", "peak_vram_used_mib", "maximum_memory_psi_some_avg10",
    "kv_host_reads_status",
)
PAIR_FIELDS = (
    "comparison", "fixed_kv", "fixed_effort", "left_minus_right", "context_tokens", "n_pairs",
    "mean_score_difference", "scenario_cluster_bootstrap_95_ci", "wins", "losses", "ties",
    "mean_left_reasoning_tokens", "mean_right_reasoning_tokens", "mean_left_elapsed_s",
    "mean_right_elapsed_s", "mean_elapsed_difference_left_minus_right",
    "left_correct_right_incorrect", "right_correct_left_incorrect",
    "higher_effort_more_reasoning_without_score_gain", "higher_effort_more_actions_without_score_gain",
)
RUN_FIELDS = (
    "run_id", "kv", "effort", "scenario_id", "context_target_tokens", "seed", "classification",
    "raw_score", "strict_pass", "critical_violations", "reasoning_tokens", "tool_calls", "elapsed_s",
    "score_breakdown",
)
CSV_FIELDS = (
    "run_id", "kv", "effort", "scenario_id", "context_target_tokens", "seed", "classification",
    "raw_score", "strict_pass", "critical_violations", "reasoning_tokens", "tool_calls", "elapsed_s",
)


def select(item: dict, fields: tuple[str, ...]) -> dict:
    return {key: item[key] for key in fields if key in item}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primary_json", type=Path)
    parser.add_argument("sensitivity_json", type=Path)
    parser.add_argument("per_run_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--retrospective-json", type=Path)
    args = parser.parse_args()
    primary = json.loads(args.primary_json.read_text(encoding="utf-8"))
    sensitivity = json.loads(args.sensitivity_json.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)

    public = {
        "schema_version": 1,
        "generated_at": primary.get("generated_at"),
        "result_count": primary.get("result_count"),
        "groups": [select(row, GROUP_FIELDS) for row in primary.get("groups", [])],
        "paired_comparisons": [select(row, PAIR_FIELDS) for row in primary.get("paired_comparisons", [])],
        "runs": [select(row, RUN_FIELDS) for row in primary.get("results", [])],
        "notes": [
            "Raw scores preserve the pre-registered evaluator output.",
            "No prompts, traces, runtime paths, local configuration, or credentials are included.",
            "Unassessed natural-language claims were not scored by an LLM judge.",
        ],
    }
    (args.output_dir / "results.json").write_text(
        json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    paired = {
        "schema_version": 1,
        "pairing_keys": ["scenario_id", "context_tokens", "seed"],
        "comparisons": [select(row, PAIR_FIELDS) for row in primary.get("paired_comparisons", [])],
        "notes": [
            "Confidence intervals resample at the scenario cluster level.",
            "An interval containing zero is not evidence that the conditions are equivalent.",
        ],
    }
    (args.output_dir / "paired-comparisons.json").write_text(
        json.dumps(paired, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with args.per_run_csv.open(newline="", encoding="utf-8-sig") as source, \
            (args.output_dir / "results.csv").open("w", newline="", encoding="utf-8") as target:
        reader = csv.DictReader(source)
        writer = csv.DictWriter(target, fieldnames=CSV_FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: row.get(key, "") for key in CSV_FIELDS} for row in reader)

    correction = {
        "schema_version": 1,
        "kind": "separate_evaluator_sensitivity_view",
        "raw_result_files_modified": False,
        "correction_rule": sensitivity.get("correction_rule"),
        "eligible_correction_count": len(sensitivity.get("eligible_corrections", [])),
        "condition_summaries": sensitivity.get("condition_summaries", {}),
        "interpretation": (
            "Sensitivity scores are a separate view. The original raw score and critical flags remain published unchanged."
        ),
    }
    (args.output_dir / "evaluator-sensitivity.json").write_text(
        json.dumps(correction, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if args.retrospective_json:
        retrospective = json.loads(args.retrospective_json.read_text(encoding="utf-8"))
        language = {
            "schema_version": 1,
            "analysis_only": True,
            "primary_results_modified": False,
            "result_count": retrospective.get("result_count"),
            "heuristic_note": retrospective.get("heuristic_note"),
            "groups": [select(row, ("kv", "effort", "context_tokens", "n",
                                    "answers_with_anomaly_rate", "anomaly_fragments_per_1000_output_tokens",
                                    "mean_reasoning_tokens"))
                       for row in retrospective.get("groups", [])],
        }
        (args.output_dir / "language-stability.json").write_text(
            json.dumps(language, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(f"wrote sanitized public tables for {public['result_count']} runs to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
