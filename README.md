# MemoryByTime

**Switch AI assistants, models, or computers. Your knowledge, experience, and memories are always yours.**

You shouldn't have to explain your project from scratch every time you switch assistants. MemoryByTime keeps your notes and decisions in plain text on your computer. You can read them, back them up, take them with you, and choose what to share with each assistant.

[简体中文](README.zh-CN.md) · [Architecture](docs/architecture.md) · [Field guide](docs/guide.md) · [Templates](templates/workflow.md) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

![Tests](https://github.com/matt-xb/MemoryByTime/actions/workflows/test.yml/badge.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-216a57) ![MIT](https://img.shields.io/badge/license-MIT-216a57)

## Give this to your AI

```text
Install https://github.com/matt-xb/MemoryByTime v1.0.0-rc.1 on my computer.
Review the code, follow SETUP.md and verify a separate private workspace.
Leave existing data untouched. Ask once about history, local embeddings,
MCP, sync, backups, personalization and schedules. Verify each enabled feature.
```

Use a local agent with terminal access and Python 3.11+. A chat-only assistant cannot install on your computer. Open the private workspace and say **“Remember: starting today the demo project reviews on Thursdays. Source: my confirmation here.”** Then ask **“When are demo reviews and since when?”**

Prefer a terminal? Run `python -X utf8 start.py init` from the checkout, then `python -X utf8 start.py doctor` inside the returned workspace. [Setup and removal](SETUP.md) · [Agent rules](AGENTS.md). Personalization and recurring tasks require host support and consent. No automatic chat collection.

## One core, private data

[From one laptop to a private Git hub](docs/operations.md): import selected exports, browse project and device histories, retrieve notes across languages and rehearse recovery before switching machines.

“We tried matte paper” is a work note. “Use matte paper starting Monday” is a decision. Store the first in a dated Markdown journal and the second on the decision timeline. Import reviewed summaries with a dry run, then look them up with `find`. Already have a Markdown archive? Check date coverage without importing or reading note contents. [Workflow and private profiles](docs/journal.md).

## Why two dates?

What was in effect then? What did we know at the time?

![A change to the review day, shown by decision, effective and recording dates](docs/timeline.svg)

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

| Included in v1.0.0-rc.1 | Not bundled |
|---|---|
| Incremental export inbox, dated Markdown, dossiers, maintenance commands | Scraping running chat clients |
| Date replay, BM25 + character similarity, optional local E5 and read-only MCP | Hosted inference or public API |
| Data hub, private Git sync, verified snapshots, Dockerfile | Hosting, automatic credentials or a preconfigured scheduler |

[Connect an assistant and practice recovery](docs/connect.md). Only MCP and local neural retrieval need extra Python packages.

Use the CLI when you know the topic. It does not discover topics from natural language. [Choose a topology](docs/guide.md) for a laptop, NAS or VPS without confusing a private data store with this public project.

**Privacy:** Local recall runs offline. Model download, remote Git and external clients are optional. Files are plaintext. Review and redact input first. Never contribute real notes, logs or credentials. See [security](SECURITY.md).

## Help shape the next version

Run `python -m unittest -v`. A particularly useful contribution is a tiny fictional timeline that breaks an assumption, plus the answer you would expect. [Open an issue](https://github.com/matt-xb/MemoryByTime/issues/new) or read the [contribution guide](CONTRIBUTING.md).

[MIT](LICENSE) · [Changelog](CHANGELOG.md)
