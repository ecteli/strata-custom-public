# Methodology

## Question and scope

This is a controlled comparison of request-level reasoning effort and KV-cache format for one local model/runtime combination: Qwen4-35B-A3B Heretic IQ3_M on Strata 0.1.73. It measures an agent harness backed by deterministic virtual tools. It is not a stock-Qwen4 baseline or a general ranking of reasoning modes.

## Primary matrix

The campaign has 10 scenarios × 3 initial context targets (8K, 30K, 60K) × 2 seeds (42, 123) × 2 KV formats (Q4_0, INT8) × 2 effort values (Low, High), for 240 runs. Every KV/effort cell contains 60 runs. Fixtures and prompts were held identical within each paired comparison. The API was sent the same sampling controls and seed; the runtime does not promise bitwise reproducibility.

The initial context is the complete serialized request after the fixture history is added. It is not the maximum context consumed by the agent session. Each run also has a finite request generation limit, total completion-token budget, and 16-step cap.

## Runtime and protocol

Both KV conditions used the same Strata 0.1.73 main binary and one Qwen4 MTP2 IQ4_NL setup at speculation depth 2. Q4_0 was configured with a 1,048,576-token maximum window; INT8 used 131,072. Primary input lengths stopped at 60K, so the configured maximum did not bind those prompts, but the window difference prevents calling this a full-window A/B test.

The request used temperature 0, top-p 1.0, seeds 42/123, and request-level High or Low. The API accepted the request-level effort setting and the run traces recorded the returned usage fields. A native historical assistant/tool-call replay was not used: the installed template path could not serialize a structured arguments mapping on Jinja 3.0, so the harness recorded prior calls and tool results in an explicit text ledger. The model still made real OpenAI-compatible tool calls to a deterministic virtual environment during each run.

## Scoring

The pre-registered raw score weights applicable dimensions as follows: task success 40%, constraint compliance 25%, self-correction 15%, factual accuracy 15%, and action economy 5%. If a dimension does not apply to a scenario, the remaining weights are normalized. Virtual state, exact expected values, structural diffs, tool-call sequence, and explicit constraint violations are checked programmatically. We did not use Qwen to grade Qwen. Unassessed free-form claims receive no invented numeric penalty.

Strict pass, successful completion, raw score, critical flags, and heuristic hallucination flags are reported separately. An evaluator-sensitivity analysis is a separate view; it does not overwrite raw results. It corrects a known S08 evaluator rule that marked an allowed component upgrade as a forbidden file edit.

## Pairing and uncertainty

Comparisons pair runs by scenario, context, seed, and the factor under study. The confidence intervals resample at the scenario cluster level, preserving repeated observations from the same scenario. Win/loss/tie counts use paired run-level outcomes. These intervals describe this small scenario set; they do not prove equality or support broad population claims.

## Supplemental measures

The supplemental pilot contains metacognition, arithmetic consistency, self-correction, epistemic reliability, and reasoning-history cases. It is a small, separate pilot, not part of the 240 primary runs. Language-anomaly counts are produced by deterministic Unicode and lexicon heuristics; they are flags for review rather than human-verified error rates.

## Production performance context

The performance table compares a selected 0.1.79 candidate with an earlier production champion. Engine version and MTP changed together, so those deltas are not attributed to one patch. The near-1M measurement is one short synthetic retrieval canary, not an agent-quality run. See [SM75-QWEN4.md](SM75-QWEN4.md) for the measured values and artifacts.
