# QONE 只读盯盘（跑路监控）

基线 2026-12-11 15:59 Asia/Shanghai。只报警，不平仓，不新开仓，不向用户要签名。

## 15:59 快照
- 账户 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658
- QONE token 401，盘口 @284，total 1800.9089756，hold 0，entryNtl 10.02699568
- 买入 2026-12-11 02:19:16 +08，oid 631637524261 filled，Buy @284 1802.12 @ 0.005564
- L2 @284 best bid 0.005385 × 9075.1，best ask 0.005401，mid 0.005393
- mid 名义 ≈ 9.712 USDC，相对成本浮亏 ≈ −3.14%
- ±1% 深度：买 ≈ 195.76 USDC，卖 ≈ 222.64 USDC；±5% 买 ≈ 1314 USDC
- frontendOpenOrders = 0（无保护）
- perp 仓空
- USDC 9.75580049；HYPE 0.005 粉尘
- 15m：12:00 附近 0.00542，15:45 收 0.005387，缓跌，非急跌
- day pnl ≈ −0.3465，账户值 20.096626 → 19.750106，约 −1.72%，未到 −5%
- tokenDetails：deployer 0xb2a1dc0db510e268b645387e852061ce22e2e7aa，futureEmissions 0，totalSupply = circulatingSupply ≈ 1006904798.58，genesis blacklist 空
- 页脚：wheel.log 与 dashboard-state.json mtime 2026-12-10 22:48，8787 未监听（已知过旧，不单独当新恶意）

## 报警线（首席 15:57）
- mid 跌破 0.005369，或相对成本浮亏到 −5%（约价 0.005289）→ 结构化报警给首席和离场
- 流动性抽走、权限/供应异常、急跌 → 同样报警
- 无保护是已知基线，不单独重复催

## 判定
Watch。阈值未破。无抽流动性迹象。无新红旗。
