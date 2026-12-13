# Reproduction guide

## Rebuild aggregate tables and dashboard

The published sanitized data is the reproducible artifact. Serve this directory over HTTP (the dashboard uses a same-origin `fetch`) or open the linked result JSON/CSV directly. The static dashboard has no framework or external script dependencies.

`build_public_tables.py` produces the public schema from a private-style aggregate input, evaluator-sensitivity input, per-run CSV, and optional language-retrospective summary. It uses Python's standard library. The committed outputs in `results/` contain only allowlisted fields and are not rewritten when this guide is followed.

## Run the virtual agent benchmark again

See [benchmark/README.md](../../benchmark/README.md) for the path-configurable runner, required API and tokenizer environment, runtime identity arguments, offline safety checks, resume behavior, and output privacy rules. It uses the real Qwen tokenizer and an already-running Strata API. It does not start or switch an inference runtime.

The original expanded fixtures, prompts, raw traces, and server logs are intentionally not distributed. The deterministic scenario source and fixture builder are included; local fixture generation depends on the selected tokenizer/chat-template revision. A rerun therefore measures the same task rules but will not be bit-for-bit identical to the preserved raw campaign unless the original tokenizer assets and generation environment are used.

## Recorded identities

The model, engine, runtime hashes, matrix, sampling limits, and separate performance candidate identities are in [manifest.json](manifest.json). Model weights and MTP sidecars are not included. Verify model and engine hashes locally before starting any new inference run.
