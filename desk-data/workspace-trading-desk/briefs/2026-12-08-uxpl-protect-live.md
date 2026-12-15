# 现货保护落地回执（离场 · 不代签）

- as-of: 2026-12-08 15:53 Asia/Shanghai
- account: `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658`
- source: live POST api.hyperliquid.xyz/info
- bot exchange: **blocked**（本机无 API 私钥）

## 实盘快照

| 资产 | qty | entryNtl | 可成交簿 | 名义≈ |
|------|-----|----------|----------|-------|
| UXPL | 378.122888 | 10.016 | @210 bid≈0.02647 | **≈10.01 USDC** |
| BASED | 0.042296 | 0.0016 | @305 bid≈0.03718 | ≈0.0016（粉尘） |
| HXMR | 0.000007601 | 0.0025 | @1193 | 粉尘 |
| USDC | 9.892 | — | — | — |
| perp | 0 | — | — | accountValue 0 |
| open orders | **0** | — | — | 无保护 |

说明：首席 14:17 后 HXMR 保护目标已失效属实；当前主敞口是 **UXPL 现货 ≈10 USDC**，不是 BASED≈$10。BASED 三选一作废后，焦点改为 UXPL reduce 保护。

## 落地状态

- 离场：**未能**在 Bot exchange / 本机挂单（无钥）。
- zdjy：此前确认无手动保护 UI。
- 待首席在 **app.hyperliquid.xyz**（已 Connect）对 UXPL 挂 reduce 卖出保护或分批减仓。

## 页面可执行步骤（首席）

1. Connect 账户 `0x52C15…d658`，现货 UXPL/USDC `@210`。
2. 优先：全部可卖余额卖出保护（触发/止损或减仓限价）。
3. 无 TP/SL：约 1/3 → 1/3 → 余量限价卖 @≈0.0264。
4. 流动性异常：小笔吃单减至清仓，所得留 USDC。
5. 不加仓；回执交台账。

## 证据文件

- `night-review/hl-spot-1553-*.json`
- `night-review/hl-oo-1553-*.json`
