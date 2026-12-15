# Follow-up to Strata #8073: guard recovery of tool calls in reasoning

This is the additional two-file guard from our local Qwen4 deployment, not a replacement for [upstream PR #8073](https://github.com/Niko1221/Strata/pull/8073) or a claim that every inline tool-call shape is solved. We appreciate the upstream work on #8057.

## Patch

[Download the unified diff](8073-guarded-tool-call-recovery.patch). Apply on top of #8073 head `83b3b2056372d88803beece122e9ee4075cd1b8d`, or adapt to a later revision. At publication, all five old-side hunk contexts were checked against that exact upstream head and each occurred once. This context check is not a new test execution on that upstream checkout. The source is our tested local guard commit `cfcbd6a55d97ee9fd664d4030540572915593734` (25 insertions, 30 deletions, two files), subsequently merged into our serving tree at `0945881a75fdf78fb3140c6a32d5aa3aad5ef5d4`. No engine changes.

```bash
git apply --check /path/to/8073-guarded-tool-call-recovery.patch
git apply /path/to/8073-guarded-tool-call-recovery.patch
cd terminal
python -m unittest serve.test_reasoning_rescue serve.test_parser_bare_reasoning_call serve.test_tool_opener_misspelt serve.test_parser_think_end_quotes
```

## Reproduction (parser only, no tools executed)

In our 0.1.79-based local backport of #8073, a quoted written end marker could authorize a subsequent example, including an example followed by explanatory prose. A global `saw_written_end` flag and eager release of a pending call at a wrapper closer were involved. The following uses existing inert upstream test fixtures:

```python
from serve.test_reasoning_rescue import CALL, SCHEMA, calls, OutputParser

def count(text, width, stream_tools):
    p = OutputParser(thinking=True, tools=SCHEMA,
                     stream_tools=stream_tools, recover=True)
    events = []
    for i in range(0, len(text), width):
        events.extend(p.feed(text[i:i + width]))
    events.extend(p.finish("stop"))
    return len(calls(events))

cases = [
    ("real single", "Done. </think>" + CALL),
    ("real pair", "Done. </think>" + CALL + CALL),
    ("ordinary mention", "Example. " + CALL),
    ("quoted marker", "Done. `</think>`" + CALL),
    ("quoted example", "Example: `</think>` " + CALL),
    ("trailing explanation", "Example: `</think>` " + CALL + " is illustrative."),
    ("inline code", "Example: `" + CALL + "`"),
]
for name, text in cases:
    print(name, [count(text, w, st)
                 for w in (1, 5, 10000) for st in (True, False)])
```

Observed results on our local backport and guarded version (same counts at all six chunking/streaming settings):

| Shape | Unguarded backport | Guarded |
| --- | ---: | ---: |
| Real single | 1 | 1 |
| Real pair | 2 | 2 |
| Ordinary mention | 0 | 0 |
| Quoted marker | 1 | 0 |
| Quoted example | 1 | 0 |
| Trailing explanation | 1 | 0 |
| Inline code | 0 | 0 |

## Scope of the change

- Remove turn-wide written-marker and eager after-closer state.
- Scope the special marker handling to the immediately preceding standalone written marker; restore reasoning tail alongside parser tracking state.
- Hold recovered chains pending normal boundary/stop/quotation checks rather than releasing at the first closing wrapper.
- Add negative controls for quoted examples, trailing prose, length/cancel/error and interrupted chains. We did not add a generic sentence-ending-punctuation opener.

## Validation and limitations

Local Python 3.10: 40 focused tests after the guard; 393 selected regression tests on the feature branch; 408 selected tests after merging, no failures/errors/skips in that final batch. Live smoke on CMP 50HX SM75 with Qwen4 Heretic IQ3_M, Strata engine 0.1.79, DFlash2 spec6, Low: one declared lookup call followed by its matching tool response and exact final code in both streaming and non-streaming OpenAI Chat Completions. Existing engine and inference profile unchanged.

These were local backport tests, not a fresh run of the entire upstream PR or a full long-session agent benchmark. In particular, ambiguous calls glued directly to ordinary prose without an end marker are deliberately left as text; this does not establish universal protection against false positives. Client permission checks remain required. We'd welcome review of whether this narrower guard and negative corpus cases fit #8073, and further replay of its captured positive specimens.

References: [#8057](https://github.com/Niko1221/Strata/issues/8057), [#8073](https://github.com/Niko1221/Strata/pull/8073), [discussion of punctuation false positives](https://github.com/Niko1221/Strata/pull/8073#issuecomment-7679131666).
