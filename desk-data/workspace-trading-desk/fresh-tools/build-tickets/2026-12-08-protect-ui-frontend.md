# BUILD-20261208-PROTECT-UI-A — zdjy 手动 reduce 保护 / 减仓前端入口

- 充实：构建席 2026-12-08 14:45（Asia/Shanghai）；工具席原草案见 `_drafts-tools-1434/2026-12-08-protect-ui-frontend.md`
- 页面：https://zdjy.grok.me/（Grok project `01a23b49-f929-7430-b106-d83df9a7f05d`）
- 前置文档：BUILD-20261208-PROTECT-UI 缺口说明 `desk-completion-layer/docs/zdjy-manual-protect-gap.md`（已合 main，**未上页**）

## 判定：BLOCKER

- 缺前端源：DKJ 和本机都没有 zdjy 页面工程；线上 bundle 没有 source map。
- 缺书面允改 zdjy UI。
- 缺 Grok project 发布权：就算改好了，也没人能从 Build 侧发到域名。
- 页面现状（多空界 computerUse + 静态副本）：持仓行没有止盈 / 止损 / Protect / TP-SL / 工单号入口；bundle 里「止损 / 止盈」只出现在页面自动引擎的日志文案里（例如「现货止损，交给执行」「止损 0.6%，交给执行」），没有手动入口。

## 闭环设计（有源以后照这个做）

1. **入口**：持仓行或 Guard / 离场面板加「手动保护 / 减仓」，和自动 IOC 引擎在视觉和逻辑上分开。
2. **字段**：标的（写清现货编号）、可卖数量（只读）、数量、触发价 / 限价、**reduce-only 默认开且不可关**（现货卖出时等价于「不超过可卖」）。
3. **工单号闸**：提交前必须填 `PAGE-HL-YYYYMMDD-NNN` 工单号，并勾选「用户已按工单号批准」；缺任何一项，提交按钮禁用。
4. **回执**：时间、oid、成交量价、余仓、`frontendOpenOrders` 摘要，字段对齐 `briefs/page-ticket-template.md`。
5. **不做**：私钥表单、加仓快捷、无确认的市价清仓、Build 代调 `/exchange`。

## 用户最小开闸清单

- [ ] 前端源位置（Grok 项目导出 / 连 GitHub，或另仓 URL）
- [ ] Grok project `01a23b49-…` 的发布权归属
- [ ] 书面允改 zdjy UI：`授权 Build 实施 BUILD-20261208-PROTECT-UI-A（手动 reduce 保护/减仓入口），先看预览再决定发布。不给私钥，不下单。`

## CloudAgent 正文（前置满足后再交多空界 / 首席 launch；现在不要 launch）

```
工单 BUILD-20261208-PROTECT-UI-A
仓库：<用户提供的 zdjy 前端源仓 URL>
目标：在仓位页/Guard/离场面板加「手动保护 / 减仓」入口。
要求：
1. 与自动 IOC 引擎分开的入口；字段：标的、可卖(只读)、数量、触发/限价、reduce-only 默认开不可关。
2. 提交前必填 PAGE-HL-YYYYMMDD-NNN 工单号 + 「用户已按工单号批准」勾选；缺则禁用提交。
3. 回执区：时间、oid、量价、余仓、frontendOpenOrders 摘要。
4. 开 PR，附构建产物或截图证明控件存在。
禁止：读取/写入任何私钥或助记词；调用 Hyperliquid /exchange 或任何下单接口；加仓快捷；无确认市价清仓；发布到生产。
报告：改了哪些文件、验收逐条 PASS/FAIL、哪些仍需用户发布。
```

## 保护执行线

HXMR 保护仍等用户 **HL Connect / app.hyperliquid.xyz**。本票不改这条线。

## 用户开闸（2026-12-08 15:21）
- [x] 3. 书面允改 zdjy UI（预览后另批发布）
- [ ] 1. project 发布权
- [ ] 2. 前端源

## 开闸（2026-12-08 15:22 Asia/Shanghai）
- ③ 书面允改 UI：**已开**（先预览再发布；发布另批）
- ①② 仍缺 → **仍 BLOCKER**；有前端源后再拟 CloudAgent
