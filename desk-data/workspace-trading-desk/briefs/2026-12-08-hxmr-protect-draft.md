# HXMR 保护 / 分批减仓草案（预案 · 勿执行）

- as-of: 2026-12-08 ~14:03 Asia/Shanghai（主网只读刷新）
- seat: EXIT（离场）
- status: **DRAFT ONLY** — 未获多空界侧用户书面「允许页面挂保护/减仓」前禁止页面操作
- account: `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658`
- keys: 本机无 API 私钥；Bot 不代签、不点页面、不发单

## 只读快照

| 项 | 值 |
|----|----|
| HXMR qty | 0.030477601 |
| entryNtl | 10.05768609 |
| pair | spot `@1193` HXMR/USDC |
| book | bid ≈331.51 / ask ≈332.62 |
| notional | ≈10.10 USDC |
| open orders | 0 |
| UXPL | 粉尘 0.077105（非焦点） |
| USDC | ≈9.977 |

## 闸门

1. 首席闸：须在多空界侧收到用户书面确认「允许页面挂保护/减仓」后，页面队才可执行。
2. 常设：protective reduce-only；无新批准不加仓。
3. 执行面：仅 https://zdjy.grok.me/ 已登录会话或经批准的 Execution Trader；离场席不持钥。

## 可执行步骤（确认后）

1. 打开页面 HL 现货 HXMR/USDC（`@1193`），核对可卖余额 ≈0.03048、挂单为空、页脚在线。
2. **优先保护**：对全部可卖余额挂卖出保护（触发/止损卖，或略低于 bid 的减仓限价卖）；语义 reduce/减仓，不开新仓。
3. **若页面无 TP/SL**：限价分批卖出  
   - 第 1 笔 ≈0.01015（约 1/3）@≈331  
   - 第 2 笔 ≈0.01015 @市价附近  
   - 余量一次出清  
   簿薄时单笔再拆小。
4. **流动性骤降 / 异常**：改为小笔吃单减仓至清仓，所得留 USDC。
5. 每笔成交或拒单回执交台账；完成后由跑路监控确认 `frontendOpenOrders` 与余额。

## 明确不做

- 不代发、不持钥、不点页面（本草案阶段）
- 不加仓、不开 perp、不处理 UXPL 粉尘除非另有工单

## 证据

- `/workspace/trading-desk/night-review/2026-12-08-exit-readonly-1257.md`
- 台账 seq 156（13:34 UXPL 卖出 / HXMR 换仓）
