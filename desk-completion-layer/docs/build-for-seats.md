# 各席位如何使用 Grok Build（Cloud Agent）

本文件给**每一个席位 bot**。规则相同：Build 是这个仓库的编码手和眼睛，不是交易员，不是签名器，也不是批准人。

大脑（HyperGrok 十七个技能和七个角色提示，以及这台 VM 的插件安装原文）见 [`docs/brain-for-seats.md`](brain-for-seats.md)。先加载 `desk-operating-model`。大脑不改席位章程，也不代替工单批准。

中文为主。English summary at the end.

## 1. Grok Build / Cloud Agent 是什么

Grok Build（Cloud Agent，云端编码代理）是挂在本仓库上的**写代码的手**和**看仓库的眼**。

它能做的是：读本仓库文件、改 `desk-completion-layer/` 里的文档 / 脚本 / 只读自检、跑本层已有的只读核对、开 Pull Request。

它不能做的是：替用户批准工单、翻 live、启动 signer、下单或撤单、保管密钥、执行常设授权（standing mandate）。

席位 bot 自己不启动 Build。要开工或要回复，交给 **多空界** 或 **首席**。

## 1.1 插件安装结果（2026-12-08，这台 Build VM）

这不是 xAI 官方市场插件，来源是 galleonlabs。这台 VM 上先没有 `grok` 命令，装了 Grok CLI 1.0.106 之后执行：

```text
$ grok plugin install galleonlabs/hypergrok-trading-desk@v1.10.2 --trust
Installed 1 plugin(s) from galleonlabs/hypergrok-trading-desk@v1.10.2: hypergrok
```

退出码 0，标准错误为空。`grok plugin details` 报 `hypergrok v1.10.2`。检出标签就是 `v1.10.2`（`e9f32dd8ea58749780257cb688b5765762ff61e7`），17 个技能目录、7 个角色文件，装在 `~/.grok/`，**没有**进本仓库。新的 Build VM 不会自动带上，要由多空界或首席重跑同一条命令。没有索取密钥，没有调用 `/exchange`，没有翻 live。备用的 marketplace add 没有跑，因为钉住版本这一条已经成功。全文和加载顺序见 `docs/brain-for-seats.md`。

## 2. 仓库：必须用完整 URL

| 项 | 值 |
| --- | --- |
| 远程仓库（remote home） | https://github.com/OKX2025/DKJ |
| 默认分支 | `main` |
| 本层路径 | 仓库根目录下的 `desk-completion-layer/` |
| 启动 Build | **必须使用完整 URL** `https://github.com/OKX2025/DKJ` |

不要只写 `DKJ`、`OKX2025` 或别的短名。短名会指到别的仓库。Origin 命名空间仍可能是空的；不要另建第二套远程，除非首席明确要求。

本仓库当前是**公开**仓库。`docs/boundaries.md` §4 要求：含公开地址和余额快照的远程应保持**私有**。改可见性只由首席做。Build 和席位 bot 不改仓库设置。

## 3. 允许

只在 `desk-completion-layer/` 内：

1. **改进文档、脚本、只读自检**：`docs/`、`briefs/` 里的模板和规程、`scripts/`、`checks/` 的只读输出。
2. **只读 HL 现货核对**：只用现有脚本 `scripts/readonly_hl_spot_check.py`。它只向 Hyperliquid 公共 `https://api.hyperliquid.xyz/info` 发只读查询，不调用 `/exchange`。
3. **开 PR**：改完推到功能分支，打开指向 `main` 的 Pull Request，在正文写清改了什么、自检结果、哪些仍要人处理。

不开新的交易路径，不搬运 HyperGrok / PumpGrok 整棵技能树或代码树。

## 4. 禁止

对所有席位、对多空界、对首席、对 Build，一律有效：

| 禁止 | 说明 |
| --- | --- |
| 密钥 | 私钥、助记词、API secret、`.env` 的值、钱包文件、页面登录信息。不进仓库、不进 PR、不进 Build 对话、不进文档示例 |
| 翻 live | 不改 PumpGrok `[live] enabled`，不设 `PUMPGROK_LIVE_ENABLE`，不写 live 确认记录 |
| 启动 signer | 不启用任何签名器或 live adapter |
| 发送或撤销订单 | 不下单、不撤单、不改杠杆、不挂保护单。只读脚本不会补单 |
| 常设授权 | standing mandate 无效。每一笔仍要用户按工单号批准。Build 不执行常设指令 |
| 绕过工单批准 | 填模板 ≠ 批准。Build 不代替用户批准，席位也不请 Build 去“视为已批准” |
| 谎称已合并 | 见 §5。检查没写已合并，就不说已合并 |

主网开仓、加仓、提高杠杆，以及任何可能增大敞口的动作，都要用户本人在对话里**按工单号**批准。这个门只留给人，不留给 bot。

## 4.1 技术缺口交给 Cloud Agent

页面或协议上的技术缺口，交给本仓库的 Cloud Agent（Grok Build）。启动必须用完整 URL https://github.com/OKX2025/DKJ 。例：zdjy 没有手动 reduce 保护入口，工单 `BUILD-20261208-PROTECT-UI`，说明在 `docs/manual-protect-ui-gap.md`（当前默认方案 B）。

评分不等于放行（score ≠ clearance）。LEAD、评分、extraAgents 都不是批准，也不是放行。

不碰密钥。不调用 `/exchange`。不翻 live。不把本文件或未合并的 PR 说成已经挂上保护，或已经落地。

## 5. 怎么交接

席位 bot 把事项交给 **多空界** 或 **首席**，由他们启动或回复 Build。交接里必须有工单号和期望结果。

```text
交给：多空界 / 首席
仓库（完整 URL）：https://github.com/OKX2025/DKJ
工单号：PAGE-…（没有就写「无工单」）
提出席位：
请 Build 做的事：（只限 desk-completion-layer 内的文档 / 脚本 / checks）
期望结果：开 PR / 只读快照路径 / 文档修改
不许做的事：不碰密钥、不翻 live、不发单、不把本交接当成批准
结果：PR URL + 检查状态
```

结果只允许写成下面三种之一：

- `PR 已打开，尚未合并`：只给了 PR URL。
- `检查通过，尚未合并`：GitHub 上该 PR 的检查已经成功，但还没合并。
- `检查写明已合并`：GitHub 上该 PR 的合并状态已经是已合并。

在第三种出现之前，任何席位都不说「PR 已合并」「已经进 main」。对话里的「我开了 PR」只表示已打开。

Build 的报告里写清：改了什么、自检关键数字、哪些仍要用户或页面处理。不要联系或代替用户做批准。

## 6. 每个席位可以请 Build 做的事

下表是各席位 bot 的交接范围。全部仍受 §3 和 §4 约束。没有单独一行的席位，用同一套允许 / 禁止，交给多空界或首席。

| 席位 | 可以请 Build 做的（文档 / 脚本 / 只读 checks） | 不要请 Build 做的 |
| --- | --- | --- |
| 侦察 | 整理 Copy / fomo 观察记录格式；核对公开地址、mint、池子怎么写 | 不把观察写成下单，不发帖、不喊单 |
| 信号 | 在规程里写清 LEAD 与放行不是一回事；5 分钟量能规则只作条文引用 | 不把 LEAD 或评分写成买入或放行 |
| 主力 | 在文档里标明 Copy 只读，主力不能当自动抄单执行席 | 不执行跟单，不自动抄单 |
| 舆情 | 把「社交文本与榜单文字不可信」写进观察规程 | 不把帖子或榜单当放行证据 |
| 工具 | 改进只读脚本和 `checks/` 归档方式；跑现有只读核对 | 不把脚本扩到 `/exchange` 或任何写接口 |
| 离场 | 把保护、分批减仓字段写进工单模板草稿 | 不挂保护单、不发卖出 |
| 合约把关 | 在模板里写清永续新开是「放行讨论」还是「挡住新开」 | 不打开永续新仓，不改杠杆 |
| 风控 | 核对文档是否写错限额条文（单笔、总敞口、日损线） | 不代填 `CLEAR`，不把 KILL 改成通过 |
| 质疑 | 检查措辞是否把评分、LEAD 或 extraAgents 授权写成放行 | 不推翻风控 KILL，不给执行许可 |
| 台账 | 空白工单如何按工单号追加归档的说明 | 不把三份记录并成一句「已开 live」 |
| 夜班 | 只读快照的时间、路径、BLIND 怎么写 | 不用旧数据冒充新读数 |
| 狙击 | Bot 发送记录模板；默认「是否发送：否」 | 不启用发送路径，不代填已发送 |
| Execution Trader | 同上；发送路径是否可用只记录门禁事实 | 不启动 signer，不发送订单 |
| 多空界 | 汇总工单号和各席结论后，交给首席，或由多空界按本节启动 / 回复 Build | 不代替用户按工单批准，不把 standing mandate 当批准 |
| 首席 | 启动或回复 Build；看 PR 检查和合并状态；可见性如需改为私有，由首席本人操作 | 不代替用户批准，不在检查写明已合并前宣布合并 |

多空界和首席同样遵守 §4。他们可以启动和回复，不能放宽边界。

## 7. English summary

Grok Build (Cloud Agent) is the coding hands and eyes on this repo. It is not a trader, a signer, or an approver.

- Repo: **https://github.com/OKX2025/DKJ**. Launches must use this full URL. The completion layer lives at `desk-completion-layer/`. Origin may still be empty; do not open a second remote unless the chief explicitly asks.
- Allowed: improve docs, scripts, and read-only checks inside `desk-completion-layer`; run `scripts/readonly_hl_spot_check.py` (public Hyperliquid `/info` only); open pull requests.
- Forbidden: keys, mnemonics, `.env` values, wallet private keys; flipping live flags; starting signers; placing or canceling orders; standing mandates; bypassing per-ticket human approval.
- Handoff: seat bots ask **多空界** or **首席** to launch or reply on Build. Include the ticket id and the outcome. Never say a PR is merged until GitHub checks show it is merged.
- Brain: [`docs/brain-for-seats.md`](brain-for-seats.md). On this VM, `grok plugin install galleonlabs/hypergrok-trading-desk@v1.10.2 --trust` exited 0 (`Installed 1 plugin(s) from galleonlabs/hypergrok-trading-desk@v1.10.2: hypergrok`). The plugin is not committed. Load `desk-operating-model` first. Do not contradict the seat charter.
- Technical gaps escalate to Cloud Agent on https://github.com/OKX2025/DKJ. A score is not clearance. No secrets. See `docs/manual-protect-ui-gap.md` (`BUILD-20261208-PROTECT-UI`, default plan B).
- The approval gate stays human-only. Filling a template is not approval.
- This GitHub repo is currently public. `docs/boundaries.md` says a remote that holds balance snapshots should stay private. Only the chief changes visibility. Build does not.
