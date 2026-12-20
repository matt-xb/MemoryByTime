# Roadmap · 路线图

Milestones are proposals, not release promises. Each must work with fictional fixtures before any real data is used.

| Stage | Acceptance test / 验收标准 |
|---|---|
| 0.1 · Timeline | Replay a late entry, expose competing decisions, flag expiry without changing files. 双日期回放、冲突与到期检查。 |
| 0.2 · Agent setup | Isolated workspace, explicit capture, verified recall and optional host integration. 独立工作区、确认后写入、回读和可选宿主接入。 |
| Next · Import | Preview a Markdown import, track a source and skip duplicates on a second run. 支持预览、来源追踪、重复导入不重复记账。 |
| Search | Compare keyword and semantic retrieval on held-out questions. Never answer a historical query with future knowledge. 独立题集验证，历史查询不泄露未来记录。 |
| MCP | Read-only search and bounded excerpts from the same revision; deny unapproved paths. 只读、同版本、限定范围。 |
| Relationships | Trace a project to a decision and its evidence without duplicating the event. 关系是视图，事件只记一次。 |
| Proactive review | Suggestions cite evidence, respect dismissal and never take action without consent. 可关闭、可追溯、不自动执行。 |
| Multi-device | Document a tested NAS/VPS path, offline behavior and backup restore drill. 验证离线、同步冲突与恢复。 |

Help prioritize: share a **fictional** case where two dates, an old decision or an unresolved contradiction changes the answer.
