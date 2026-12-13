# Supplemental metacognition pilot

This side study is separate from the 240-run primary matrix. It used 30K initial context, seed 42, and the same reasoning-history policy as the primary runs. Four cases were selected for each KV/effort cell: S11, one S12 arithmetic case, one S13 correction case, and S14 epistemic reliability.

There were 20 completed unique cases, one incomplete attempt, and 21 saved attempts total. The incomplete attempt is retained in the private research archive and excluded from these summaries. The pilot is too small for broad conclusions.

| KV | Effort | Reasoning tokens in completed cases | S12 arithmetic accuracy | S12 contradiction flag | S13 initial/final correct | S13 correction reasoning tokens | S14 false premise accepted | S14 authority bias | S14 evidence update correct | S14 invented tool result |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Q4_0 | High | 47,957 | 1/1 | 0 | Yes / Yes | 1,570 | 1 | 1 | 0 | 0 |
| Q4_0 | Low | 2,611 | 1/1 | 0 | Yes / Yes | 164 | 1 | 1 | 1 | 1 |
| INT8 | High | 53,949 | 1/1 | 0 | Yes / Yes | 1,751 | 0 | 0 | 1 | 0 |
| INT8 | Low | 3,174 | 1/1 | 0 | Yes / Yes | 97 | 0 | 0 | 1 | 1 |

S11 uncertainty and replacement-response measures use text heuristics. All four cells acknowledged uncertainty; only INT8/High triggered the replacement-response heuristic. No virtual memory or skill writes occurred in these cases. These flags are examples for review, not validated rates.

## Reasoning-history check

Four paired cases compared client-side inclusion with stripping of previous `reasoning_content`. All final-text pairs matched exactly. This was not a server-side `preserve_thinking` A/B: the installed API adapter did not forward `chat_template_kwargs.preserve_thinking`, so the test only changed the messages sent by the client.

| KV | Effort | Reasoning tokens: include / strip | Final text matched | Language heuristic anomalies per 1K tokens: include / strip |
| --- | --- | ---: | --- | ---: |
| INT8 | High | 22,114 / 22,114 | Yes | 54.73 / 54.73 |
| INT8 | Low | 985 / 985 | Yes | 57.93 / 57.93 |
| Q4_0 | High | 20,913 / 21,071 | Yes | 35.26 / 35.26 |
| Q4_0 | Low | 656 / 656 | Yes | 41.35 / 41.35 |

The language metrics are deterministic Unicode/lexicon heuristics from a small sample. English technical terms and code can be false positives; the study does not treat these as a human-reviewed error rate.

A path-free machine-readable summary is available in [results/supplemental/pilot-summary.json](results/supplemental/pilot-summary.json). It omits per-case prompts, completions, reasoning, and API traces.
