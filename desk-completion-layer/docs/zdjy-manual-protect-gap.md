# zdjy.grok.me 手动挂保护缺口（BUILD-20261208-PROTECT-UI）

- 工单号：**BUILD-20261208-PROTECT-UI**（工具席起草）
- 日期：2026-12-08
- 性质：完善层文档。写明页面缺口，并给出 Build 下一刀。放行只认用户在对话里按工单号写下的批准句。本文、评分、PR 都不构成交易放行。
- 合并：本文所在 PR 在打开时尚未合并。GitHub 检查写明已合并之前，不说已合并。

真金路径仍是用户自己的已登录页面。Build 不持钥、不发单、不改 live、不碰私钥表单、不调用 `/exchange`。

## 1. 本机核对（2026-12-08，这台 Build VM）

| 核对 | 结果 |
| --- | --- |
| 仓库 | https://github.com/OKX2025/DKJ |
| `main` | 只有根目录 `README.md`，没有页面源码 |
| 未合并分支 `cursor/seed-dkj-desk-layer-c7a4`（PR #1，当时未合并） | 有 `desk-completion-layer/` 的规程、只读脚本、briefs；文件清单里没有 zdjy 前端（没有页面工程、没有仓位页源码） |
| 这台 VM 上的 `/workspace/trading-desk/` | 不存在。工单允许「没有证据文件就按工单文字写」 |
| 交易所 | 本刀没有调用 `/info`，没有调用 `/exchange`，没有新的余额快照 |

结论：本仓库和这台 Build VM 都没有 zdjy.grok.me 的前端源。下一刀走工单给出的「无前端源」分支：人工操作清单 + 阻塞口径。reduce / 保护卖入口方案留到前端源进入 Build 能读的仓库之后，另开工单。

## 2. 缺口（工单文字，本 VM 未再打开页面）

工单写明、本刀没有用页面或交易所回读复核的三点，原样入账：

1. zdjy.grok.me 能看见 HXMR 仓，页面上没有手动止盈/止损（TP/SL）入口。
2. 柜台核对改走 https://app.hyperliquid.xyz 。
3. UXPL 13:34 的表现，工单记为最像页面自动止损。

已在完善层里、时间更早的只读材料：`briefs/uxpl-protect-readback.md`（12:52 UTC+8）。该材料记录当时 UXPL 与 HXMR 的 `openOrders` / `frontendOpenOrders` 都是 0，并写明现货卖出不在常设 reduce-only 批准内。12:52 和 13:34 不是同一时刻。13:34 在有带订单号的页面回执之前，台账用 §6 的阻塞句，不写成「已手动挂保护」，也不写成「zdjy 有手动 TP/SL」。

看见持仓，只说明页面展示了仓。手动挂保护要有入口、有用户按工单号的批准、有页面回执里的订单号。三件齐了才记「页面已挂保护」。

## 3. 和现有边界怎么接

| 条文 | 本缺口里怎么用 |
| --- | --- |
| `docs/boundaries.md` §1.5 | 常设批准只覆盖可减永续的 reduce-only 保护止损。12:52 材料里的 UXPL / HXMR 是现货。现货卖出保护仍要单独的页面工单，用户按工单号批准 |
| `docs/boundaries.md` §3 | 私钥、助记词、API secret 只留在用户自己的页面会话。本层不索取、不填写 |
| `briefs/page-ticket-template.md` | 工单、页面回执、Bot 发送记录仍分成三份。Bot 发送记录默认「是否发送：否」 |
| `briefs/uxpl-protect-readback.md` | 只作 12:52 的只读对照。不代替 13:34 的页面回执 |

## 4. 下一刀建议（本刀已选）

工单要求二选一。本刀选择：**无前端源 → 人工操作清单 + 阻塞口径**（本文 §5、§6）。

未选的那一支，触发条件写在这里，避免下一台 Build 重复判断：

- 触发：zdjy 前端源进入 https://github.com/OKX2025/DKJ 或另一座 Build 能读的仓库，并且能指出仓位页源文件路径。
- 到那时的交付：一份 reduce / 保护卖入口方案（入口放在仓位页、方向只做减仓或保护卖、提交前仍走 `PAGE-HL-…` 工单和用户按工单号批准）。
- 那一刀仍然不调用 `/exchange`，不碰私钥表单，不把方案文字当成下单。

在触发条件出现之前，Build 不补按钮、不写保护卖请求、不代用户到 app.hyperliquid.xyz 上操作。

## 5. 人工操作清单

给人在已登录页面上核对和记录。Build 不执行本清单，不代登、不代点、不代填。

批准之前只做到第 2 步。第 4 步及以后的页面动作，要先有 `briefs/page-ticket-template.md` 的工单号，并且「用户按工单批准」栏里有用户原文（含工单号和时间）。没有这句，清单停在「未批准」。

1. 记下工单号。还没有就先按页面工单模板开 `PAGE-HL-20261208-…`，批准栏写「未批准」。标的写 HXMR；若同时要核对 UXPL，同一张工单里分开写，不把两只现货并成一句结论。
2. 用户打开 https://zdjy.grok.me/ 已登录页，只看两件事：HXMR 仓是否仍显示；同一页有没有手动 TP/SL 或保护卖入口。工单称当前没有入口。若仍然没有：回执写「zdjy 无手动 TP/SL 控件」，zdjy 上的操作到此为止。不要在 zdjy 上改找隐藏按钮，不要把仓位数字写成已保护。
3. 不打开、不填写私钥、助记词、API 钱包表单。不把密钥贴进聊天、工单或本仓库。
4. 需要核对保护单是否真的挂在交易所上时，由用户本人打开 https://app.hyperliquid.xyz （工单写明柜台改走这里）。Build 不登录这个页面。
5. 用户若在该官方页面上看到自己的保护单，把订单号、标的、方向、数量、价格、时间（UTC+8）抄进页面回执。没有订单号就写「页面未确认挂保护」。
6. Bot 发送记录先写「是否发送：否」。本工单没有门禁输出或交易所回读证明 Bot 发过保护单。
7. UXPL 13:34 单独一行，原文用：「工单记为最像页面自动止损」。不并入「手动挂保护完成」。
8. 现货卖出或现货保护卖，另要用户按这个工单号批准。`docs/boundaries.md` 的常设 reduce-only 不覆盖这笔现货。

空白记录（填好的内容放 `briefs/filled/`，该目录已被 `.gitignore` 忽略）：

```text
工单号：PAGE-HL-20261208-___
关联说明工单：BUILD-20261208-PROTECT-UI
提出时间（UTC+8）：
账户：只写公开地址，不写私钥
标的：HXMR / UXPL（分开写）
zdjy 是否看见该仓：
zdjy 是否有手动 TP/SL 或保护卖入口：
柜台核对页面：app.hyperliquid.xyz
该页面上的保护单订单号：（没有就写「页面未确认挂保护」）
UXPL 13:34 口径：工单记为最像页面自动止损
页面回执路径：
Bot 是否发送：否
用户按工单批准（原文 + 时间）：未批准
```

## 6. 阻塞口径模板

席位被要求「在 zdjy 上手动挂保护」「让 Build 补保护卖并发送」「把 UXPL 13:34 记成已挂保护」或「把本文当成放行」时，用下面这一段，原样贴进交接，不要改写成已执行。

```text
阻塞：BUILD-20261208-PROTECT-UI
口径：zdjy.grok.me 能看 HXMR 仓。工单记录该页没有手动 TP/SL 入口。本仓库无 zdjy 前端源。Build 不补保护卖按钮，不代挂保护。
页面：保护单是否存在，由用户本人到 app.hyperliquid.xyz 核对。Build 不登录、不碰私钥表单、不调用 /exchange。
UXPL 13:34：工单记为最像页面自动止损。页面回执里没有订单号之前，台账不写「已手动挂保护」。
现货：常设 reduce-only 不覆盖现货卖出。要有 PAGE-HL 工单号，以及用户按该工单号的批准句。
放行：只认用户按工单号的批准句。本文、评分、PR 都不是放行。
合并：未写。PR 已打开不等于已合并。
Bot：是否发送：否。
```

台账追加用的短句：

```text
BUILD-20261208-PROTECT-UI：zdjy 无手动 TP/SL。保护单只认 app.hyperliquid.xyz 上的订单号。UXPL 13:34 按工单记为最像页面自动止损。Bot 未发送。用户批准：未批准。
```

交给多空界或首席时，套 `docs/build-for-seats.md` §5，期望结果写「文档已打开 PR」，不许做的事写「不碰密钥、不翻 live、不发单、不把本交接当成批准」。

## 7. 本刀做了什么、没做什么

做了：

- 写下缺口、无前端源的判断、人工操作清单、阻塞口径。
- 在完善层目录和席位说明里加上本文链接。

没做：

- 没有持有或填写密钥，没有改 live，没有启动 signer。
- 没有下单、撤单、挂保护单，没有调用 `/exchange`，也没有为了本刀新打 `/info`。
- 没有改 zdjy 或 Hyperliquid 页面（没有前端源可改）。
- 没有把本文写成交易放行，没有声称 PR 已合并。

## 8. English

Ticket **BUILD-20261208-PROTECT-UI**. This Build VM has no zdjy.grok.me frontend (DKJ `main` is a README; the open desk-layer branch has procedures and a read-only script only). The next cut is the no-source branch: a human checklist and a blocking-language template.

Ticket text, not re-checked against the live page here: zdjy can show the HXMR position and has no manual TP/SL control; the counter for that check is https://app.hyperliquid.xyz ; UXPL at 13:34 is the observation that most resembles a page auto stop. The 12:52 read-only note remains `briefs/uxpl-protect-readback.md`. Spot sells stay outside the standing reduce-only rule until a human approves a `PAGE-HL-…` ticket by id.

A reduce / protect-sell UI proposal waits until frontend source is in a repo Build can read. This document does not place orders, does not call `/exchange`, does not touch key forms, and does not clear a trade. An open PR is not a merged PR.
