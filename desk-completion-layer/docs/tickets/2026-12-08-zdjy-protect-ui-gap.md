# 工单 BUILD-20261208-PROTECT-UI：zdjy 无手动保护 / 减仓入口

- 工单号：`BUILD-20261208-PROTECT-UI`
- 日期：2026-12-08
- 席位：构建（Build）。技术缺口升级到本仓库的 Cloud Agent：https://github.com/OKX2025/DKJ
- 页面：https://zdjy.grok.me/
- 正本说明：[`docs/manual-protect-ui-gap.md`](../manual-protect-ui-gap.md)（环心确认，**当前默认方案 B**）
- 本文件只记问题和验收。不改生产页，不下单，不持钥，不调用 `/exchange`，不把评分写成放行。

## 1. 问题

https://zdjy.grok.me/ 能显示已开的现货仓（观察时仓位为 HXMR），但没有给操作员用的手动保护、reduce、卖出控件。已看到的可点控件只有两个 Logout。页面上另有私钥粘贴表单，**任何席位都不得使用、不得填写、不得把粘贴结果写入仓库或对话**。

协议侧可以有 `openOrders` / `trigger`，页面自动路径是 IOC。自动引擎不能代替「用户已按工单号批准的保护单」。没有手动入口时，不得写「Bot 已挂保护」或「页面队已挂保护」。

保护卖单的人工绕路是 https://app.hyperliquid.xyz 。该站在钱包 Connect 完成前同样下不了保护单。Connect 与下单都不由 Build 代做。

## 2. 证据路径

下列路径是柜台盒子上的记录。本仓库不复制其正文，也不复制截图。

| 证据 | 路径或名称 |
| --- | --- |
| HXMR 保护草案 | `/workspace/trading-desk/briefs/2026-12-08-hxmr-protect-draft.md` |
| computerUse 截图 | 文件名 **02**、**03**（2026-12-08 约 14:07 Asia/Shanghai）。页面可见 HXMR 仓；可点控件为两个 Logout；存在私钥粘贴表单 |
| 夜班 | night-review：`orders=0`（挂单为空，有仓无保护单） |
| 正本里的其余只读证据 | 见 `docs/manual-protect-ui-gap.md` §2（工具工单、`frontendOpenOrders=[]`、离场草案、`night-review/zdjy-routes.js`） |

本机构建 VM 读不到 `/workspace` 与 `/home/box`。上表按交接原文登录，没有在本 PR 里重抓页面，也没有打开私钥表单。

## 3. 当前做法（方案 B）

无前端源书面允改之前，默认方案 B：本层只入库文档和人工清单，生产 zdjy 不改。执行面写明「zdjy 若无控件 → app.hyperliquid.xyz」。回执强制使用 `briefs/page-ticket-template.md`，并标注：

> `BLOCKER: no-manual-protect-ui`

方案 A（在 zdjy 补 reduce-only 手动入口）要等用户书面允许改 UI，另开前端票。本 PR 不改生产页。

## 4. 未来 UI 的验收（方案 A，现在不做）

有前端源并且书面允改之后，操作员入口要同时满足：

1. **reduce-only 卖出保护**：持仓行或 Guard / 离场面板上有与自动 IOC 分开的「手动保护 / 减仓」。可卖余额只读回填；数量默认可卖全额、可以改小；类型为触发止损卖或减仓限价卖。reduce-only / 不开新仓默认开，不能把同一按钮改成加仓。
2. **分批退出**：同一入口可以按工单把卖出数量改成可卖余额的一部分，而不是只有「全平」。
3. **不粘贴密钥**：没有私钥、助记词或 API secret 输入，没有密钥导出。Logout 不算保护控件。
4. **工单闸**：提交前要有工单号，并勾选「用户已按工单批准」。缺一则按钮不可用。页面闸不代替对话里按工单号的批准。评分、LEAD、extraAgents 都不是放行。
5. **回执**：成功或拒单写入页面日志，字段对齐 `briefs/page-ticket-template.md` §3。没有交易所 oid 或非空 `frontendOpenOrders` 时，不得声称已挂保护。

本地干跑只核对预期 DOM 标记，见 `scripts/protect_ui_dom_checklist.py`。该脚本不联网，不调用 `/exchange`。

## 5. 升级

技术缺口交给本仓库 Cloud Agent，完整 URL：https://github.com/OKX2025/DKJ 。评分不等于放行。不碰密钥。PR 在 GitHub 检查写明已合并之前，不说已落地、不说已合并。结果回多空界和工具席。
