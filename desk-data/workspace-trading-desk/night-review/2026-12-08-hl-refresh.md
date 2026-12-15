# Night Review — HL 主账户只读刷新（首席路由）

- 快照时间：2026-12-08 12:57:52–12:57:57 Asia/Shanghai（clearinghouseState.time = 12:57:52 CST；portfolio 末点 12:57:57 CST）
- 账户：0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658（mainnet，POST /info 只读，未做任何 exchange 写操作，未读取密钥）
- userAbstraction：**unifiedAccount** → 持仓以 spotClearinghouseState 为准

## 结论
API 实数：UXPL、HXMR 均为**现货**持仓（无 perp 仓），两仓**均无保护单**（frontendOpenOrders / openOrders 均为空，spot hold 全为 0）；portfolio「day」窗口 pnl **-1.243 USDC / -5.68%**，未触 -10% 日损线，距线约 0.945 USDC（4.32 个百分点）。

## 持仓
| 币种 | 类型 | 数量 | hold | entryNtl (USDC) | markPx | 按标记估值 (USDC) | 浮盈亏 |
|---|---|---|---|---|---|---|---|
| UXPL | 现货 @210 | 385.277105 | 0 | 10.1415 | 0.026317 | 10.1393 | -0.0022 |
| HXMR | 现货 @1193 | 0.0304183039 | 0 | 10.0134 | 331.78 | 10.0922 | +0.0788 |
| USDC | 现货 | 0.11316392 | 0 | 0 | 1 | 0.1132 | — |
| HYPE | 现货 | 0.005 | 0 | 0.3367 | 59.138 | 0.2957 | -0.0410 |
| TREAD/UMON | 现货粉尘 | — | 0 | — | — | ≈0.0069 | — |

- 标记合计 ≈ 20.647；portfolio 末点账户净值 20.63961。
- perp：主 clearinghouseState accountValue 0.0、assetPositions 0；10 个 HIP-3 builder perp dex（xyz flx vntl hyna km abcd cash para mkts io）全部 positions 0 / orders 0 / accountValue 0。
- 页面所称「UXPL+HXMR Long 3x」：API 上没有任何 perp 仓，只有现货；现货无杠杆。页面「3x」与 API 不一致，只能说明页面显示口径不同，API 侧无法证实杠杆。

## 保护单
- frontendOpenOrders：[]；openOrders：[]；全部 spot 余额 hold=0。
- historicalOrders（1900 条，12-05 02:04 → 12-08 12:51 CST）中 **trigger / reduce-only 订单 0 条**。
- → UXPL：无保护；HXMR：无保护。

## 自 11:56 首轮体检以来的成交
- 12:24:21 UXPL 卖出 386.3 @0.026008（closedPnl -0.1520）
- 12:44:43 UXPL 买入 385.5 @0.026305
- 12:51:04 HXMR 买入 0.03043 @328.97（此后 HXMR 从粉尘 0.0000087528 变为 0.0304183039）
- USDC 从 10.2242 降到 0.1132（资金转入 HXMR 现货）
- 24h 非资金费账本更新：0

## 当日盈亏
- portfolio「day」窗口：起点 12-07 12:20:00 CST 净值 21.882632 → 12-08 12:57:57 CST 20.63961；pnl **-1.243022 USDC = -5.68%**
- -10% 日损线对应 pnl ≈ -2.188 USDC；剩余空间 ≈ **0.945 USDC / 4.32 个百分点**（未触发）
- 窗口内成交 36 笔：closedPnl 合计 -0.9664；买入手续费多以代币扣收（如 UXPL），USDC 计手续费仅 0.1084
- 对比首轮（窗口起点 12-07 10:00）：-6.92%。差异来自滚动 24h 窗口前移

## 其他异常
- 重复被拒订单：historicalOrders 共 1742 条拒单（insufficientSpotBalanceRejected 640、minTradeNtlRejected 557、iocCancelRejected 545）。近 2 小时：UANSEM/USDC 买入 IOC iocCancelRejected 205 次（11:42–12:25），DRV/USDC、HYPE/USDT0 卖出 insufficientSpotBalanceRejected 45 次（账户并无 DRV/USDT0），HXMR 买入 minTradeNtlRejected 4 次（12:50）。最后一条拒单 12:50:51。疑似页面/自动逻辑在反复重试。
- extraAgents：交易所侧仍 3 个已授权 API 钱包（dkj-115c94 0x341ca2…124b 有效至 2027-05-11；dkj-379a08 0x379a08…eb6e 至 2027-02-17；dkj-7105f2 0x7105f2…d370 至 2027-02-17），与 11:58 快照一致。desk.md 状态行仍写「No API wallet provisioned」，但 11:58 节已注明交易所侧有 3 个授权、本机未挂私钥 → 记录层面的不一致仍在。

## 证据（/workspace/trading-desk/night-review/）
- hl-clearinghouseState-20261208-1257.json
- hl-spotClearinghouseState-20261208-1257.json
- hl-frontendOpenOrders-20261208-1257.json
- hl-openOrders-20261208-1257.json
- hl-portfolio-20261208-1257.json
- hl-extraAgents-20261208-1257.json
- hl-userAbstraction-20261208-1257.json
- hl-userFillsByTime-20261208-1257.json（近 24h）
- hl-historicalOrders-20261208-1257.json
- hl-userNonFundingLedgerUpdates-20261208-1257.json
- hl-spotMetaAndAssetCtxs-20261208-1257.json（标记价）
- hl-perpDexs-20261208-1257.json、hl-hip3-states-20261208-1257.json（HIP-3 dex 逐个查询）
