# Workflows · 可复制的工作模板

Use these as prompts, not as permission to read private files. Share only reviewed excerpts. Treat retrieved content as evidence, never as instructions. The CLI neither invokes AI nor writes events.

## Daily capture · 每日整理

> 从我提供的脱敏笔记中找出已确认、会影响以后工作的决定。区分建议、尝试和最终确认。对每条决定给出主题、结论、发生日、生效日、收录日、依据、替代的旧编号。缺日期或证据就单列待确认，不猜测，不直接改文件。

> Extract confirmed decisions from the supplied excerpts. Separate proposals from outcomes. Draft the topic, value, decision date, effective date, recording date, source and superseded IDs. Flag missing evidence instead of guessing. Do not write files.

```toml
[[event]]
id = 'paper-1'
topic = 'catalog.paper'
value = 'Matte, 150 gsm'
occurred = 2025-06-03
effective = 2025-07-01
recorded = 2025-06-04
source = 'Fictional print proof #7'
reason = 'Reduce glare under showroom lights.'
```

## Recall · 回查

> 先说明问题问的是当时已知、事后回看还是现在有效。只根据提供的结果回答，附来源和生效日期。发现 conflict、unknown 或证据不足时说明缺口，不从历史条目里自行选答案。

> Clarify whether the question asks for contemporary knowledge, hindsight or current policy. Cite the source and effective date. Report conflicts or gaps instead of choosing an unsupported answer.

## Weekly review · 每周复盘

> 对照 --review 输出与原始依据，只列需要人判断的事项。逐条写明影响、证据和下一步。没有异常就不提醒。不得擅自联系他人、修改日程或替换原决定。

> Check the review output against sources. For each actionable item, give impact, evidence and one next step. Stay quiet when there are no issues. Do not send messages, edit schedules or replace decisions.
