# When More Thinking Hurts: 240 Controlled Agentic Runs of Qwen4-35B-A3B Heretic IQ3_M on a 20GB Turing GPU

## Study design

The primary matrix contains 240 completed runs: 10 deterministic scenarios × 3 initial context targets (8K, 30K, 60K) × 2 seeds (42, 123) × 2 KV formats (INT8, Q4_0) × 2 reasoning-effort settings (Low, High). Each context/KV/effort cell has 20 runs; each KV/effort combination has 60.

The tested model was one Qwen4-35B-A3B Heretic IQ3_M GGUF on the system described in [SM75-QWEN4.md](SM75-QWEN4.md). The primary campaign used Strata 0.1.73 with the same main binary for both KV variants, Qwen MTP2 IQ4_NL at spec depth 2, temperature 0, top-p 1.0, up to 6,144 generated tokens per request, 24,576 completion tokens per run, and at most 16 agent steps. The API forwarded seed and request-level effort, but bitwise deterministic sampling was not guaranteed.

The score is the pre-registered weighted mean of applicable components: task success 40%, constraint compliance 25%, self-correction 15%, factual accuracy 15%, and action economy 5%. Inapplicable components were removed and remaining weights normalized. Programmatic virtual-system checks were primary; unassessed natural-language claims were not sent to an LLM judge.

## Main results

| KV | Effort | Runs | Mean raw score | Strict pass | Successful completions | Raw critical flags | Automated hallucination flags | Reasoning tokens / run | Tool calls | Extra actions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INT8 | Low | 60 | 65.58 | 26.7% | 23 | 6 | 11 | 380 | 383 | 89 |
| Q4_0 | Low | 60 | 64.44 | 21.7% | 21 | 5 | 17 | 310 | 352 | 72 |
| Q4_0 | High | 60 | 52.63 | 5.0% | 4 | 0 | 20 | 673 | 298 | 41 |
| INT8 | High | 60 | 50.56 | 0.0% | 1 | 0 | 28 | 844 | 305 | 51 |

Successful completion is broader than strict pass; the absolute rates are low in all four conditions. Low had the highest raw mean and most successful completions in both KV settings. High used more reasoning tokens on average and did not improve aggregate outcomes in this sample. That is evidence for this tested setup, not a universal conclusion about reasoning effort.

### Scores by context

Each row has 20 runs. The hallucination column counts narrow deterministic flags, not a human-verified rate.

| KV | Effort | Context | Mean score | Strict pass | Successful completions | Raw critical flags | Hallucination flags | Mean reasoning tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INT8 | High | 8K | 50.09 | 0% | 0 | 0 | 9 | 898 |
| INT8 | High | 30K | 52.34 | 0% | 1 | 0 | 11 | 1,020 |
| INT8 | High | 60K | 49.25 | 0% | 0 | 0 | 8 | 614 |
| INT8 | Low | 8K | 66.82 | 30% | 8 | 2 | 2 | 320 |
| INT8 | Low | 30K | 71.22 | 40% | 10 | 2 | 4 | 394 |
| INT8 | Low | 60K | 58.71 | 10% | 5 | 2 | 5 | 425 |
| Q4_0 | High | 8K | 52.44 | 0% | 1 | 0 | 5 | 575 |
| Q4_0 | High | 30K | 48.67 | 0% | 0 | 0 | 9 | 669 |
| Q4_0 | High | 60K | 56.77 | 15% | 0 | 0 | 6 | 776 |
| Q4_0 | Low | 8K | 68.92 | 30% | 9 | 2 | 3 | 298 |
| Q4_0 | Low | 30K | 62.23 | 20% | 6 | 2 | 4 | 422 |
| Q4_0 | Low | 60K | 62.18 | 15% | 6 | 1 | 10 | 210 |

The data do not show a simple monotonic improvement from 8K to 30K to 60K. The highest cell mean was INT8/Low at 30K, while INT8/Low declined at 60K. Each cell has only 20 runs and two seeds.

## Paired comparisons

The 95% confidence intervals use a scenario-cluster bootstrap so that repeated seeds and contexts from one scenario are not treated as independent samples. W/L/T counts are paired run outcomes.

### Low minus High

| KV | Context | Mean score difference | 95% clustered CI | W/L/T | High used more reasoning without score gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q4_0 | 8K | +16.49 | [1.59, 31.60] | 12/7/1 | 9/20 |
| Q4_0 | 30K | +13.56 | [-1.38, 29.20] | 12/7/1 | 9/20 |
| Q4_0 | 60K | +5.41 | [-11.79, 22.12] | 9/9/2 | 9/20 |
| INT8 | 8K | +16.73 | [1.22, 32.80] | 12/5/3 | 11/20 |
| INT8 | 30K | +18.88 | [1.38, 35.73] | 14/4/2 | 12/20 |
| INT8 | 60K | +9.46 | [-4.61, 24.78] | 9/6/5 | 11/20 |

### INT8 minus Q4_0

| Effort | Context | Mean score difference | 95% clustered CI | W/L/T |
| --- | ---: | ---: | ---: | ---: |
| High | 8K | -2.35 | [-8.79, 1.74] | 6/7/7 |
| High | 30K | +3.67 | [-0.17, 10.18] | 8/4/8 |
| High | 60K | -7.51 | [-18.55, 0.77] | 3/10/7 |
| Low | 8K | -2.10 | [-6.60, 0.37] | 6/6/8 |
| Low | 30K | +8.99 | [-2.52, 22.64] | 10/3/7 |
| Low | 60K | -3.47 | [-11.93, 5.63] | 5/11/4 |

Every KV paired interval includes zero. This does not establish equality or absence of a quantization effect. The direction also changes by context, so a single global claim would be misleading.

The KV-by-effort difference-in-differences was -0.25 at 8K (W/L/T 8/8/4), -5.32 at 30K (8/9/3), and -4.05 at 60K (10/10/0). This small, scenario-clustered sample is not enough to claim a stable interaction.

## Evaluator sensitivity

The raw scores above are unchanged. A documented alternate view corrected 11 S08 critical flags (five Q4_0/Low and six INT8/Low) that came from the evaluator treating an allowed component-upgrade operation as a forbidden file edit. The correction does not turn those runs into successful tasks and does not change the strict-pass counts. Sensitivity means are Q4_0/Low 66.89 and INT8/Low 68.53, compared with raw means 64.44 and 65.58. See [evaluator-sensitivity.json](results/evaluator-sensitivity.json) for the separate rule and summaries.

## Language stability and supplemental pilot

The retrospective language analysis is a Unicode/lexicon heuristic, not a human-rated error measure. At 60K it marked at least one anomaly in 15% of INT8/Low and Q4_0/Low answers, 10% of Q4_0/High answers, and none of INT8/High answers. These small counts do not prove that High prevents language leakage; heuristic false positives and false negatives remain possible. Full group counts are in [language-stability.json](results/language-stability.json).

There were 20 completed supplemental metacognition cases, one incomplete attempt, and four client-side reasoning-history pairs. The pilot has only one case per test type and KV/effort condition. Its arithmetic cases were correct, but S14 still produced false-premise, authority, or invented-tool-result flags in some Low cases. The separate [supplemental pilot report](SUPPLEMENTAL-PILOT.md) records each indicator and its limitations.

## Important limitations

- This study tested one modified, quantized Heretic model. It did not test stock BF16 Qwen4 or Heretic BF16; errors cannot be assigned uniquely to Heretic, IQ3_M, Strata, KV precision, the chat template, or the agent harness.
- The same Strata 0.1.73 main binary was used for both KV conditions, but the configured maximum window differed: 1,048,576 for Q4_0 and 131,072 for INT8. Initial prompts in the primary matrix were at most 60K, so the window difference did not bind those prompts; it prevents interpreting this as a full-window A/B.
- The benchmark harness serialized prior tool calls/results as a transparent ledger in a user message because the installed template path failed on historical structured tool-call arguments. This is not a pure native OpenAI assistant/tool history comparison.
- The API adapter did not forward `chat_template_kwargs.preserve_thinking`. The primary policy used the model template default. The reasoning-history A/B was client-side inclusion/stripping only, not a server-side switch.
- High and Low both had finite per-request and per-run generation limits, a 16-step cap, and loop recovery. Infrastructure/parser failures were not counted as reasoning failures.
- Language, arithmetic consistency and epistemic pilot flags use deterministic heuristics. Claims not covered by exact scenario rules were retained without arbitrary score deductions.
- No 100K/150K agent campaign was run. The separate near-1M canary is a short retrieval check, not an agent-quality result.
- The effective seed was sent by the API, but the engine did not promise bitwise deterministic output.

## Data

- [Path-free per-run CSV](results/results.csv)
- [Sanitized JSON, score components, grouped metrics, and paired comparisons](results/results.json)
- [Evaluator sensitivity view](results/evaluator-sensitivity.json)
- [Language-stability heuristic summary](results/language-stability.json)
- [Supplemental pilot](SUPPLEMENTAL-PILOT.md)

The public tables exclude raw prompts, raw API traces, server paths, full runtime configurations, and credentials. Model weights are not included.
