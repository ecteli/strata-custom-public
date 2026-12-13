# External baselines and related work

Sources were reviewed on 2026-12-14. HF `main` revisions checked: GGUF card `92d5a6c6dd014ae2b13dfb5a29a1e192dcf483f5`, BF16 Heretic card `8eaf42bdb95da44be1b5bbb58d32ccb73fdd3385`, and official Qwen4 card `c93e56b88723044caa5fb44d752795e41f7a0cc8`. Values below are reproduced as reported by their authors; this project did not independently verify them. They use different hardware, weights, quantization recipes, runtimes, prompts, metrics, and test sets, so they are context rather than direct baselines for the 240-run agent study.

## Heretic author model-card results

The [Heretic GGUF model card](https://huggingface.co/synthetic0x/Qwen4-35B-A3B-Heretic-GGUF) reports separate experiments:

1. **Stock BF16 vs Heretic BF16 distribution drift:** on 2×A40 with `ggml-cuda`, 20×512 WikiText-2 tokens, it reports perplexity 7.3929 vs 7.3622, mean KL divergence 0.0408 ± 0.0015, and same-top-1 agreement 92.41%. This is a next-token distribution comparison, not agentic task performance.
2. **Heretic BF16 vs quantizations:** the card's Stage 2 quantization table uses `ggml-cpu` with AVX-512, WikiText-2 `20×512`, and an author-built importance matrix. It reports IQ3_M PPL 7.8056, mean KLD 0.1806 ± 0.0054, and same-top-1 83.00%; SMX3_XL V2 is reported at PPL 7.6669, KLD 0.1459 ± 0.0051, and top-1 85.33%. The card separately reports a 10,240-token mixed code/Russian technical Wikipedia/GSM8K corpus: IQ3_M cross-domain KLD 0.1349, top-1 91.45%, PPL 2.4992; SMX3_XL V2 0.0909, 92.84%, and 2.4085. These are author-reported token-distribution / perplexity measurements and do not establish agent reliability on our Strata setup.
3. **Stock BF16 vs Heretic BF16 downstream tasks:** the card reports HumanEval 92.07% vs 92.68%, LiveCodeBench v6 38.33% vs 36.67%, GPQA-Diamond 59.00% vs 50.00% on a 100-question subset, and MMLU-Pro 61.43% vs 62.86%. Its refusal checks use a separate JailbreakBench setup. Those outcomes use its own harness and task mix; they are not comparable to our virtual-tool agent scores.
4. **Heretic quantization and MTP:** the card also reports quant-specific capability, multilingual, and MTP measurements. These use other model artifacts and hardware, including an RTX 4070 Laptop with llama.cpp for its MTP table. We do not merge those figures with the CMP 50HX results.

The [BF16 Heretic model card](https://huggingface.co/synthetic0x/Qwen4-35B-A3B-Heretic) identifies the author checkpoint and its Apache-2.0 metadata. The [official Qwen4 model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) and [QwenLM/Qwen4 source repository](https://github.com/QwenLM/Qwen4) are the upstream model references; neither BF16 checkpoint was loaded on this benchmark system.

## Independent hardware reports

The Heretic GGUF card links a community `llama.cpp` comparison on an RTX 4060 Laptop / Ryzen 7 7840HS system at 16K context. It reports 29 tok/s for SMX3_XL vs 24 tok/s for a third-party IQ3_S build under the listed hybrid CPU/GPU setup. This is a specific speed comparison, not a same-quant quality result and not comparable to our all-resident-experts CMP 50HX runs.

Strata's own pull-request list includes independent Qwen4 quantization and GPU benchmark reports, including [PR #9243](https://github.com/Niko1221/Strata/pull/9243) (RTX 4080 SUPER 16 GB) and [PR #9236](https://github.com/Niko1221/Strata/pull/9236) (GTX 1070 / Pascal). Their different hardware, engine flags, and tasks are useful operational context, not direct quality baselines.

## Relevant upstream Strata work

The tested candidate was based on [Strata 0.2.30 / Engine 0.1.79](https://github.com/Niko1221/Strata/releases), with upstream base commit `68d642db54d4e41054f74ff09d9d173dbcaa446d`. At the review date, these relevant changes were still open:

- [#8095 — native temporal-pair video support for Qwen ViT](https://github.com/Niko1221/Strata/pull/8095). Our video measurements used a separate local candidate; they do not validate the PR branch.
- [#9282 — Turing Tensor Core GDN scan](https://github.com/Niko1221/Strata/pull/9282), [#9283 — W8 fused expert kernel](https://github.com/Niko1221/Strata/pull/9283), and [#9285 — fused Turing downs](https://github.com/Niko1221/Strata/pull/9285). Our opt-in SM75 parity and screening observations are posted in those discussions, but are not independent review of their current PR heads.
- [#8506 — lower CPU ISA floor](https://github.com/Niko1221/Strata/pull/8506). This overlaps the AVX1/no-AVX2 concern; no duplicate PR is proposed.
- [#8211 consolidated Qwen4 CUDA stack](https://github.com/Niko1221/Strata/pull/8211) is closed without merge. We reviewed it alongside the 0.1.79 source and did not treat its unmerged branch as part of the baseline; changes already present in the release were not reapplied.

SM75 parity and integration observations were posted in the existing discussions: [#9282](https://github.com/Niko1221/Strata/pull/9282#issuecomment-7680733035), [#9283](https://github.com/Niko1221/Strata/pull/9283#issuecomment-7680736247), [#9285](https://github.com/Niko1221/Strata/pull/9285#issuecomment-7680738971), [#8095](https://github.com/Niko1221/Strata/pull/8095#issuecomment-7680830215), and [#8506](https://github.com/Niko1221/Strata/pull/8506#issuecomment-7680832694). The only new code PR from this audit is [#9708](https://github.com/Niko1221/Strata/pull/9708), a Jinja 3.0 MCP media template-compatibility fix; it is ready for review, and its full `py-serve` run has six unrelated environment failures documented in the PR.

The public fork retains Strata's MIT source history and publishes only audited documentation and path-free aggregate data. The Heretic model files are not included.
