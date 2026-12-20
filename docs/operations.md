# From a laptop to a private hub · 从单机到私有中枢

Start with [agent setup](../SETUP.md). Commands below run in the installed private workspace. Replace example paths with approved locations. Use one writer, small files, and a trusted private directory. No default server, public port or background job.

先用虚构资料验收。只有你选中的功能才应启用。代码仓库、私有工作区、模型、备份和同步主库分开。不要把真实资料、密码库或整机聊天目录放进项目。

## 1. History and dossiers · 历史与档案

Place **only sanitized exports** in `inbox/`. No recursive scan. Input may be `*.jsonl` with one object per line, or `conversations.json` with a conversation array, `mapping` nodes and timestamped user text parts. Both formats use the local calendar day. JSONL examples:

```jsonl
{"date":"2025-02-01","role":"user","text":"Tested matte paper"}
{"timestamp":"2025-02-02T12:00:00Z","type":"event_msg","payload":{"type":"user_message","message":"Checked the proof"}}
```

```sh
python start.py history
python start.py history --apply
python start.py report --day 2025-02-01
python start.py dossier session
python start.py dossier device --topic printer
```

Preview shows counts, not content. Inspect the inputs yourself. Only user text is imported, **verbatim** with whitespace normalized. Limits: 64 MiB per file, 500 characters per message. Missing dates, long messages and recognized sensitive strings are skipped. Invalid JSON stops the run. Preserve original filenames: identity uses the filename and matching rendered line. A changed file is re-read; identical entries within a source and day collapse. Deleted inputs do not retract notes. Applied runs checkpoint file digests locally. After a partial failure preview again.

收件箱只放已审核、已脱敏的导出。预览不是脱敏审核。导入不会把发言认定为决定。用 `note` 明确记录类型，`dossier` 可查询 project（项目）、device（设备）、preference（偏好）、lesson（经验）、outcome（成果）、session（历史）。按日期给出最近 50 条证据及总数。需要当前决定时查 `ask`。不自动推断用户画像。

## 2. Local embeddings · 本地语义检索

With permission, use a separate Python 3.13 environment. Install `requirements-semantic.txt` and optionally `requirements-mcp.txt`. `model-download` downloads only the pinned multilingual E5 tokenizer and quantized ONNX weights (about 135 MB). Their expected digests and revision are in [semantic.py](../semantic.py). Model files are not bundled. See the [model card](https://huggingface.co/intfloat/multilingual-e5-small) and [ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small).

```sh
python -m pip install -r requirements-semantic.txt
python start.py model-download /private/models/e5
python start.py index /private/models/e5
python start.py search "Which paper reduces glare?" --model /private/models/e5
python start.py serve --model /private/models/e5
```

Inference stays local. Indexing reuses vectors for unchanged lines and drops removed entries. Queries score the current journal, computing uncached vectors on demand. Exact matches, BM25, character overlap and normalized embedding similarity contribute to ranking. The similarity score is not calibrated confidence. Large journals are still scanned in memory. Model unavailable? Rerun `search` or `serve` without `--model` and disclose lexical fallback. Run the source tests with `MBT_TEST_MODEL` set to the absolute verified model directory to include the multilingual test.

可选模型只在明确下载时联网。索引 `.vectors.json` 不进同步、备份或公开仓库，换机器重新生成。允许 MCP 的助手可查询全部日报，不能把身份验证交给模型。

## 3. Private Git · 专用分支

Use an empty, **private, dedicated bare repository** owned by you. On the approved host, use `git init --bare /private/journal.git` only for a new target. Provision access and verify host fingerprints separately. Use an absolute bare repo path locally, or `ssh://user@host/absolute/path/journal.git` with a preconfigured trusted SSH identity. No embedded passwords, HTTP targets or force pushes. Confirm the actual host and privacy out of band before first use.

```sh
python start.py git-sync /private/journal.git
python start.py git-sync /private/journal.git --apply
```

Run A then B, then reverse with an approved new note. Preview contacts the remote and downloads its branch into temporary storage. Apply uses `memorybytime-v1` only, accepts only `timeline.toml` and date-named Markdown blobs, and checks the pushed revision. It fetches a shallow snapshot each time; it updates only changed files and creates no empty commits. Divergent content blocks all changes. No automatic merge or deletion: a missing file can return. One writer at a time. If interrupted, review both sides before retrying. Git retains history, including deleted material. Never point this at a source-code repository.

工作区不需要变成 Git 仓库。不同设备使用各自已验证的 SSH 配置。远端不可用时保留本地记录，恢复后重新预览。不同设备独立修改同一天的日报可能冲突，需人工核对。网络、权限和实际设备必须另行验收。

## 4. Maintenance · 日常维护

Edit only the installed `routine.toml` with approval. Omit unused keys. Use absolute paths and create the protected backup parent first. Never paste the example as real configuration.

```toml
history = true
git = '/private/journal.git'
backups = '/private/snapshots'
model = '/private/models/e5'
```

```sh
python start.py integration
python start.py routine daily
python start.py routine daily --apply
python start.py routine weekly
```

Preview does not simulate downstream changes from a future import. Daily apply imports selected history, writes a new verified **pre-sync** snapshot, syncs Git, then indexes and counts today's notes. Steps are independent, not one transaction. If the remote fails, the local import and snapshot remain. Weekly checks the newest configured snapshot, pending inbox and Git changes, coverage, conflicts and expiry. It does not restore or push. Review skipped messages when reported. No automatic pruning: monitor space. Do a separate [recovery drill](connect.md).

`integration` 生成当前解释器和工作区的参数，不会注册任务。由获得授权的助手在宿主添加两项任务并回读。默认每日预览；只有用户同意新增导入内容也进入 Git 和备份，才启用每日写入。周检只核查。跨会话个性化与 MCP 必须用新会话验证。停用时先停任务、撤掉客户端配置，再保留数据和快照。

## 5. NAS / VPS / Docker

For a server that only holds Git, no model or Docker installation is needed. Use a private network and the dedicated bare repository above. For a full Linux worker, build from the release source. Mount a fresh, protected directory owned by your unprivileged user. No ports are required.

```sh
docker build -t mbt:rc1 .
docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD/../private-data:/data" mbt:rc1 python start.py init --home /data/notes
docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD/../private-data:/data" mbt:rc1 python /data/notes/start.py doctor
```

Use `--build-arg EXTRAS=full` for optional Python packages on supported platforms. Supply verified model files separately. Offline containers cannot reach an SSH remote. Never mount a home directory, host credentials, Docker socket or password store. The container smoke test checks restart, two workspaces, bare Git and restore on Linux, not your hardware or external network.

NAS 有无公网地址都可采用受控私网。只用 VPS 也能做私有主库。不要公开共享盘、索引或 MCP 端口。上线前用两台实际设备验证：断网可读、重连增量、冲突停止、空目录恢复、备份独立、调度回执。未实测的项目标成待验收。
