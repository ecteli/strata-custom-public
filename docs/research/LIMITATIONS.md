# Limitations

- Only one modified, quantized Heretic IQ3_M checkpoint was tested. Stock Qwen4 BF16 and Heretic BF16 were not run on this agent harness. Observed errors cannot be assigned uniquely to model editing, weight quantization, Strata, KV precision, template serialization, or the harness.
- The matrix contains 20 observations per KV/effort/context cell, drawn from 10 scenarios and two seeds. Scenario clustering is accounted for in the paired bootstrap, but the set remains narrow and confidence intervals are wide.
- Seed was sent through the API, but the engine does not guarantee bitwise deterministic sampling.
- Q4_0 and INT8 profiles had different maximum context windows (1,048,576 vs 131,072). Primary initial contexts were at most 60K; this avoids a binding window limit but does not make the runtime profiles identical.
- The agent runner used a text ledger for prior tool-call history because the installed template path failed to serialize a mapping-valued `arguments` field on Jinja 3.0. The primary matrix is not a clean comparison of native assistant/tool message replay.
- `chat_template_kwargs.preserve_thinking` was not forwarded by the installed API adapter. The primary campaign used the template default. The separate reasoning-history pilot changed the client-side replay policy and does not establish a server-side `preserve_thinking` effect.
- Scoring was primarily programmatic, but critical-violation and hallucination indicators include evaluator rules and heuristics. The original score file is preserved; the S08 evaluator correction appears only in a sensitivity view.
- The supplemental pilot is small and not powered for reliable condition-level inference. Language anomaly detection is heuristic and may produce false positives and false negatives.
- Context results are not monotonic, and no 100K/150K agent suite was run. The single 998,997-token API prompt is a short retrieval canary that hit its output cap, not evidence of million-token agent reliability.
- Performance runs use a short synthetic prompt and capped output. The old/new comparison changes both engine and MTP; no single-factor causal speed claim is justified.
- The public release omits raw prompts, raw traces, local runtime configuration, and server logs. This protects operational data but limits exact end-to-end reruns from the repository alone.
- No direct stock-vs-Heretic, IQ3_M-vs-BF16, or INT8-vs-Q4_0 equality claim is supported. A confidence interval that includes zero is not proof of no effect.
