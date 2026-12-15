# Risk limits v2 - 2026-12-07 - set by user

Written as v1 on 2026-12-07, 19:16 Asia/Shanghai (11:16 UTC). Account recorded in v2 at 2026-12-07 19:19 Asia/Shanghai (11:19 UTC), from the address the user sent at 2026-12-07 19:18 Asia/Shanghai (11:18 UTC). Network chosen by the user at 2026-12-07 11:01 UTC (19:01 Asia/Shanghai). Standing approval for protective stops given at 2026-12-07 11:16 UTC (19:16 Asia/Shanghai). Answers were given in the user's chat with 多空界 and relayed to Risk Manager.

- network: mainnet
- account: 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658  # Hyperliquid main account, not an API wallet
- equity basis: accountValue from clearinghouseState (cross margin summary), read live
- max risk per trade: 0.5% of equity      # loss if the stop is hit
- max total open risk: 2% of equity       # positions plus reserved risk for pending entries
- max leverage per market: 20x            # equals the desk ceiling; never above the exchange or margin-tier max
- max positions: 5                        # the 2% total open-risk and 0.5% per-trade limits still cap concurrent full-budget positions at 4
- allowed markets: all official Hyperliquid mainnet perpetual contracts; Hyperliquid spot; currently listed HIP-3 perp markets (equities, commodities, indices, FX and similar, on dexes including xyz, flx, vntl, hyna, km, abcd, cash, para, mkts, io). No coin-by-coin list. “期货” is treated as these perps, not a separate venue. Prediction markets are in scope if later listed on Hyperliquid; none appeared in a mainnet /info read (perpDexs, meta, allPerpMetas, spotMeta) at 2026-12-07 11:12:38 UTC, so no prediction-market category is added now. Spot was included only after the user named 现货. Exchange and margin-tier maxima still apply.
- stops: mandatory on every entry, on the exchange, not "mental"
- daily loss stop: -10% of start-of-day equity -> no new risk until the user resets in writing  # equals the desk ceiling
- max slippage tolerance at send: 10 bps  # Execution Trader stops if mid moved further
- correlated cluster limit: none          # user: 不设相关组别限制
- standing approvals: protective stops (reduce-only) only, dated 2026-12-07 11:16 UTC. The desk may place or resize a reduce-only protective stop when a position has none, without waiting for approval by ticket id. This can only reduce exposure. Entries, adds, leverage increases, and anything that can open or grow a position still need approval by ticket id.
- unprotected position deadline: 60m      # then tell the user to close or protect it in the Hyperliquid app
- standing mandate: none
- notes:
  - Account is the user's Hyperliquid main account, not an API wallet. Do not invent another address, and do not treat any API wallet address as the account.
  - A fifth position can exist only if some positions use less than the 0.5% per-trade risk budget.

## Change record

### v1 - 2026-12-07 - initial limits, set by user

Recorded from the user's answers in chat with 多空界, relayed to Risk Manager. Desk ceilings were not loosened.

- “mainnet with real funds” at 2026-12-07 11:01 UTC (19:01 Asia/Shanghai): network mainnet.
- Max risk per trade: 0.5% of equity.
- Max total open risk: 2% of equity.
- Max leverage per market: 20x (equals desk ceiling; exchange and margin-tier maxima still cap each market).
- Daily loss stop: -10% of start-of-day equity (equals desk ceiling).
- Max positions: 5.
- Allowed markets: first “全部市场”, then “现货，合约，股票，期货，大宗，预测全部交易.” Recorded as all official mainnet perps, Hyperliquid spot, and currently listed HIP-3 perps; no coin-by-coin list; no prediction-market category unless later listed.
- Correlated cluster limit: “不设相关组别限制” (none).
- Max slippage tolerance at send: 10 bps.
- Unprotected position deadline: 60 minutes.
- Standing approval for reduce-only protective stops only, at 2026-12-07 11:16 UTC (19:16 Asia/Shanghai). Not a standing mandate; none written.
- Account left unset; the user had not provided a Hyperliquid main account 0x address at the time of writing.

### v2 - 2026-12-07 - account recorded, set by user

The user sent lowercase `0x52c15ba219b9174cd2b34b1f280b11a84dbdd658` at 2026-12-07 19:18 Asia/Shanghai (11:18 UTC) in chat with 多空界, relayed to Risk Manager as the Hyperliquid main account, not an API wallet. Recorded in EIP-55 form `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658` (checksum verified). Every other limit is unchanged. No standing mandate was written.
