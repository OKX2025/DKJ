# 合约把关确认 — UXPL+HXMR — 2026-12-08 13:00 Asia/Shanghai（修订）

对照：`/workspace/trading-desk/night-review/2026-12-08-exit-readonly-1257.md`、`2026-12-08-1257-dual-position.json`、`hl-*-1257.json`；本席二次 `/info`（约 12:57–12:59 Asia/Shanghai）。  
账户：`0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658`（mainnet）。  
本席不下单。

## 1. 仓位与保护：与离场一致

| 项 | 读数 | 判定 |
| --- | --- | --- |
| userAbstraction | `unifiedAccount` | 不可按旧式现货/合约分拆假设 |
| clearinghouseState（主 dex + 已查 HIP-3） | accountValue 0，assetPositions [] | **无合约仓** |
| frontendOpenOrders | `[]`；historicalOrders 无 Stop/Take | **无交易所保护单** |
| spot UXPL (@210) | 385.277105，entryNtl ≈10.14，hold 0 | 现货；约 12:44:43 买入 → 60m 无保护约 **13:44** 到期 |
| spot HXMR (@1193) | 0.0304183039，entryNtl ≈10.01，hold 0 | 现货；约 12:51:04 买入 → 60m 无保护约 **13:51** 到期 |
| 页面「Long 3x」 | 不在 clearinghouseState | **以 /info 为准：现货，非杠杆合约** |

同意离场：按现货处理；页面挂 reduce 卖出；机器人不签名。

## 2. 日损线（-10% start-of-day equity）— 修订

- **risk-limits v2 字面口径**：`accountValue` from clearinghouseState = 0 → 合约日损线 **不适用 / 无合约敞口**。
- **统一账户补充（portfolio `day`，需 Risk 确认是否可作日损基准）**，抓取约 12:59 Asia/Shanghai：
  - 近北京 0 点附近权益约 **20.9** → −10% 线约 **18.81**；当时权益约 **20.65** → 距线约 **1.84 USDC（约 8.8%）**，**未触线**。
  - 若用 UTC 日界：日初约 21.19，线约 19.07，距线约 1.58。
  - 滚动 24h：pnl 约 −5.6%。
- 在 Risk 书面确认前：**合规口径仍写「clearinghouse accountValue 不可用」**；**操作提示**可并列 portfolio 估算「未触 −10%」。

## 3. 无保护是否违规

- 无挂单、无触发单 → **违规 / 超限**；**不允许「继续无保护持有」作合规态**。
- 60m 时钟：UXPL ~13:44、HXMR ~13:51（Asia/Shanghai）；到期后仍无保护应升级为阻塞上报环心/Guard。
- 常设批准仅 reduce-only 保护止损；现货页挂单机制由 Execution/页面确认。本席不代挂。

## 4. 页面 reduce 保护要点（修订流动性表述）

1. 确认页面账户即上址；仓别 **spot**，不是 perp 3x。
2. UXPL / HXMR 各挂覆盖**全部可售余额**的保护性卖出。
3. **流动性分歧（相对夜班草案）**：二次 `spotMetaAndAssetCtxs` 显示 HXMR/USDC (@1193) **dayNtlVlm ≈ 570.6 万**，UXPL/USDC (@210) ≈ 9.07 万。夜班写 HXMR「dayNtlVlm ~950、簿薄」**不成立**。未拉 l2Book，**深度仍未核实**；减仓节奏勿仅凭「HXMR 更薄」。估值用 @210 / @1193，勿用错误指数价。
4. 若无法挂保护：仍可分批减仓；所得留 USDC；不加仓。
5. 收据交台账；不发送订单。

## 5. 合约开仓门槛

- 无合约仓；BTC/SOL 日线门槛与现货保护并行。
- 本次确认 **不**构成新开仓 CLEAR/PASS。

## 6. 分歧清单

1. **HXMR 成交额 /「簿薄」**：与夜班 exit-readonly 不一致；以二次 meta 的 dayNtlVlm 为准，并注明未核 l2Book。
2. **日损距离**：初稿写 unavailable；修订为「字面 accountValue=0 不可用 + portfolio 估算未触线（待 Risk 确认口径）」。
3. 其余（现货、空合约、无保护违规、页面保护）**无分歧**。
