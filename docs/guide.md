# Field guide · 时间轴与部署选择

## One timeline, several clocks · 一条时间线，几种时间

| Field | Meaning | 含义 |
|---|---|---|
| `id` | Unique event identifier | 稳定且唯一的事件编号 |
| `topic` | One question with one answer at a time | 同一时刻只应有一个答案的主题 |
| `value` | Decision in plain language | 结论，不复制整段聊天 |
| `source` | Pointer to evidence, not fetched by the CLI | 私有证据定位符，不自动打开 |
| `occurred` | Optional date of decision | 作出决定的日期，可省略 |
| `effective` | First day in force | 生效日，含当天 |
| `recorded` | Day the knowledge base learned it | 收录日，补录时不倒填 |
| `until` | Optional first day out of force | 失效日，不含当天 |
| `reason` | Optional rationale | 可选的变更原因 |
| `replaces` | Optional list of earlier IDs in the same topic | 明确替代哪些旧决定 |

Use unquoted TOML dates, e.g. `effective = 2025-03-01`. Choose one shared calendar timezone before recording. The CLI operates on whole days, not timestamps. It never substitutes file modification time for an event date.

`--known` filters what has been recorded. `--at` selects what has become effective. A visible successor retires the referenced IDs permanently, even after the successor expires. No implicit revival. Multiple remaining records yield `conflict`, even with identical text. Zero yields `unknown`. Resolve a conflict by verifying evidence and adding a later event replacing both IDs. Same-day ordering, uncertain dates and retroactive corrections of a single mistaken row need human review in v0.1. Editing an old row changes replay results: this file is not a tamper-proof audit trail.

按天记录，先约定统一时区。先按收录日确定当时知道什么，再按生效日筛选。同一主题不按“最后写入获胜”处理。旧决定被明确替代后不会因新决定过期而复活；需要恢复时另记事件。多个有效候选即 `conflict`，没有有效记录即 `unknown`。同日多次改动、日期不明或原始记录有误时，请人工核对，不要虚构日期。直接改旧行会改变回放结果。

`--review` reports current conflicts, topics with prior history but no active record, and active records expiring within the horizon without an unambiguous successor on that date. It does not predict every future conflict. It only prints JSON; it does not schedule anything.

## Where should the data live? · 怎么选部署方式？

These are storage patterns, **not bundled network services**. Run the CLI wherever Python 3.11+ can read your private file. Keep code, private data and backups separate.

| 条件 / Setup | 推荐起步 / Starting point |
|---|---|
| 一台电脑 / Laptop | 仓库外的私有文件，定期做独立备份。Local file plus separate backup. |
| 多台电脑同一局域网 / LAN | 共享目录只读分发，一人写入。One writer, read-only copies. |
| NAS 有公网 IP / Reachable NAS | 经受控私网访问，不公开共享盘或数据库。Use authenticated private access, not public shares. |
| NAS 无公网 IP / NAS behind NAT | 可用已有组网工具，未必需要 VPS。Use a private overlay; a VPS is optional. |
| NAS + VPS | VPS 可只做受控中转，资料留家里。Keep data on the NAS and use a private relay. |
| 只有 VPS / VPS only | 限制文件权限，另存可恢复备份。Restrict access and keep a separate recoverable backup. |

For a first trial use fictional data. Verify access from a second device, then disconnect the network and check what remains readable. Restore a backup to a new location and rerun the same dated query. A synced deletion is still a deletion.

先用虚构资料测试跨设备访问、断网读取和备份恢复。不要把同步当备份。若使用 Git，请单独建私有仓库，不要把个人数据放到本项目的分支、Fork 或历史里。
