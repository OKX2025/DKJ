# 手动挂保护 / 减仓 UI 缺口说明

- 工单：`BUILD-20261208-PROTECT-UI`
- 日期：2026-12-08 14:15 Asia/Shanghai
- 起草：构建（Build）
- 页面：https://zdjy.grok.me/
- 仓库落地目标：`OKX2025/DKJ` → `desk-completion-layer/docs/`
- 边界：不下单、不持钥、不碰私钥表单、不绕用户开闸；本文件是调研/方案，**不是**生产页改动，**不是**交易放行。
- **环心确认（2026-12-08）**：无前端源书面允改前，本工单**默认走方案 B**；方案 A 须用户书面允改 UI 后另开前端票。

## 1. 卡点一句话

看板能看见 HXMR（及此前 UXPL）现货仓与余额，但**没有可靠的「对指定现货余额手动挂 reduce 保护/减仓」控件**；保护工单若要立刻落地，团队只能改走 [app.hyperliquid.xyz](https://app.hyperliquid.xyz) 或指望页面自动引擎，柜台无法按工单号在 zdjy 上稳定挂保护。

## 2. 证据（只读）

| 证据 | 内容 |
| --- | --- |
| 多空界/工具工单 | `/home/box/trading-desk/fresh-tools/build-tickets/2026-12-08-zdjy-manual-protect-ui.md` |
| 夜班/只读 | 多次 `frontendOpenOrders=[]`，现货有仓无保护单 |
| 离场草案 | `briefs/hxmr-exit-plan-2026-12-08.md`、`briefs/2026-12-08-hxmr-protect-draft.md`：优先「对全部可卖挂卖出保护」；注明页面无 TP/SL 时改限价分批 |
| 静态前端副本 | `night-review/zdjy-routes.js`（2026-12-08 抓取） |

### 2.1 静态前端告诉了什么

从 `zdjy-routes.js` 可见：

1. **自动报单路径存在**：席位文案如 Desk Lead「登录后盯合约，行情一推就按单笔上限向 Hyperliquid 报 IOC」；另有现货席「价格从推送进来的同一时刻就可以报单」。
2. **SDK/协议层支持挂单与触发单**：`openOrders` / `frontendOpenOrders` / `historicalOrders`；订单 TIF 含 `Gtc` / `Ioc` / `Alo` / `FrontendMarket`；`trigger` 结构含 `isMarket`、`triggerPx`、`tpsl`。
3. **UI 文案有「止损 / 止盈 / 挂单 / 优先减仓」**，多出现在自动席位状态与合约逻辑（「止损只收紧」「只守止损和到点」「塔台熔断：停止新开仓，优先减仓」），**不是**面向操作员的「选币 → 填可卖数量 → 挂 reduce 保护卖」表单。
4. **私钥仍只在浏览器本机**（「正在用本机保存的私钥登录」「登录后自动保存在本机」）——任何补入口都**不得**新增密钥收集或导出。

结论：协议能力 ≠ 操作员可控入口。缺口在**人机控件与工单回执闭环**，不在「交易所能不能挂 reduce」。

## 3. 与自动引擎的关系

```
用户开闸 / 工单批准
        │
        ├─► 页面自动引擎（IOC / 席位策略）──► 可能成交或拒单（回执常不全）
        │
        ├─► 【缺口】zdjy 手动保护/减仓入口 ──► 本应：reduce 卖出保护 / 分批减仓限价
        │
        └─► 绕路 app.hyperliquid.xyz（当前实操）──► 可挂单，但不在页面队工单 UI 内
```

- 自动引擎适合扫描与限额内 IOC；**不适合**充当「用户已按工单号批准的保护单」的唯一执行面。
- 无手动入口时：**不得**声称「Bot / 页面队已挂保护」；只能写「待页面人工 / 待 HL 原生站 / 待自动引擎」。

## 4. Build 下一刀（二选一，只建议）

### 方案 A — 有前端源码权限时

在 zdjy（或同源前端仓）补操作员入口，验收建议：

1. 入口位置：持仓行或「Guard / 离场」相关面板，文案明确 **「手动保护 / 减仓」**（与自动 IOC 分开）。
2. 字段：标的（现货 pair / `@id`）、可卖余额只读回填、数量（默认全可卖、可改小）、类型（触发止损卖 **或** 减仓限价卖）、触发价/限价、**reduce-only / 不开新仓** 硬开关（默认开、不可关成加仓）。
3. 闸：提交前展示工单号输入框；无工单号或未勾选「用户已按工单批准」则禁用提交（页面本地闸，不替代对话批准）。
4. 回执：成功/拒单写入页面日志，字段对齐 `briefs/page-ticket-template.md` §3（时间、oid、成交量价、仍余仓、`frontendOpenOrders` 摘要）。
5. 禁：私钥输入、导出助记词、一键「全市场市价清仓」无确认、任何加仓快捷键挂在同一按钮上。

本 PR / 本完善层**不**擅自改生产页；A 仅在构建席拿到前端源与用户/环心书面「允许改 UI」后再开独立前端 PR。

### 方案 B — 无前端源（当前默认 · 环心已确认）

完善层只补文档与清单（可进 DKJ），页面生产不改：

1. **缺口说明**：即本文（入库 `desk-completion-layer/docs/manual-protect-ui-gap.md`）。
2. **页面队人工操作清单**：见下方 §5；与离场 `hxmr-exit-plan` 对齐，执行面写清「zdjy 若无控件 → HL 原生站」。
3. **回执字段**：强制用 `page-ticket-template.md`；阻塞级标注：

   > `BLOCKER: no-manual-protect-ui` — 无手动保护 UI = 保护工单只能走人工（zdjy 点击若有）/ HL 原生站 / 自动引擎；**不得**声称 Bot 已挂保护。

4. 只读验收：跑 `scripts/readonly_hl_spot_check.py <公开地址>`；确认 `openOrders` / `frontendOpenOrders`；不调用 `/exchange`。

## 5. 人工操作清单（方案 B 立即可用）

适用于已获用户按工单号批准、且首席/环心开闸后的**保护或减仓**（例：HXMR）。

1. 只读复核：`spotClearinghouseState` + `frontendOpenOrders`；记下可卖数量、是否已有保护单。
2. 打开执行面优先级：
   - 若 zdjy 该币种行出现明确手动卖出/TP-SL 控件 → 用 zdjy；
   - **否则** → https://app.hyperliquid.xyz （同一主账户会话）挂 **卖出** 保护或减仓限价；语义 reduce，不开新仓。
3. 参数：全可卖或工单规定分批；触发/限价按离场草案；不加仓。
4. 回执：工单号、执行面（zdjy / HL 原生）、时间、oid 或成交、余仓、再拉一次 `frontendOpenOrders` 路径。
5. 台账归档；跑路监控只读确认。Bot 不签名、不点页面。

## 6. 柜台工单如何升级

| 状态 | 谁做 | 产出 |
| --- | --- | --- |
| 发现无保护敞口 | 夜班 / 合约把关 / 离场 | 只读 brief + 保护草案 |
| 用户按工单批准 + 开闸 | 多空界 / 首席 | 书面批准原文 |
| 执行 | 页面队（人或已登录页） | 回执；阻塞则标 `no-manual-protect-ui` 并走 HL 原生站 |
| 技术补洞 | **构建** | CloudAgent → DKJ：本文 + 模板；有前端源再开 A |
| 声称「已挂保护」 | 仅当回执含交易所 oid / 非空 `frontendOpenOrders` 证据 | 否则禁止 |

## 7. 非目标（再强调）

- 不代用户登录 zdjy、不代点下单
- 不安装/分发私钥；不新增密钥表单
- 不把 standing mandate 写成可发送授权
- 不修改共享 `desk-*` 技能指针
- Build 产出 ≠ 交易放行；PR 未合并不得声称已落地

## 8. 建议验收（本工单）

- [ ] DKJ PR 含本文（或等价 docs）
- [ ] 写明 A/B 二选一与「当前默认 B」
- [ ] 指向 `page-ticket-template.md` 回执字段 + `BLOCKER: no-manual-protect-ui`
- [ ] 本地：`py_compile` 只读脚本；`git check-ignore` 覆盖 `.env` / wallet / seed；无 `/exchange` 调用
- [ ] 构建席跟进 PR；结果回 **多空界 + 工具**
