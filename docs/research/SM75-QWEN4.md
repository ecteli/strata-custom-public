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

These results show no consistent end-to-end advantage for GDN TC or W8 at these lengths. The selected profile keeps both off. Focused SM75 parity tests passed for the opt-in kernels; the GDN microbenchmark regressed at 2K and improved at 8K/32K, while W8 had a 2.9% median improvement on one synthetic kernel case. Details and caveats are in the linked upstream PR discussions.

DFlash2 was not benchmarked: no compatible DFlash2 drafter artifact/runtime was available locally, and no new weights were downloaded.

## How to reproduce the reported measurements

The published agent data has 240 run rows in `results/results.csv`, grouped by KV, effort, context, seed, and scenario. The long-context prompt itself and raw API traces are intentionally not included. To reproduce a campaign, provide the same synthetic fixtures and Qwen tokenizer to a compatible Strata 0.1.79 setup, run the 10 scenarios at 8K/30K/60K with seeds 42/123, and hold sampling, model, engine, cache, and tool harness fixed. The test matrix and per-run aggregate output are available in [AGENT-INTELLIGENCE.md](AGENT-INTELLIGENCE.md).

For the Turing speed sweep, use the same cold prompts, seed 42, temperature 0, Low, 512-token cap, Q4_0, e45 MTP spec 3, and one serving slot at 8K/16K/64K/128K. Record engine timings from the API, not client-side estimates. The near-1M canary was run once only; it is not part of the 240-run intelligence matrix.

## Provenance and license

Strata source and this fork retain the upstream MIT license and history. The model card identifies the GGUF model as Apache-2.0. Only code and small path-free aggregate results are published; model weights, complete server configurations, raw traces, API credentials, and private research notes are not included. This report does not imply that the stock Qwen4 checkpoint or the Heretic transform was independently compared against a BF16 baseline.
