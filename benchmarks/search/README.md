# How much work does an agent need to find a reader rule?

**Start with the question.** On this fixture, searching for `fn visible_posts(` instead of every mention of `visible_posts` returned the desired definition in one line. That reduced output by 94% with either search tool. Use `blood show journal.visible_posts --callers` when you want the functions that use it. Output bytes measure text volume. Actual model token counts require usage records.

## First local run

The immutable corpus is the `framework/` directory from [e6a569a](https://github.com/maplepreneur/vampiric-web/tree/e6a569a239db54937b9ba6fe8bd1c27826d18ab2/framework), with 60 Blood files. The commands ran against an exported copy on Linux x86-64, Ryzen AI 9 HX 370. Each timed sample includes starting the process and draining stdout. Six warmups and 40 measured runs per tool and query used balanced ordering. Exit codes and sorted output digests matched for every measured tool.

| Search | Output | GNU grep 3.12-modified | bgrep 0.1.9 | bgrep 0.1.9 with `-j1` | JetBrains |
| --- | --- | --- | --- | --- | --- |
| [All mentions](ref.json) | 22 lines, 2,292 B | 2.31 / 3.80 ms | 8.15 / 14.71 ms | 2.90 / 7.90 ms | Unmeasured |
| [Definition](def.json) | 1 line, 134 B | 2.01 / 2.73 ms | 5.30 / 10.89 ms | 2.45 / 5.34 ms | Unmeasured |

Numbers are median / p95. The [Blood benchmark runner](https://github.com/anomalyco/blood/tree/v0.0.24/apps/bbench) flagged high host load. Compilations were running and these tiny queries are sensitive to launch overhead. Treat this as an exploratory baseline. On this checkout a single search worker reduced bgrep latency. Repeat before generalizing to larger projects. The linked JSON retains individual samples and environment metadata with local executable paths removed.

**JetBrains remains unmeasured.** Project policy excludes RubyMine. No comparable historical trace was available. Keep its cells empty until a separately supplied trace covers the same revision, file filters, case sensitivity and literal query. Record index state, request-to-complete wall time, pagination, output bytes, errors and sorted matching locations. Mark truncated or mismatched responses ineligible. Keep IDE symbol queries separate from text search and compare them to Blood's semantic queries.

## Repeat the experiment

Use the pinned [Blood source apps](https://github.com/anomalyco/blood/tree/v0.0.24/apps) at tag `v0.0.24`. In that source checkout run `blood build bgrep.main -o PATH`, substituting your user bin directory and executable name for PATH. Repeat for `bfd`, `bbat`, `bjq`, `bdu`, `bawk2` and `bbench`. Keep the native names. No system commands need replacing.

Export the fixture into a new, empty temporary directory using `git archive e6a569a239db54937b9ba6fe8bd1c27826d18ab2 framework` and extract it there. Run from the parent of the exported framework. The command strings are parsed by bbench in direct execution mode. Keep globs inside those strings.

```sh
LC_ALL=C bbench --verify-sort --order balanced --runs 40 --warmup 6 --output pipe --json mentions.json \
  -n 'GNU grep' 'grep -rFnH --include=*.blood visible_posts framework' \
  -n bgrep 'bgrep --no-config --color never --no-heading -FnH -g *.blood visible_posts framework' \
  -n 'bgrep -j1' 'bgrep --no-config --color never --no-heading -j1 -FnH -g *.blood visible_posts framework'

LC_ALL=C bbench --verify-sort --order balanced --runs 40 --warmup 6 --output pipe --json definition.json \
  -n 'GNU grep' "grep -rFnH --include=*.blood 'fn visible_posts(' framework" \
  -n bgrep "bgrep --no-config --color never --no-heading -FnH -g *.blood 'fn visible_posts(' framework" \
  -n 'bgrep -j1' "bgrep --no-config --color never --no-heading -j1 -FnH -g *.blood 'fn visible_posts(' framework"
```

Keep observations under a fresh run name. Check `bjq '.parity_ok' mentions.json` and repeat for the definition. Remove local paths with `bjq -c 'del(.results[].binary.path)' mentions.json` before saving. Delete the disposable export after review. For end-to-end agent trials also track failed attempts, tool calls, model usage and passing tests as described in [the evaluation plan](../../BENCHMARKS.md).
