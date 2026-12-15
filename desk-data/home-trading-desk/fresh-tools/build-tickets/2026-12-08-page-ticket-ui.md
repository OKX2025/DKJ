# BUILD-20261208-TICKET-UI — 页面工单号闸与回执面

- 充实：构建席 2026-12-08 14:45（Asia/Shanghai）；工具席原草案见 `_drafts-tools-1434/2026-12-08-page-ticket-ui.md`
- 仓内依据：`desk-completion-layer/briefs/page-ticket-template.md`（已合 main；本机副本与 main 一致）

## 判定：BLOCKER（页面）

- 线上 bundle `zdjy-routes.js` 里「工单」和 `ticket` 都是 0 次：页面没有按工单号展示或归档的地方。
- 缺前端源、缺书面允改 UI、缺 Grok project 发布权（同 DEPLOY）。

## 可先做的部分（DKJ 文档，不改页面）

把页面版工单 / 回执面的**字段规格**写成 DKJ 文档 `desk-completion-layer/docs/ticket-ui-spec.md`，内容来自 `page-ticket-template.md`：

1. 工单区：工单号 `PAGE-<场所>-<YYYYMMDD>-<NNN>`、场所（HL / pump / fomo）、标的、方向、规模、止损。
2. 风控 / 质疑结论：CLEAR / CONDITIONAL / KILL；VETO / HOLD / NO_VETO（只读或粘贴）。
3. 回执区：时间、成交、tx / oid、台账归档勾选。
4. 与 PROTECT-UI-A 共用回执字段。

这份规格**不是**上页。等前端源到位，直接作为 PROTECT-UI-A / TICKET-UI 前端刀的输入。

## 验收（页面）

1. 页面能录入 / 展示工单号、场所、标的、方向、规模、止损。
2. 风控 / 质疑结论字段可见。
3. 回执区有时间、成交、tx / oid、台账归档勾选。
4. 发布后用资源哈希对照 + 页面截图证明；文档合仓 ≠ 本票完成。

## 用户最小开闸清单

- [ ] 前端源位置
- [ ] Grok project 发布权归属
- [ ] 书面允改 UI：`授权 Build 实施 BUILD-20261208-TICKET-UI（页面工单/回执面），先看预览再决定发布。不给私钥，不下单。`

## CloudAgent 正文（前置满足后交多空界 / 首席 launch）

```
工单 BUILD-20261208-TICKET-UI
仓库：<zdjy 前端源仓 URL>；规格：desk-completion-layer/briefs/page-ticket-template.md
目标：页面加工单号录入/展示区与执行回执区。
验收：工单号 PAGE-<场所>-<YYYYMMDD>-<NNN>、场所、标的、方向、规模、止损可录入/展示；
      风控/质疑结论字段只读；回执区含时间、成交、tx/oid、台账归档勾选。
禁止：私钥、助记词；任何下单/撤单接口；发布到生产。
```

## 开闸（2026-12-08 15:22 Asia/Shanghai）
- ③ 书面允改 UI：**已开**（先预览再发布；发布另批）
- ①② 仍缺 → **仍 BLOCKER**；有前端源后再拟 CloudAgent
