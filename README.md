![MemoryByTime: one decision, three dates and a day to replay](docs/timeline.svg)

# MemoryByTime

**What was true then? What did we know then?** A local-first decision log for people and AI assistants.

[简体中文](README.zh-CN.md) · [Architecture](docs/architecture.md) · [Field guide](docs/guide.md) · [Templates](templates/workflow.md) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

![Tests](https://github.com/matt-xb/MemoryByTime/actions/workflows/test.yml/badge.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-216a57) ![MIT](https://img.shields.io/badge/license-MIT-216a57)

Your team moves its design review from Tuesday to Thursday, effective March 1. The minutes arrive on March 8. An assistant looking back at March 5 should be able to give **two different answers**, each with a source.

| Replay March 5 using… | Answer | Evidence |
|---|---|---|
| Notes available on March 5 | Tuesday | Original handbook |
| Notes available on March 8 | Thursday | Late meeting minutes |

This is the first building block of a portable personal knowledge base. Store decisions once, replay them by date, and let different assistants consult the same record. No API key, database server, model download or third-party Python package required.

## Try it in one minute

Use Python 3.11 or newer. From a terminal:

```sh
git clone https://github.com/matt-xb/MemoryByTime.git
cd MemoryByTime
python -X utf8 memory.py examples/story.toml studio.review --at 2025-03-05 --known 2025-03-05
python -X utf8 memory.py examples/story.toml studio.review --at 2025-03-05 --known 2025-03-08
```

Look at `events[0].value`, `source` and `active_ids`. The file stays untouched. Now spot problems before they cost you time:

```sh
python -X utf8 memory.py examples/story.toml --review --at 2025-03-05 --known 2025-03-05
```

The projector loan expires March 10. Two sources disagree on the meeting room. The tool flags both instead of silently picking the latest note. Use `--days 14` for a longer review horizon.

## Start with one real decision

1. Create a **private file outside this checkout**. Copy one `[[event]]` from [the fictional example](examples/story.toml) and replace its values. Use one stable topic per question, such as `team.review_day`.
2. When a decision changes, append an event with `replaces = ['previous-id']`. Retain the source. Do not rewrite history just to fix today's answer.
3. Point the CLI at that file. Add `--history` to inspect the chain. `--at` and `--known` each default to the local date; set both for reproducible results.
4. Give your assistant only the relevant, reviewed result. [Copy-ready prompts](templates/workflow.md) cover daily capture, weekly review and questions about past decisions.

## What ships today

| Included in v0.1 | Design notes only |
|---|---|
| Read-only TOML timeline, JSON output, source references | Automatic extraction from chat histories |
| Date replay, explicit replacement, conflict and expiry checks | Semantic search, MCP, scheduled notifications |
| Local examples, human review workflow, tests | Hosted service, NAS images, multi-device sync |

Use the CLI when you know the topic. It does not discover topics from natural language. [Choose a topology](docs/guide.md) for a laptop, NAS or VPS without confusing a private data store with this public project.

**Privacy:** The CLI makes no network calls. It does not redact input or encrypt files. Topics, values, sources and terminal output can contain sensitive data. Never contribute real notes, logs or credentials. See [security](SECURITY.md).

## Help shape the next version

Run `python -m unittest -v`. A particularly useful contribution is a tiny fictional timeline that breaks an assumption, plus the answer you would expect. [Open an issue](https://github.com/matt-xb/MemoryByTime/issues/new) or read the [contribution guide](CONTRIBUTING.md).

[MIT](LICENSE) · [Changelog](CHANGELOG.md)
