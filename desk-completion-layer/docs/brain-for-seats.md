# 各席位如何使用 HyperGrok 大脑

本文件给**每一个席位 bot**。中文为主。English summary at the end.

手和眼的规则在 `docs/build-for-seats.md`。本文件只讲大脑：Build 会话要加载的 HyperGrok 技能和角色提示。大脑不代替席位章程，也不代替工单批准。

## 1. 手/眼 和 大脑

| | 是什么 | 在哪 |
| --- | --- | --- |
| **手 / 眼** | Grok Build（Cloud Agent）。改本仓库的文档、脚本、只读自检，开 Pull Request | https://github.com/OKX2025/DKJ ，完整 URL。本层在 `desk-completion-layer/` |
| **大脑** | HyperGrok 的十七个技能 + 七个角色提示。Build 会话要加载它们，先加载 `desk-operating-model` | 社区插件 `galleonlabs/hypergrok-trading-desk@v1.10.2`。不是 xAI 官方市场插件 |

Bot 席在柜台盒子上**已经有**共享的 `desk-*` 技能。Build 再加载 HyperGrok 的同名技能时，不得改席位章程，不得把填写模板或常设授权写成批准。两边冲突时，以席位章程和「用户按工单号批准」为准。

不要把 HyperGrok / PumpGrok 整棵树拷进本仓库。本仓库只留这份说明。

## 2. 这次插件安装（Build VM，2026-12-08）

这台 Build VM 上原先没有 `grok` 命令。先装了 Grok CLI **1.0.106**（`f5c6f2a85b5a`），没有提供 API key。然后按钉住的社区版本安装。标准输出原文：

```text
$ grok plugin install galleonlabs/hypergrok-trading-desk@v1.10.2 --trust
Installed 1 plugin(s) from galleonlabs/hypergrok-trading-desk@v1.10.2: hypergrok
```

退出码 **0**。标准错误为空。没有走 marketplace add 那条备用命令，因为上面这条已经成功。

随后核对：

```text
$ grok plugin list
  hypergrok-trading-desk-b582123f: hypergrok [git: https://github.com/galleonlabs/hypergrok-trading-desk]

$ grok plugin details hypergrok
hypergrok-trading-desk-b582123f
  path: /home/ubuntu/.grok/installed-plugins/hypergrok-trading-desk-b582123f
  kind: git: https://github.com/galleonlabs/hypergrok-trading-desk
  installed: 2026-12-08T05:59:05.795711040+00:00
  updated: 2026-12-08T05:59:05.795711040+00:00
  plugins (1):
    hypergrok v1.10.2
  components: 1 skill dir(s), 0 command dir(s), 1 agent dir(s)
```

检出的 git 提交是 `e9f32dd8ea58749780257cb688b5765762ff61e7`，正好是标签 `v1.10.2`。目录里是 **17** 个技能文件夹和 **7** 个角色文件。CLI 写的 `1 skill dir(s)` / `1 agent dir(s)` 是「各有一个目录」，不是「只有一个技能」。

这次安装只在**这台 VM 的用户目录**（`~/.grok/`），没有写进 DKJ 仓库。新的 Build 虚拟机不会自动带上它。多空界或首席要在新会话里用大脑时，重复同一条命令；仍然不索取密钥，不调用 `/exchange`，不翻 live。

上游说明：Grok Build 会看到 skills 和 agents 目录；`rules/` 是否加载未核实；Claude Code 的 exchange-write 钩子不会在 Build 里生效。所以批准不能靠插件钩子，仍靠用户按工单号批准。

## 3. Build 会话怎么加载

顺序固定：

1. 先加载 `desk-operating-model`（台子怎么协作、证据、批准、交接）。
2. 再按活加载下面其余技能和七个角色提示。
3. 动笔改仓库之前，先读 `docs/boundaries.md` 和 `docs/build-for-seats.md`。

HyperGrok 的七个角色**不是**多空界席位表。侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader、多空界、首席，仍按 `docs/build-for-seats.md` §6。同名（尤其是 Execution Trader、Risk Manager 与风控席）不合并成一个席位。

## 4. 十七个技能

| 技能 | 一句话 |
| --- | --- |
| `desk-operating-model` | 台子怎么协作。每次先加载 |
| `desk-trade-lifecycle` | 一笔从想法到复盘的工序和工单 |
| `desk-risk-limits` | 限额、仓位大小、可否决 |
| `desk-execution-protocol` | 已批准工单怎么变成一次动作并回读 |
| `desk-monitoring` | 交易之间怎么看市场和账户 |
| `desk-post-trade-review` | 复盘过程，不把盈亏当过程分 |
| `desk-incident-response` | 发送结果不明、意外成交、无保护时怎么处理 |
| `desk-strategy-lab` | 只把用户自己的想法写成可检验规则 |
| `hypergrok-bootstrap` | 按钉住的发行做只读就绪检查 |
| `hyperliquid-setup` | 连通性。本仓库的 Build 会话不索取密钥 |
| `hyperliquid-market-data` | 公共行情只读 |
| `hyperliquid-account` | 账户只读 |
| `hyperliquid-orders` | 上游的下单 / 撤单 / 改单技能。DKJ 的 Build 不静默发送 |
| `hyperliquid-positions` | 上游的持仓与杠杆技能。DKJ 的 Build 不改杠杆、不翻 live |
| `hyperliquid-websocket` | 实时订阅 |
| `hyperliquid-advanced` | 少用的写操作。同样不静默发送 |
| `hyperliquid-api-reference` | 接口速查。本层脚本只用公共 `/info` |

## 5. 七个角色提示

来源：插件 `agents/`。`writes_to_exchange` 是上游提示里的标记，**不是**本柜台的发送许可。

| 角色 | 上游标记 | 在 DKJ 的 Build 里 |
| --- | --- | --- |
| Desk Lead | 不下单 | 分派。不代替多空界或首席，不批准工单 |
| Market Analyst | 只读 | 行情简报，数字要有来源和时间 |
| Research Analyst | 只读 | 消息和催化剂，传闻不当事实 |
| Strategist | 不下单 | 不自带策略；只整理用户自己的想法 |
| Risk Manager | 交易所只读，可否决 | 不代填风控席的 `CLEAR`，不推翻席位章程里的 KILL |
| Execution Trader | 上游写着可以写交易所 | **唯一**被上游写成能发单的角色。在本仓库仍禁止静默发单；没有用户按工单号的批准，就不发送 |
| Trade Reviewer | 只读 | 复盘。不把「已复盘」写成「已发送」或「PR 已合并」 |

## 6. 禁止

对所有席位、对 Build、对这七个角色，一律有效：

- **密钥**：私钥、助记词、API secret、`.env` 的值、钱包文件、页面登录。不进仓库，不进 Build 对话，不进插件安装。
- **翻 live**：不改 PumpGrok `[live] enabled`，不设 `PUMPGROK_LIVE_ENABLE`，不写 live 确认记录，不启动 signer。
- **常设授权当批准**：standing mandate 不是批准。每一笔仍要用户按工单号批准。
- **静默发单**：不调用 `/exchange`，不下单、不撤单、不改杠杆。加载了 `hyperliquid-orders` 或 Execution Trader 提示，也不等于可以发送。
- **技术缺口**：交给本仓库 Cloud Agent（完整 URL https://github.com/OKX2025/DKJ），不交给交易发送。评分不等于放行。不碰密钥。例：`docs/manual-protect-ui-gap.md`（`BUILD-20261208-PROTECT-UI`，默认方案 B）。

本层脚本 `scripts/readonly_hl_spot_check.py` 只打公共 `https://api.hyperliquid.xyz/info`。

## 7. 交接

席位 bot 不自己启动 Build。交给 **多空界** 或 **首席**，由他们启动或回复。交接里要有工单号和结果。

```text
交给：多空界 / 首席
仓库（完整 URL）：https://github.com/OKX2025/DKJ
工单号：PAGE-…（没有就写「无工单」）
提出席位：
请 Build 做的事：
要用的大脑：先 desk-operating-model，再加上（技能或角色名）
期望结果：
结果：PR URL 或只读快照路径，以及检查状态
```

结果只写成：`PR 已打开，尚未合并`、`检查通过，尚未合并`、或 `检查写明已合并`。在第三种出现之前，不说「已合并」。

完整的允许范围和各席位表见 `docs/build-for-seats.md`。硬边界原文见 `docs/boundaries.md`（本文件不改那份边界）。

## 8. English summary

Hands and eyes are Grok Build (Cloud Agent) on https://github.com/OKX2025/DKJ: code and pull requests inside `desk-completion-layer/`. The brain is the HyperGrok community plugin `galleonlabs/hypergrok-trading-desk@v1.10.2` (not an xAI marketplace plugin): seventeen skills and seven role prompts. Load `desk-operating-model` first.

On 2026-12-08 this Build VM installed Grok CLI 1.0.106 and then `grok plugin install galleonlabs/hypergrok-trading-desk@v1.10.2 --trust`. Exit 0. Stdout: `Installed 1 plugin(s) from galleonlabs/hypergrok-trading-desk@v1.10.2: hypergrok`. Checkout is tag `v1.10.2` (`e9f32dd8ea58749780257cb688b5765762ff61e7`), 17 skill directories and 7 agent files, under `~/.grok/`, not in this repo. A new VM does not inherit it.

Bot seats already have shared `desk-*` skills. Build must not contradict the seat charter or per-ticket human approval. Forbidden: secrets, live flips, treating a standing mandate as approval, and silent order sends. Technical gaps escalate to Cloud Agent on this repo; a score is not clearance. Seats ask 多空界 or 首席 to launch or reply, with the ticket id and the outcome. Do not say a PR is merged until checks say so.
