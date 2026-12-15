# Qwen4-35B-A3B Heretic IQ3_M on NVIDIA CMP 50HX

This is an independent hardware report from a custom Strata candidate. It is not a benchmark of Strata upstream `main`, and it is not a recommendation to replace a working production profile.

## Hardware and software

| Component | Tested system |
| --- | --- |
| GPU | NVIDIA CMP 50HX, 20 GiB, Turing SM75 / TU102 |
| CPU | AMD FX-6300, AVX1/F16C/FMA, no AVX2 or BMI2 |
| Host memory | 32 GiB DDR3 |
| OS | Ubuntu 22.04.5 |
| CUDA Toolkit | 13.0.88 |
| Upstream base | Strata 0.2.30 / Engine 0.1.79, `68d642db54d4e41054f74ff09d9d173dbcaa446d` |
| Tested main engine build | Strata 0.1.79, binary SHA-256 `a3ad0053756cf4742ee258c1222dd14de3362d91c030632e6d9e0967fef0bea8` |
| Model | `Qwen4-35B-A3B-Heretic-IQ3_M.gguf`, SHA-256 `69c6e67170a5638a01ffb84a4e69c68c02db1015bddc50cc72ef5ed30e3c3768` |
| Model card | [synthetic0x/Qwen4-35B-A3B-Heretic-GGUF](https://huggingface.co/synthetic0x/Qwen4-35B-A3B-Heretic-GGUF), marked Apache-2.0 |
| Strata license | MIT; this repository contains no model weights |

The engine was built Release with CUDA SM75 and an AVX-only CPU floor (`GGML_AVX=ON`, `GGML_AVX2=OFF`). The Qwen4 experimental profile used native 1,048,576 positions, Q4_0 KV with 4,096 resident cells, 4,096-token prefill, a single serving slot, and a 8 GiB conversation cache with four slots. The selected candidate used the official Qwen4 MTP revision `e45bb9529f2e6c3f4c2c91984926a3e1619f296d`, converted to Strata runtime format, at speculation depth 3. No weights are included or redistributed here.

## Verified candidate behavior

- Text generation, request-level Low effort, JSON Schema output, single and sequential OpenAI tool calls, and replay of tool-call IDs and results passed the live API checks.
- The GPU Vision reader uses BF16 vision weights with a 1,024-token visual budget. Image-only SVE attachment and mixed image/video input were exercised. One standalone OCR fixture returned `QWEN4.4 VIDEO TEST` instead of the exact `QWEN4 VIDEO TEST`; this is recorded as a miss, not a pass.
- Local MP4, base64 MP4, direct HTTPS video, and mixed image/video requests completed in the candidate. The mixed request identified the test card and the red first / blue last frame when allowed 512 completion tokens.
- Vision unloaded after its idle timeout and the engine restored all 10,240 expert slots without restarting the model.
- One synthetic near-1M retrieval canary used 998,997 API prompt tokens (998,975 tokens according to the local Qwen tokenizer), Q4_0, Low, and native e45 MTP spec 3. It recovered all three planted values. PP was 871.4 tok/s, TG 79.8 tok/s, TTFT 1,148 s, and end-to-end time 1,151 s. The response reached its 256-token limit. This confirms a long-context retrieval canary, not agent intelligence at one million tokens.

### Image-only SVE diagnostic

The local video API adapter had an image-only routing defect: SVE handoff was tied to the video-frame branch, so an image request with no video frames could reach GENI without its image embeddings. A local adapter correction made the image handoff independent of video frames. In a cold direct-GENI comparison with the same 1,024×2,048 SVE payload, MTP disabled (`draft_n=0`), and the same forced continuation, Strata 0.1.73 and 0.1.79 produced matching hidden states and logits and the same 133-token OCR answer. This isolates the API payload/handoff issue from the engine's visual computation for that fixture.

The separate live API acceptance check on the combined candidate returned `QWEN4.4 VIDEO TEST` for the expected `QWEN4 VIDEO TEST`; that one-character miss remains a miss. The local adapter change is not included in this public fork because upstream main lacks the video route and the open [#8095](https://github.com/Niko1221/Strata/pull/8095) media-plan path appears to attach image records independently. We reported the boundary case and direct-GENI evidence in that PR rather than submit a duplicate video implementation.

Native Qwen4 video support is still represented by an open upstream change, [Strata PR #8095](https://github.com/Niko1221/Strata/pull/8095); the result above is from a separate local candidate, not that PR branch. A Jinja 3.0 MCP media compatibility fix is proposed separately in [PR #9708](https://github.com/Niko1221/Strata/pull/9708). The public upstream Turing kernel work is tracked in [#9282](https://github.com/Niko1221/Strata/pull/9282), [#9283](https://github.com/Niko1221/Strata/pull/9283), and [#9285](https://github.com/Niko1221/Strata/pull/9285). Their statuses can change after this report.

## Short performance comparison

Cold prompts, seed 42, temperature 0, Low, and a 512-token completion cap. Candidate: Strata 0.1.79, e45 spec 3, Q4_0, fused downs enabled, GDN Tensor Core and W8 disabled. Baseline: the previously measured Strata 0.1.73 production champion with its earlier MTP. Values are prefill/decode tokens per second.

| Initial context | Previous champion PP/TG | 0.1.79 candidate PP/TG | Candidate change | Draft tokens accepted |
| ---: | ---: | ---: | ---: | ---: |
| 8K | 1048.5 / 106.1 | 1218.7 / 120.0 | +16.2% / +13.1% | 321 / 380 (84.5%) |
| 16K | 1220.2 / 100.2 | 1350.1 / 113.2 | +10.6% / +13.0% | 320 / 382 (83.8%) |
| 64K | 1245.0 / 93.0 | 1378.9 / 104.8 | +10.8% / +12.7% | 318 / 386 (82.4%) |
| 128K | 1186.5 / 89.4 | 1315.6 / 96.2 | +10.9% / +7.6% | 306 / 410 (74.6%) |

Each candidate output hit the 512-token cap and retrieved all three synthetic needles. These are single cold observations. Both the engine and MTP changed from the older baseline, so the differences cannot be attributed to fused downs or any one code change.

### Turing kernel toggles

One observation per cell on the same candidate binary and prompts, with fused downs enabled. Values are PP/TG tok/s; this is a screening experiment, not a stable ranking.

| GDN TC | W8 | 8K PP/TG | 64K PP/TG |
| --- | --- | ---: | ---: |
| Off | Off | 1218.7 / 120.0 | 1378.9 / 104.8 |
| On | Off | 1262.1 / 116.1 | 1411.2 / 101.0 |
| Off | On | 1191.3 / 118.1 | 1379.8 / 100.6 |
| On | On | 1235.9 / 122.0 | 1406.3 / 104.0 |

These results show no consistent end-to-end advantage for GDN TC or W8 at these lengths. The selected profile keeps both off. Focused SM75 parity tests passed for the opt-in kernels; the original standalone GDN microbenchmark used Flash-Next geometry and a different comparator, so its 2K result is not evidence for a Qwen4 dispatch cutoff (see the corrected follow-up below), while W8 had a 2.9% median improvement on one synthetic kernel case. Details and caveats are in the linked upstream PR discussions.

At the time of this earlier MTP screening, DFlash2 had not been benchmarked. Subsequent results are documented below.

## Follow-up: bounded DFlash2 optimization and production adoption (2026-12-14)

The earlier MTP results above are historical. The same immutable 0.1.79 engine (SHA-256 `a3ad0053756cf4742ee258c1222dd14de3362d91c030632e6d9e0967fef0bea8`, source `0e3474de310234985d11f25209c6c6c9098f11b5`) was subsequently tested with DFlash2 and adopted by the operator after the bounded campaign. This is a local whole-stack result, not a claim about upstream defaults.

**Selected profile:** native context 1,048,576, Q4_0 KV, 32,768 resident cells per QSA layer, prefill 8,192, Low reasoning, single serving slot, 8 GiB conversation cache / four slots. DFlash2 Q4_0 selector (SHA-256 `5998c27230a728413d0011a3f9522ea9f856b1ccd8d7f078c4a3335b62ff008b`), spec/cap 6, confidence .35, block-input tap, fallback none. Native MTP not loaded. SM75 fused downs and DN enabled, GDN Tensor Core and W8 disabled, suffix/prompt lookup disabled. BF16 Vision, 1024 visual tokens, elastic unload and video retained.

### Cold speed and latency

Same synthetic prompts, seed 42, temperature 0, Low, 512-token generation cap (answers reached cap). Baseline is a saved 0.1.73 observation. New 64K numbers are three-run means. The stack changes more than the drafter.

| Input | Previous 0.1.73 PP/TG | DFlash2 0.1.79 PP/TG | Notes |
| --- | ---: | ---: | --- |
| 8K | 1048.5 / 106.1 | 1231.8 / 122.3 | Three repeats; initial 4K resident / 4K prefill, not final tuned profile |
| 64K | 1245.0 / 93.0 | 1420.8 / 117.0 | Final 32K resident / 8192 prefill, three repeats |
| 128K | 1186.5 / 89.4 | 1324.2 / 112.2 | Single run at 128K residency, not final tuned profile |

At 64K E2E fell from 57.007 to 49.526 seconds (13.1% lower); PP increased 14.1%, TG 25.8%. No final tuned measurements at 8K/16K/128K are claimed.

### Tuning observations

- Spec 6 versus 8 at 4K residency/prefill, three cold repeats each: 8K TG 122.3 vs 123.8, E2E 10.717 vs 11.286 s; 64K TG 108.5 vs 108.6, E2E 51.102 vs 51.119 s. No convincing spec8 benefit. Spec4/5 and confidence .20/.50 were single-run screens; .35 and spec6 are the selected settings, not proven global optima. BF16 selector was not available locally.
- KV resident means cells per QSA layer; 4096 is supported in this tested CUDA path despite the 20480 minimum in the old CLI help. At 64K input, observed host KV reads decreased from 574.1 MiB at 16K resident to 354.4 MiB at 32K and 338.4 MiB at 64K. 32K is a practical memory tradeoff. 128K residency at 128K input retained all experts with about 1.16 GiB free VRAM and still read 502.2 MiB from host.
- With 32K resident, 4096 vs 8192 prefill (three repeats): PP 1363.3 vs 1420.8; TG 119.3 vs 117.0; E2E 51.337 vs 49.526 s. Auto selected 8192 once (49.535 s). The fixed 8192 setting saves about 3.5% E2E despite slightly lower decode.
- An identical 64K warm request reused 63,991/63,995 prompt tokens; TTFT 44.47 → 0.11 s. A separate earlier-profile two-conversation restore recovered both independent markers and approximately 12.1K cached tokens each. SSD spill was not enabled.

### Near-million-token canary

One cold DFlash2 run processed 998,997 API prompt tokens with all 10,240 experts resident, 256 output-token cap, all three planted retrieval values found. PP 988.1 tok/s, TG 91.1 tok/s, TTFT 1012.6 s, E2E 1015.4 s, accepted/proposed 167/224, host KV reads 1056.6 MiB, KV block hits 83.84%, approximately 1.6 GiB free VRAM. The earlier MTP canary on the same input reported 871.4 PP / 79.8 TG. These are whole-profile canaries, not repeated long-context agent benchmarks.

### Functionality and limitations

Nine final-profile image/video cases passed, including distinct red/blue image identity, repeated video, both temporal frame orders, mixed OCR/video and text after Vision. Idle unload restored all 10,240 experts. Production smoke subsequently passed text, exact synthetic OCR and public HTTPS video. Local video input was also tested in an explicitly trusted configuration; local/private media access should remain disabled for untrusted clients.

S01 coding/editing failed to achieve tool-confirmed validation with DFlash2, no draft and suffix/lookup. The harness uses a textual tool ledger; standalone native tool-history API checks passed separately. The limited retrieval and verifier probes cannot establish preservation of general agent quality. The operator adopted the speed champion with this limitation recorded. The 240-run intelligence matrix above is unchanged; this follow-up is separate. No weights, raw prompts, credentials, private configuration or server paths are published.

## Follow-up: corrected GDN harness comparison (2026-12-15)

Following Matt Trent's [request in #9282](https://github.com/Niko1221/Strata/pull/9282#issuecomment-7713736267), we reran the production-linked harness on CMP 50HX SM75 (56 SMs), CUDA 13.0.88, driver 610.43.03, Release, q4_lite / AVX floor. PR #9282 head `b6597874c` plus #9294 head `89613f841`; S=128, HK=16, HV=32, C=8192. No inference was running. The test-only reporting change outputs the recurrence median in addition to the upstream stage means. Two warm-ups, nine timed repetitions per path.

```bash
for T in 512 1024 2048 4096 8192 32768; do
  gdn_harness --T "$T" --chunk 32768 --paths tc,pipe --bench --no-ref --warmup 2 --reps 9
done
```

| T | TC median ms | Pipe median ms | TC mean ms | Pipe mean ms |
| ---: | ---: | ---: | ---: | ---: |
| 512 | 4.356 | 3.549 | 4.357 | 3.551 |
| 1024 | 0.674 | 1.352 | 1.430 | 1.362 |
| 2048 | 17.369 | 13.372 | 17.365 | 12.557 |
| 4096 | 2.676 | 5.311 | 2.521 | 4.836 |
| 8192 | 5.348 | 10.616 | 5.371 | 10.757 |
| 32768 | 17.663 | 32.475 | 17.704 | 32.483 |

The earlier 48-head standalone test is withdrawn as evidence for q4_lite dispatch. Both paths and their shared convolution stage show anomalous timings at 2K; CPU pinning did not resolve this. The pinned TC total median/min was 29.574/1.597 ms. One-Hz telemetry cannot resolve the cause. Treat 512/2K as unresolved timing outliers, not a basis for a dispatch cutoff. At 4K–32K the measured recurrence speedup is 1.84–1.98x; this is one synthetic layer and not a model throughput claim. The requested no-ref run did not check an FP64 oracle. The production profile still disables GDN TC and W8.

Full reproduction details, corrected conclusion and the discussion: [our published response to Matt Trent](https://github.com/Niko1221/Strata/pull/9282#issuecomment-7739721264).

## How to reproduce the reported measurements

The published agent data has 240 run rows in `results/results.csv`, grouped by KV, effort, context, seed, and scenario. The long-context prompt itself and raw API traces are intentionally not included. To reproduce a campaign, provide the same synthetic fixtures and Qwen tokenizer to a compatible Strata 0.1.79 setup, run the 10 scenarios at 8K/30K/60K with seeds 42/123, and hold sampling, model, engine, cache, and tool harness fixed. The test matrix and per-run aggregate output are available in [AGENT-INTELLIGENCE.md](AGENT-INTELLIGENCE.md).

For the Turing speed sweep, use the same cold prompts, seed 42, temperature 0, Low, 512-token cap, Q4_0, e45 MTP spec 3, and one serving slot at 8K/16K/64K/128K. Record engine timings from the API, not client-side estimates. The near-1M canary was run once only; it is not part of the 240-run intelligence matrix.

## Provenance and license

Strata source and this fork retain the upstream MIT license and history. The model card identifies the GGUF model as Apache-2.0. Only code and small path-free aggregate results are published; model weights, complete server configurations, raw traces, API credentials, and private research notes are not included. This report does not imply that the stock Qwen4 checkpoint or the Heretic transform was independently compared against a BF16 baseline.
