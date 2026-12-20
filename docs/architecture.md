# One timeline, many readers · 中央个人知识库

**Central means one authoritative history, not one mandatory server.** Start with a file. Add infrastructure only when a second reader or a larger collection needs it.

**中央指的是只有一份权威历史，不是必须买一台服务器。** 一个人、一台电脑、一个私有文件就可以开始。下面实线是第一版的手动工作流，虚线是可选的扩展设计。

```mermaid
flowchart TD
    N["Notes / 原始笔记"] --> H["Human review / 人工确认"]
    H --> T["Private timeline / 私有时间轴"]
    T --> Q["Local CLI / 按日期回放"]
    Q --> R["Review evidence / 核对出处"]
    R --> A["Share selected excerpts / 按需交给 AI"]
    T -.-> B["Separate backup / 独立备份"]
    T -.-> F["Full build / 工作站全量建索引"]
    F -.-> I["Search index / 常在线设备增量维护"]
    T -.-> I
    I -.-> M["Read-only MCP / 只读查询"]
    M -.-> R
```

Solid lines show the manual workflow. Dashed lines are optional, not installed services. [The release candidate](operations.md) supports a private Git data branch, independent snapshots and a local, rebuildable E5 cache per workspace. A shared always-on index remains a deployment design, not a bundled service.

## A working week · 一周怎么用

| When | Action | 怎么做 |
|---|---|---|
| After a decision | Append a verified event. Keep the evidence private. | 会议后只记确认过的结论，标出生效日和来源。 |
| Before acting | Query the topic. Check the source before sharing. | 开工前查当前决定。若有冲突，先核实再执行。 |
| After a late correction | Compare the same `--at` with two `--known` dates. | 补录后固定同一天，分别看当时和现在能查到的答案。 |
| Weekly | Run `--review`. Confirm or dismiss each finding manually. | 复盘冲突、空档和即将到期的事项，不让 AI 自行改决定。 |

## Growing beyond one machine · 多设备设计

1. **One writer.** Publish reviewed revisions to a private store. Readers work from a known revision. 单点写入，其他设备读取明确版本。断网时标明副本日期，不假装是最新状态。
2. **Disposable index.** Build a full index on a workstation. Apply subsequent changes, including deletions, on an always-on host. 索引可以重建。新索引校验通过再切换，失败时保留旧版并提示滞后。
3. **Same-revision evidence.** A search hit carries a revision and a source reference. Never silently open a different revision. 命中和回读必须同版。先限制可见范围，再检索；只返回必要片段。
4. **Independent recovery.** Restore to a fresh location and replay a known query. 同步会传播误删，不能替代备份。恢复演练要核对答案和出处，不能只数文件。

[Choose a setup / 选择部署方式](guide.md) · [Daily and weekly prompts / 工作模板](../templates/workflow.md) · [Roadmap / 路线图](../ROADMAP.md)
