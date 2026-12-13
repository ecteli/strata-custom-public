# Research report index

## Main study

**When More Thinking Hurts: 240 Controlled Agentic Runs of Qwen4-35B-A3B Heretic IQ3_M on a 20GB Turing GPU**

The primary study compares Q4_0 and INT8 KV cache with Low and High request-level reasoning effort at 8K, 30K, and 60K initial context. The two central observations are that Low had the higher mean raw score and more successful completions in both KV conditions, while all KV paired confidence intervals include zero. Neither supports a universal claim about effort or a claim that the KV formats are equivalent. Absolute strict-pass rates were low in all four conditions.

- [Agent intelligence results](AGENT-INTELLIGENCE.md)
- [Hardware and performance record](SM75-QWEN4.md)
- [Methodology](METHODOLOGY.md)
- [Limitations](LIMITATIONS.md)
- [External baselines](EXTERNAL-BASELINES.md)
- [Supplemental pilot](SUPPLEMENTAL-PILOT.md)
- [Sanitized results and paired comparisons](results/)

## Candidate runtime checks

A separate Strata 0.1.79 candidate on the same host passed text generation, Low effort, JSON Schema, sequential tool calls, local/base64/direct-HTTPS video input, and expert residency recovery checks. A standalone OCR card had one character wrong (`QWEN4.4 VIDEO TEST`); mixed image/video identified the exact card when given a larger output budget. These checks are independent of the 240-run score matrix and do not validate the current open upstream video PR branch.

One 998,997-token API prompt recovered three synthetic retrieval values. It was a short, capped canary, not an agent-quality evaluation at one million tokens.

## Provenance

The source history is an MIT-licensed Strata fork. The tested Heretic GGUF was identified by SHA-256 `69c6e67170a5638a01ffb84a4e69c68c02db1015bddc50cc72ef5ed30e3c3768`; the GGUF itself is not included. Candidate and study build identities are listed in [manifest.json](manifest.json). This document is a research note, not an official Strata release statement.
