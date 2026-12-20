![MemoryByTime：决定于 2 月 24 日作出，3 月 1 日起生效，3 月 8 日才入库](docs/timeline.svg)

# MemoryByTime｜用时间组织个人知识库

**“当时实际生效的是什么？”和“我当时知道的是什么？”是两个问题。**

[English](README.md) · [中央知识库架构图](docs/architecture.md) · [部署选择与时间规则](docs/guide.md) · [可复制的工作模板](templates/workflow.md) · [路线图](ROADMAP.md) · [贡献指南](CONTRIBUTING.md)

## 把这句话发给你的 AI

```text
请帮我安装 https://github.com/matt-xb/MemoryByTime 的 v0.4.0，先审查代码，再按 SETUP.md 实际在本机安装并验收。使用独立私有目录，不动原来的知识库。MCP、同步、备份、个性化和定时任务一次问我确认。最后告诉我哪些已生效、哪些还需要我操作。
```

需要能操作你电脑的 AI 助手和 Python 3.11+。纯聊天窗口只能指导。安装后打开私有工作区，试着说：

> 记住：演示项目从今天起每周四评审，依据是我这次确认。

> 演示项目哪天评审？什么时候开始的？

默认只在本地工作区使用。助手获得授权后可按宿主能力接入个性化和定时任务；无法自动设置时提供可粘贴的内容。日检只汇总已登记的变化，周检查冲突、空档和到期，不会自动读取聊天。**不需要 NAS、VPS 或公网 IP。**

自己装：在解压后的源码目录运行 `python -X utf8 start.py init`，再到输出的私有目录执行 `python -X utf8 start.py doctor`。[安装、验收与停用](SETUP.md) · [AI 工作规则](AGENTS.md)

## 同一套核心，自己的资料

“试过哑光纸”是工作记录，“下周起统一用哑光纸”才是决定。前者进 Markdown 日报，后者进决策时间轴。把审核过的会话摘要交给 AI，可以预览、去重、按原日期补录，之后按关键词回查。已有日报库可用私有配置只核对日期，不迁移、不读取正文。[工作流和私有配置](docs/journal.md)

## 为什么要区分两个日期？

假设工作室原本每周二评审。2 月 24 日，大家决定从 3 月 1 日起改到周四，但会议纪要直到 3 月 8 日才补录。现在回看 3 月 5 日：

| 你想问的 | 应该回答 | 根据 |
|---|---|---|
| 那天按手头的资料，为什么我会说周二？ | 周二 | 当时能看到的工作手册 |
| 现在回看，那天真正生效的安排是什么？ | 周四 | 后来补录、3 月 1 日生效的纪要 |

这就是时间轴的作用。**时间串起变化，项目、设备、人物是看这条时间线的不同角度。** AI 可以换，但每条决定的来源、时间和替代关系都留在自己手里。

## 手动体验历史回放（可选）

只需要 Python 3.11 或以上版本。没有 NAS、服务器、显卡、模型或 API Key 也能运行。下载仓库 ZIP 并解压，或执行：

```sh
git clone https://github.com/matt-xb/MemoryByTime.git
cd MemoryByTime
```

在项目目录运行两次，观察 `events` 里的 `value` 和 `source`：

```sh
python -X utf8 memory.py examples/story.toml studio.review --at 2025-03-05 --known 2025-03-05
python -X utf8 memory.py examples/story.toml studio.review --at 2025-03-05 --known 2025-03-08
```

第一次是周二，第二次是周四。加 `--history` 可看当时已登记且已生效过的历史。再跑一次周检：

```sh
python -X utf8 memory.py examples/story.toml --review --at 2025-03-05 --known 2025-03-05
```

会看到两件需要人判断的事：投影仪借期将在 3 月 10 日结束，会议室同时存在 A、B 两份不同安排。程序不会擅自选一个，也不会替你发消息。

## 用在自己的工作里

1. 在仓库外建一个私有文件，例如 `../my-decisions.toml`。从[虚构样例](examples/story.toml)复制第一条事件，换成自己的一项决定。原始笔记可继续用 Markdown，无需搬家。
2. 比如把「产品手册用哪种纸」固定为 `catalog.paper`。纸张换了就另记一条，用 `replaces` 指向旧决定，写清何时生效、为什么换、证据在哪。
3. 执行 `python -X utf8 memory.py ../my-decisions.toml catalog.paper`。只把核对过、确实需要的结果交给 AI。没有证据就保留未知，不拿旧记录猜现状。
4. 每周用 `--review` 看冲突、过期后没有接替的决定和即将到期的事项。可加 `--days 14`。参考[每日整理与每周复盘模板](templates/workflow.md)。

## 当前版本的边界

已实现：独立工作区初始化、单条决定写入、按生效日和入库日回看、每日变更摘要、冲突与到期检查。按主题精确查询，不是自然语言搜索。在源码目录运行 `python -m unittest -v` 可自测。

进阶功能：[采集已确认的会话片段、双向文件同步、快照恢复、混合检索和只读 MCP](docs/connect.md)。只有 MCP 需要额外依赖。检索使用 BM25 和字符相似度，不是神经网络语义搜索。同步面向受信目录，不自带 Git 传输或后台任务。不会自动扫描聊天、脱敏或加密。参见[路线图](ROADMAP.md)。

**请勿在公开仓库、Issue 或截图里放真实聊天、客户资料、凭据和备份。** [安全说明](SECURITY.md) · [MIT 许可证](LICENSE)
