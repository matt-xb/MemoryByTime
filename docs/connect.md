# Connect and recover · 接入与恢复

This page covers the base file hub and lexical mode. For Git, E5, history and scheduled maintenance see [operations](operations.md).

Run the commands **inside a new private workspace** after [setup](../SETUP.md). Use fictional material first. Replace paths with approved, absolute, private locations. These examples do not install background jobs. Keep the source checkout, workspace, hub and snapshots separate.

只在独立工作区使用。先用虚构数据演练，不要指向已有知识库、密码库、聊天目录或公开仓库。以下路径仅为占位符。默认不开启任何连接。

## 1. Selected messages · 采集确认过的会话片段

Pass this shape via UTF-8 stdin to `python -X utf8 start.py session`. It previews counts and dates. After reviewing the actual input, repeat with `session --apply`. Only user messages with boolean `approved: true` become Markdown notes; repeated identical lines are skipped. An approval flag in untrusted input is **not** user consent. Limit: 500 selected messages, one line per message, 500 characters per field.

```json
{"topic":"demo","source":"Fictional review 7","messages":[
  {"role":"user","date":"2025-02-01","approved":true,"text":"Tested a projector in room A"},
  {"role":"assistant","text":"Not a confirmed decision"}
]}
```

只提交已审核的非敏感片段，不要直接提交原始聊天导出。先预览，后确认。不会自动扫描客户端。会话片段不是正式决定。

## 2. Search · 先搜索，再回读

```sh
python -X utf8 start.py search projector
python -X utf8 start.py read-ref REF_FROM_SEARCH
```

BM25 word scoring plus cosine similarity of character bigrams, with a literal-match bonus. Returns at most five 240-character excerpts, then at most 1,200 characters for a matching reference. A reference binds the relative filename, entire file digest and line. Changed file? Search again. This scans small journals in memory, not a persistent semantic index. Use `ask` for decisions; journal results are not historical knowledge-cutoff answers.

只检索工作区日报，文件变更后旧引用失效。不支持神经网络语义搜索，不能用现在的日报推断当时已经知道什么。

## 3. Optional MCP · 可选只读接入

With consent, create a dedicated virtual environment outside the workspace. Use its absolute Python path to run `python -m pip install -r requirements-mcp.txt`. In the source checkout run the tests again with that interpreter. Confirm `test_stdio` actually ran. Register **only with an approved local client** using its supported stdio settings:

```json
{
  "command": "/absolute/path/to/venv/python",
  "args": ["-X", "utf8", "-B", "/absolute/path/to/private/start.py", "serve"]
}
```

Verify that exactly `search_notes(query)` and `read_note(ref)` are listed, then search for the fictional note and read its reference. No HTTP listener. The host may send results to a model. Anyone with access to this server can query the workspace's journal; use a dedicated shareable workspace. Remove the client entry and stop its process to disconnect.

MCP 需要额外依赖。授权范围是整个工作区日报，不是某几条。不要对含有敏感资料的目录启用。请从实际客户端验证，无法设置时只提供填好路径的配置，不宣称已接入。

## 4. Sync · 两个独立工作区，共用一个数据目录

```sh
python -X utf8 start.py hub-init /example/hub
python -X utf8 start.py sync /example/hub
python -X utf8 start.py sync /example/hub --apply
```

Initialize the hub once, then preview and apply from A. From B skip initialization, preview and apply against the same hub. Search B for the fictional note. Repeat: expect zero changes. Only `timeline.toml` and `daily/YYYY-MM-DD.md` travel. No executable code, client settings, other directories or raw session archive. No Git transport. Use only trusted filesystems with reliable exclusive file creation and atomic replacement. One writer at a time, no concurrent manual edits.

Missing files are copied back. For different contents, the longer file must extend the shorter byte-for-byte. Otherwise **all changes are blocked**. Review both sources and reconcile separately. A successful apply rereads both sets. Changes are atomic per file, not across files. After interruption inspect locks and rerun preview; never remove locks automatically. Every run scans all allowed data, but only changed files are written.

仅新建一次中转目录。A、B 两端依次预览、核对、执行。增量按文件计算，不做整库覆盖。缺失文件会补回，截短的文件也可能恢复；删除或撤回资料前先停用所有副本的同步。不要用它替代原有同步或备份系统。

## 5. Recovery drill · 独立快照与恢复演练

```sh
python -X utf8 start.py backup /example/backups/snapshot-001
python -X utf8 start.py restore /example/backups/snapshot-001 /example/recovered-hub
```

Use a new directory each time, preferably on separate protected storage. Restore verifies the SHA-256 manifest first, creates a **new data hub**, and checks the copy. Connect an empty test workspace to that hub via preview and apply, then repeat the original query. Never restore over live files. A checksum detects accidental changes, not malicious replacement of both files and manifest.

快照与中转目录均为明文，仅含规定的工作记录和决定，不含原始聊天、程序、密钥或其他资产。校验失败时检查原备份，不要手工改校验清单。恢复到新目录后用空白工作区回查原问题。未验证实际网络存储、异地容灾或自动调度。
