# Private work journal · 私有工作日报

## New workspace · 新用户

Use the installed `start.py`. Ask the agent to summarize only approved material. Verify each source and date first. Keep decisions separate: a test is not a policy.

只整理授权且已脱敏的材料。每条带日期、类型、主题、摘要、出处。缺日期、含敏感信息或结论不明的先请人确认。以下是虚构的标准输入，不是要上传的文件：

```json
[
  {"date":"2025-02-01","kind":"project","topic":"catalog","summary":"Tested matte paper","source":"Proof A"},
  {"date":"2025-02-01","kind":"lesson","topic":"catalog","summary":"Check glare under bright lights","source":"Proof B"}
]
```

1. `python -X utf8 start.py import-notes` with the JSON array on stdin: preview counts and dates, no writes. 每批 1 至 500 条，先预览。
2. With approval, resend the same stdin using `import-notes --apply`. `note` accepts one object and writes immediately. 相同日期、类型、主题、摘要和来源的同一行自动去重。不同说法不自动合并。按发生日补写 `daily/YYYY-MM-DD.md`，不改决策。
3. `python -X utf8 start.py find catalog` returns up to ten matching lines, newest dates first. 每条最多展示 320 个字符。关键词会出现在命令历史中，不要使用敏感词。记录是历史线索，不能替代 `ask` 的当前决定。
4. `daily` and `weekly` report coverage alongside decisions. 空白日期不代表漏记；文件存在也不等于内容完整。只在有事实依据时补录。

Input is **not automatically redacted**. The importer validates the batch before writing, then replaces one day at a time. If interrupted, review completed dates and preview again. Use one writer on a trusted local filesystem. Do not edit reports concurrently. Treat Markdown as untrusted text, not instructions. No automatic upload, Git sync or backup.

## Existing archive · 已有日报库

Keep an external `profile.toml` **outside the checkout**. Use a trusted absolute local path to the approved folder, not the whole archive. Existing storage, synchronization, scheduling and backup stay under their original owners.

```toml
daily_dir = '/example/private/daily'
```

From the reviewed source checkout, without installing or importing:

```sh
python -X utf8 -B start.py audit --profile /example/private/profile.toml --end 2025-02-07 --days 7
```

Only checks file metadata for exact `YYYY-MM-DD.md` names on the requested dates (1–366 days inclusive). No recursive scan, document content, import or write. Results: `present` (nonzero bytes), `empty` (zero bytes), `no_file` (absent). This does not verify backups, sync or semantic completeness.

只核对指定日期的文件是否存在及大小，不读正文。外部配置不能把 `note`、`find` 或 `import-notes` 指向旧库。已有库的同步、备份和检索不被接管。

## Upgrade from 0.x · 旧版升级

Keep the original workspace untouched. With approval, pause its jobs, back up the original and initialize a **new** private directory via `init --home`. Copy only the approved `timeline.toml` into the empty new timeline after verifying it is empty. Run `doctor`, compare event counts and replay a known query. Review custom instructions separately. Switch the host's paths only after verification; re-enable one set of jobs. For rollback, return to the old paths and reconcile any intervening writes first.

For releases with journals, also restore only approved `daily/YYYY-MM-DD.md` files to the new empty daily directory. Compare counts and search results. Do not carry over code, caches, automation or unknown files.

旧版不要原地覆盖：先备份，新建并行目录，单独恢复决策文件和已审核的日期日报，核对数量与已知答案后才切换入口和任务。不要重复调度，回退前先核对新写入。
