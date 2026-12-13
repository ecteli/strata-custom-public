# Reproduction runner

This is the public, path-configurable source for the deterministic virtual-tool agent loop. It does not start, stop, or reconfigure Strata. The Python process sends requests to an already-running OpenAI-compatible API; every model tool call is executed by `virtual_tools.py` against an in-memory fictional environment. The model cannot access a host shell, filesystem, network, Docker, SSH, sudo, or a database through these tools.

## Requirements

- Python 3.10 or later.
- PyYAML for YAML scenario validation.
- The Strata terminal Python package and its `strata_tokenizer` module from a compatible source/build.
- The tokenizer files for the exact Qwen4 model revision being evaluated.
- An already-running Strata API endpoint. This runner does not switch profiles or launch another inference engine.

Set these variables in the process environment. Do not place API keys in the repository or command history:

```bash
export STRATA_API_BASE_URL=http://127.0.0.1:8081
export STRATA_API_KEY='provided-by-your-local-secret-store'
export STRATA_MODEL_ID=qwen4
export STRATA_TERMINAL_DIR=/path/to/Strata/terminal
export QWEN_TOKENIZER_DIR=/path/to/model/tokenizer
```

First verify the active runtime outside this script and record its model, engine, KV mode, context limit, and effective configuration hash. Then run offline checks and generate the 30 deterministic 8K/30K/60K fixtures:

```bash
python benchmark/offline_checks.py
python benchmark/fixture_builder.py
```

Run one KV profile at a time. The runner requires explicit runtime hashes so a resumed result set cannot silently mix model or configuration identities:

```bash
python benchmark/run.py \
  --kv q4_0 \
  --max-context 1048576 \
  --model-sha256 MODEL_SHA256 \
  --engine-sha256 ENGINE_SHA256 \
  --runtime-config-sha256 RUNTIME_CONFIG_SHA256
```

Use the corresponding verified values for INT8. Optional `--limit`, `--context-targets`, `--seeds`, and `--efforts` support bounded pilots. `--max-context` must leave room beyond each initial prompt. The API model identifier and authentication are controlled by the environment variables above.

## Local results and privacy

`.local-results/` stores raw prompts, reasoning, tool arguments, and API responses for resume. It is git-ignored; do not publish it. Generated fixtures and their manifest are also ignored because they contain the expanded input contexts. The public repository contains the scenario source and aggregate tables, not raw request traces. The checked-in `docs/research/results/` are the path-free results from the completed campaign.

The runner's profile arguments are an operator attestation, not an API-side proof of the engine configuration. Verify the serving process and its effective arguments before launch. The runner uses a local file lock to prevent overlapping copies that share the same output directory.
