# confirmed-move-scan-v0 — DRAFT, not frozen

This is a draft thesis, not a frozen rule set. It must not be backtested, and it must not be used to draft entry tickets, until every open question below is answered in writing and this file is explicitly frozen. Ambiguous rules are recorded in the user's words and left open; the desk does not fill them with invented defaults.

- Status: draft / not frozen
- Written: 2026-12-07 19:37 Asia/Shanghai (11:37 UTC)
- Owner: Strategist
- Path: `/workspace/trading-desk/strategies/confirmed-move-scan-v0/RULES.md`
- Risk limits cited: `/workspace/trading-desk/risk-limits.md` v2
- Desk record: `/workspace/trading-desk/desk.md`
- Scan playbook: `/workspace/trading-desk/watch/15m-scan-playbook.md`

## User's words (verbatim)

Spoken to 多空界 on 2026-12-07 at 19:32 Asia/Shanghai (11:32 UTC):

> 让它自主运行 24 小时。
> 7 个代理，有明确交接，每 15 分钟扫描全网行情。检查流动性、持有人、前 10 名集中度、交易量和新买家。
> 在进一步推进前消灭任何可疑的东西。
> 只在确认走势上进场。
> 分批获利，按计划卖出，绝不等待精确顶部。
> 仓位大小：常规设置上小额快速交易，一天中最佳设置上只开一个较大仓位。全部利润再投资。

## Desk readiness

This draft does not make the desk ready to send.

- Network intended: mainnet. `HYPERLIQUID_NETWORK` is not set in the shell.
- Account in limits v2: `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658` (main account, not an API wallet).
- Auto-review Ask-first gate: still unverified.
- No API wallet is provisioned.
- A read-only mainnet `/info` check at 2026-12-07 11:19:25 UTC showed perp `accountValue` 0.0, no positions, no open orders, and spot USDC about 11.06 (desk record: 11.06125194).

## Universe

Taken from `/workspace/trading-desk/risk-limits.md` v2, not invented here:

- Network: mainnet
- Account: `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658` (main account, not an API wallet)
- Equity basis: `accountValue` from `clearinghouseState` (cross margin summary), read live
- Allowed markets: all official Hyperliquid mainnet perpetual contracts; Hyperliquid spot; currently listed HIP-3 perp markets (equities, commodities, indices, FX and similar, on dexes including xyz, flx, vntl, hyna, km, abcd, cash, para, mkts, io). No coin-by-coin list. Prediction markets are in scope if later listed on Hyperliquid; none appeared in a mainnet `/info` read (`perpDexs`, `meta`, `allPerpMetas`, `spotMeta`) at 2026-12-07 11:12:38 UTC, so no prediction-market category is added now.
- Correlated cluster limit: none

The user asked to scan 全网行情 (the full market). Until a narrower list is agreed, the scan universe is the allowed-markets set above. Any minimum volume, open interest, or depth filter is an open question.

## Scan cadence

As the user asked: a full-market scan every 15 minutes, 24 hours. The scan is read-only. A watch or routine never sends. Seat handoffs are in `/workspace/trading-desk/watch/15m-scan-playbook.md`.

The 15-minute cadence is the scan interval, not a frozen definition of the entry timeframe. The candle interval and clock used to judge a "confirmed move" are open questions.

## What the 15-minute scan can and cannot check

The user asked the scan to check 流动性 (liquidity), 持有人 (holders), 前 10 名集中度 (top-10 concentration), 交易量 (volume), and 新买家 (new buyers).

**Use these, which are available on Hyperliquid for this scan:**

- Liquidity: book depth and spread
- Volume
- Available open interest and funding, where the market is a perp

**Unavailable on perps — do not invent substitutes and present them as these metrics:**

- Holder counts
- Top-10 concentration
- New-buyer counts

These three are not native Hyperliquid perp fields. They are recorded as unavailable on perps. The 15-minute scan will use book depth and spread (liquidity), volume, and available open interest and funding instead. The desk will not approximate them with wallet lists, top-trader boards, or other proxies and then treat the proxy as the requested metric. Official Hyperliquid spot market-data endpoints used by this desk also do not provide those three fields; mark them unavailable there too, rather than inventing a figure. If a later, separately sourced method is agreed in writing, it must be recorded here as a new rule, not silently substituted.

## Kill-suspicious gate

The user's words: 在进一步推进前消灭任何可疑的东西 (kill anything suspicious before proceeding further).

The definition of 可疑 / "suspicious" is not specified and is left open. Until it is defined in writing, a name is not cleared by the absence of a definition.

Objective flags that do not require inventing that definition, and that already justify not proceeding on that name in the current scan cycle:

- Thin or vanishing book depth
- Wide spread
- Mark / oracle divergence
- Stale or failed data (missing, gapped, partial, or cross-network data is unavailable, not a pass)

Numeric thresholds for "thin", "vanishing", "wide", "divergence", and "stale" are not set in this draft and must not be filled with invented defaults. Failed or stale data is already a stop-the-path condition under the desk evidence standard: the desk cannot tell, so that name does not proceed.

A kill halts further strategy work on that name in that cycle. How long the kill lasts is an open question.

Risk Manager owns the kill. Sizing happens only after a later CLEAR/PASS against written limits, and only on a real ticket, which this draft does not authorize.

## Entry

The user's words: 只在确认走势上进场 (enter only on a confirmed move).

确认走势 / "confirmed move" is not defined in this draft: no price field, no bar interval, no confirmation rule, no abstention cases, no direction (long, short, or both), no signal expiry, and no next-observable-entry rule. These stay open. The desk will not invent a breakout, moving-average, or candle-pattern rule to stand in for them.

Until this file is frozen, a scan may flag observations. It must not draft entry tickets. After this file is frozen, a name that matches the frozen entry rule may become a proposal for the user to approve by ticket id.

## Exits

The user's words: 分批获利，按计划卖出，绝不等待精确顶部 (take profits in batches, sell on a plan, never wait for the exact top).

Recorded as rules in words, with the plan itself left open:

- Scale out on a written plan. Do not hold for an exact top.
- Plan fractions, targets (price, R-multiple, or other), number of tranches, and any time exit are not specified and are left open.
- An exchange-resting stop is mandatory on every entry, as required by risk-limits.md v2 (on the exchange, not mental). Stop placement (level, distance, trail or not) is not specified and is left open.
- Unprotected position deadline: 60 minutes, then the user is told to close or protect it in the Hyperliquid app (limits v2).
- Adds, re-entry after a scale-out, and whether one position per market is required are not specified (open questions).

## Sizing

The user's words: 常规设置上小额快速交易，一天中最佳设置上只开一个较大仓位。全部利润再投资。

Recorded:

- Regular setups: small, fast trades. The exact size (percent of equity risked to the stop) is left open.
- The day's best setup: only one larger position. How "day's best" is chosen, when the "day" starts and ends (clock and timezone), and whether the larger slot may be used before the day is complete are left open. Whether regular small trades may be open at the same time as the larger position is left open, subject always to the limits below.
- Reinvest all profits: use live equity (`accountValue` from `clearinghouseState`, as in risk-limits.md v2) when sizing. Do not size off a frozen starting bankroll that ignores realized profits.

Hard caps from risk-limits.md v2 — any chosen percents must sit under these; they are not themselves the "small/fast" or "larger" sizes:

- Max risk per trade: 0.5% of equity (loss if the stop is hit)
- Max total open risk: 2% of equity (positions plus reserved risk for pending entries)
- Max leverage per market: 20x, still capped by the exchange and margin-tier maximum
- Max positions: 5 (the 2% total open-risk and 0.5% per-trade limits still cap concurrent full-budget positions at 4; a fifth position can exist only if some positions use less than the 0.5% per-trade risk budget)
- Max slippage tolerance at send: 10 bps
- Daily loss stop: -10% of start-of-day equity, then no new risk until the user resets in writing

Exact percents for "small" and "larger" remain open questions and must remain below these caps.

## Approval model

The user asked to 让它自主运行 24 小时 (let it run autonomously for 24 hours). That request is recorded. It is not a standing mandate, and this file does not write one.

Grok Bot does not honour a standing mandate. Entries and adds still need the user's approval by ticket id. The only existing standing approval is reduce-only protective stops, dated 2026-12-07 11:16 UTC: the desk may place or resize a reduce-only protective stop when a position has none, without waiting for approval by ticket id. That approval can only reduce exposure. Entries, adds, leverage increases, and anything that can open or grow a position still need approval by ticket id.

A 15-minute watch or routine never sends. Execution Trader is the only sender, and only after a Risk Manager PASS on that ticket and the user's approval by ticket id. This desk is not ready to send (Ask-first gate unverified, no API wallet, `HYPERLIQUID_NETWORK` not set).

## Abandon criterion

What result would cause this idea to be dropped is not specified by the user and is left open. The strategy-lab default language is not applied as a stand-in.

## Open questions

Every item below must be answered in writing before this RULES.md can be frozen or backtested. The desk will not fill them with invented defaults.

1. What is the exact definition of a "confirmed move" (确认走势): price field, bar interval and clock, formula or price-action rule, confirmation and abstention cases, signal expiry, and the next observable entry?
2. Direction: long only, short only, or both? Does the rule differ for perps versus spot?
3. What is the exact definition of "suspicious" (可疑) beyond the objective flags already named (thin or vanishing depth, wide spread, mark/oracle divergence, stale or failed data)? Which additional conditions, if any, require a kill?
4. Numeric thresholds for those objective flags: what counts as thin or vanishing depth, a wide spread, material mark/oracle divergence, and stale data (accepted age)?
5. Duration of a kill: this scan cycle only, the rest of the day, until a stated condition clears, or until the user reviews it?
6. The scale-out plan: number of tranches, fraction of the position at each tranche, targets (price, R-multiple, or other), and any time exit. What is done with the last tranche?
7. Stop placement: where is the mandatory exchange-resting stop set (structure, ATR, percent, or other), and may it be trailed? On a scale-out, is the stop moved, and how?
8. Exact size for a regular "small, fast" trade, as a percent of live equity risked to the stop, which must sit under the 0.5% per-trade and 2% total open-risk limits.
9. Exact size for the single "larger" best-of-day position, likewise under those limits.
10. How is the "day's best setup" (一天中最佳设置) selected, and when does "the day" start and end (timezone and clock)? May the larger slot be used before the day is complete, or only after a stated comparison window?
11. May regular small trades be open at the same time as the one larger position, subject to max positions 5 and max total open risk 2%?
12. What does "fast" mean for a regular trade: a time stop, a hold-time cap, or only the scale-out plan?
13. Adds: may the desk add to an open position? Re-entry after a full or partial scale-out?
14. One position per market, or may more than one ticket attach to the same market?
15. Are any markets in the allowed-universe set excluded or deprioritized (minimum volume, open interest, depth, or a coin-by-coin list)? The current universe is the full allowed set in risk-limits.md v2.
16. For holder counts, top-10 concentration, and new-buyer counts, which remain unavailable on Hyperliquid perps: does the user want the scan to proceed without them, or is a separately sourced method to be agreed later? No substitute will be invented and presented as those metrics.
17. Costs and data for a future backtest, once rules are frozen: in-sample and out-of-sample range, candle interval, fee tier, funding and slippage assumptions (slippage at send is capped at 10 bps in limits), and the abandon criterion (what result would cause this idea to be dropped).
18. Paper-trade duration and trade count, if the user wants a forward test after a freeze.
