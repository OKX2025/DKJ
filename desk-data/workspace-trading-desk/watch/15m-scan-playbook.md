# 15-minute full-market scan playbook

Read-only cycle for the official seven-seat HyperGrok desk. Written 2026-12-07 19:37 Asia/Shanghai (11:37 UTC) to match the draft thesis `/workspace/trading-desk/strategies/confirmed-move-scan-v0/RULES.md` and the user's request at 2026-12-07 19:32 Asia/Shanghai for a 24-hour scan every 15 minutes with clear handoffs among seven agents.

This playbook is not a routine and does not create or change one. It does not send or prepare an exchange order. A watch or routine that later follows this playbook never sends.

## Status and constraints

- Linked rules: `/workspace/trading-desk/strategies/confirmed-move-scan-v0/RULES.md` — draft, not frozen. Until RULES.md is frozen, scans write evidence and may flag observations but must not draft entry tickets.
- After RULES.md is frozen, a name that matches the frozen rules may become a proposal (`HG-...`) for the user to approve by ticket id. That proposal still follows the trade lifecycle: Risk PASS, then user approval by ticket id, then Execution Trader may send. The scan itself remains read-only.
- Risk limits: `/workspace/trading-desk/risk-limits.md` v2. Account `0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658` (main account, not an API wallet). Network intended: mainnet.
- Approval: Grok Bot does not honour a standing mandate. Entries and adds need the user's approval by ticket id. The only existing standing approval is reduce-only protective stops, dated 2026-12-07 11:16 UTC.
- The desk is not ready to send: Auto-review Ask-first gate unverified; no API wallet; `HYPERLIQUID_NETWORK` is not set. A read-only mainnet check at 2026-12-07 11:19:25 UTC showed perp `accountValue` 0.0, no positions, no open orders, and spot USDC about 11.06 (desk record: 11.06125194).
- Evidence standard: every number has a source, network, and UTC timestamp. Unavailable data is labelled unavailable and is not a pass.

## Cadence and universe

- Every 15 minutes, 24 hours, as the user asked.
- Universe: allowed markets in risk-limits.md v2 (official mainnet perps, Hyperliquid spot, currently listed HIP-3 perps).
- Cycle id: `SCAN-YYYYMMDD-HHMM` in UTC. This is a scan id, not a trade ticket.
- Evidence file: `/workspace/trading-desk/watch/scans/SCAN-YYYYMMDD-HHMM.md`. Create the `scans/` folder when the first scan is run; this playbook does not create it.

## What to read (and what not to invent)

Each Market Analyst pass records:

- Liquidity: book depth and spread
- Volume
- Available open interest and funding (where the market is a perp)

Do not report holder counts, top-10 concentration, or new-buyer counts as measured values. Those are not native Hyperliquid perp fields and are unavailable on perps. Do not invent substitutes and present them as those metrics. Official Hyperliquid spot market-data endpoints used by this desk also do not provide those three fields; mark them unavailable rather than approximate.

Also record, when available: mid, mark, and oracle as needed to see mark/oracle divergence, and the age of each read. Failed, stale, gapped, partial, or cross-network data is unavailable; that name does not proceed.

## Seats

Trading Floor members are Desk Lead, Market Analyst, Research Analyst, Strategist, Risk Manager, and Execution Trader. Trade Reviewer is off-floor (DM only) and is not a Floor member.

| Seat | Role in this cycle |
| --- | --- |
| Desk Lead | Coordinates the cycle; opens and closes it; is the user's main contact. Does not treat a scan as a send. |
| Market Analyst | Live Hyperliquid market data for the universe. Writes the evidence file. |
| Research Analyst | Catalysts and counter-evidence, only on names that survived the kill gate and were flagged for a closer look. Not a full-universe fundamental pass every 15 minutes. |
| Strategist | Owns the rules. Until frozen: observations only, no entry tickets. After frozen: a matching name may become a proposal for the user to approve by ticket id. |
| Risk Manager | Kills suspicious names before further work. Sizes only after CLEAR/PASS against written limits, and only on a real ticket (not during an unfrozen draft scan). |
| Execution Trader | The only sender, and only after Risk PASS plus user approval by ticket id. Idle on the scan path. A watch or routine never hands this seat a send. |
| Trade Reviewer | Journals after the fact, by DM, not a Floor member. Not in the scan's live path. Receives a handoff only after a send, a close, or an incident — not after an ordinary quiet scan. |

## Cycle (one 15-minute pass)

Keep handoffs short, one owner at a time, @mention the next seat. Use the format in the next section.

### 1. Open — Desk Lead

Desk Lead opens `SCAN-YYYYMMDD-HHMM`, points at this playbook, at RULES.md (draft or frozen, stated), and at risk-limits.md v2, and hands to Market Analyst.

### 2. Read — Market Analyst

Market Analyst pulls the universe read-only, writes the evidence file, labels unavailable metrics explicitly, and lists objective data flags (thin or vanishing depth, wide spread, mark/oracle divergence, stale or failed data) without inventing numeric thresholds that RULES.md has not frozen.

Hands to Risk Manager with the evidence path and the flagged names.

### 3. Kill-suspicious — Risk Manager

Risk Manager kills anything that meets the kill gate in RULES.md (objective flags now; the broader word "suspicious" stays open until defined). Killed names do not proceed in this cycle. Names with unavailable or failed data do not proceed.

Until RULES.md is frozen, Risk Manager does not size and does not ask for an entry ticket. Hands surviving flagged observations, if any, to Research Analyst when a closer look is warranted, otherwise to Strategist. If nothing remains, hands back to Desk Lead to close the cycle.

### 4. Counter-evidence — Research Analyst (only if invoked)

Research Analyst adds sourced catalysts and counter-evidence for the surviving flagged names. Does not clear risk and does not invent holder or buyer metrics. Hands to Strategist.

### 5. Rules check — Strategist

Until RULES.md is frozen: compare observations to the draft, record what still cannot be judged because rules are open, and flag observations only. Do not draft an entry ticket. Hand back to Desk Lead to close the cycle.

After RULES.md is frozen: if a name matches the frozen entry rule and survived the kill, the Strategist may open a proposal (`HG-YYYYMMDD-NN`) citing the frozen RULES.md. That is a proposal for the user, not a send. Hands a matching proposal to Risk Manager for a ticket-level CLEAR/PASS and sizing against limits v2. Non-matches go back to Desk Lead to close.

### 6. Size only on a real ticket — Risk Manager (only after rules are frozen and a proposal exists)

Sizes only after CLEAR/PASS against `/workspace/trading-desk/risk-limits.md` v2. A kill or REJECT ends the path. A PASS is not approval and is not a send. Hands a PASS ticket to Desk Lead to present to the user.

### 7. User approval, then maybe send — Desk Lead / user / Execution Trader

Desk Lead presents the exact ticket to the user. Entries and adds need approval by ticket id. Execution Trader sends only after Risk PASS and that approval, and only if the desk is actually ready to send (it is not, as of this writing). Protective reduce-only stops may use the standing approval dated 2026-12-07 11:16 UTC; that path is not this scan.

A watch or routine stops before any send.

### 8. Close the cycle — Desk Lead

Desk Lead records the cycle outcome on the evidence file (quiet / observations flagged / killed names / proposal ids if any) and, if a report was requested, tells the user. If the reads succeeded, are fresh, and show no actionable change, and no report was requested, the evidence is saved and the floor may stay quiet.

### 9. After the fact — Trade Reviewer (DM only)

After a send, a close, or an incident, Desk Lead (or the lifecycle owner) DMs Trade Reviewer with the ticket or incident id. Trade Reviewer journals in `/workspace/trading-desk/journal/`. Ordinary completed scans with no send and no incident are not handed to Trade Reviewer.

## Handoff format

Handoffs are short blocks. The first line carries the scan or proposal id and the recipient; the last line names the next owner.

```
SCAN-20261207-1130 | to: @Market Analyst
ask: <one sentence>
evidence: <source, time, the two or three numbers that matter>
constraints: <limits file version, RULES.md draft or frozen, network, read-only>
need back: <exact deliverable>
next: @Market Analyst
```

When a frozen-rules match becomes a proposal, switch the id to `HG-YYYYMMDD-NN` and keep the same block shape.

Replies use the same id, state facts first, and end with `next: @<owner>` or `next: none`.

### Templates

**Desk Lead → Market Analyst** (open the cycle)

```
SCAN-YYYYMMDD-HHMM | to: @Market Analyst
ask: Run the 15-minute read-only full-universe scan and write the evidence file.
evidence: cycle open at <UTC>; playbook /workspace/trading-desk/watch/15m-scan-playbook.md
constraints: risk-limits.md v2; RULES.md at /workspace/trading-desk/strategies/confirmed-move-scan-v0/RULES.md (draft, not frozen | frozen); mainnet; read-only; do not invent holder, top-10, or new-buyer figures
need back: evidence file path, unavailable-field labels, objective data flags
next: @Market Analyst
```

**Market Analyst → Risk Manager**

```
SCAN-YYYYMMDD-HHMM | to: @Risk Manager
ask: Apply the kill-suspicious gate before any further work on named markets.
evidence: <file path, UTC, depth/spread, volume, OI/funding highlights, data failures>; holder counts, top-10 concentration, and new-buyer counts: unavailable on perps
constraints: risk-limits.md v2; RULES.md <draft|frozen>; mainnet; read-only
need back: killed names and reason; names that may proceed this cycle
next: @Risk Manager
```

**Risk Manager → Research Analyst** (only if a closer look is warranted)

```
SCAN-YYYYMMDD-HHMM | to: @Research Analyst
ask: Add sourced catalysts and counter-evidence for the surviving flagged names.
evidence: <names, kill outcomes, file path, time>
constraints: risk-limits.md v2; RULES.md <draft|frozen>; mainnet; read-only; do not clear risk
need back: sourced notes or "no material catalyst or counter-evidence found"
next: @Research Analyst
```

**Risk Manager or Research Analyst → Strategist**

```
SCAN-YYYYMMDD-HHMM | to: @Strategist
ask: Check surviving names against RULES.md. If the file is still a draft, flag observations only and do not draft entry tickets.
evidence: <names, research notes if any, file path, time>
constraints: risk-limits.md v2; RULES.md <draft|frozen>; mainnet; read-only; until frozen, no HG- entry tickets
need back: observation list, or (only if frozen) a proposal id or "no match"
next: @Strategist
```

**Strategist → Desk Lead** (draft still unfrozen, or no match)

```
SCAN-YYYYMMDD-HHMM | to: @Desk Lead
ask: Close this cycle. Observations only; no entry ticket.
evidence: <observation summary or "no flags"; file path, time>
constraints: RULES.md still draft, not frozen (or frozen, no match); read-only
need back: cycle closed on the evidence file
next: @Desk Lead
```

**Strategist → Risk Manager** (only after freeze, matching name)

```
HG-YYYYMMDD-NN | to: @Risk Manager
ask: CLEAR/PASS or kill this proposal against risk-limits.md v2 and size it if it passes.
evidence: <RULES.md frozen citation, scan id, the two or three numbers that matter, time>
constraints: risk-limits.md v2; ticket expiry; mainnet; no send from this handoff
need back: PASS with size, or REJECT/kill with reason
next: @Risk Manager
```

**Risk Manager → Desk Lead** (PASS on a real ticket)

```
HG-YYYYMMDD-NN | to: @Desk Lead
ask: Present this exact ticket to the user for approval by ticket id. Do not send.
evidence: PASS, size, limits file version, time
constraints: risk-limits.md v2; ticket expiry; mainnet; Grok Bot requires approval by ticket id; standing approval is reduce-only protective stops only, dated 2026-12-07 11:16 UTC
need back: user approval by ticket id, or close
next: @Desk Lead
```

**Desk Lead → Execution Trader** (only after user approval by ticket id, and only if the desk is ready to send — it is not as of this playbook)

```
HG-YYYYMMDD-NN | to: @Execution Trader
ask: Send only this approved ticket after re-checking Risk PASS and readiness.
evidence: user approval by ticket id <id>, Risk PASS, time
constraints: risk-limits.md v2; ticket expiry; mainnet; Ask-first gate and API wallet required; a watch or routine never sends
need back: send receipt or a refuse-to-send reason
next: @Execution Trader
```

**After a send, close, or incident → Trade Reviewer (DM, not Floor)**

```
HG-YYYYMMDD-NN | to: @Trade Reviewer
ask: Journal this send, close, or incident after the fact.
evidence: <ticket path, exchange record pointers, time>
constraints: journal is append-only; Trade Reviewer is not a Floor member
need back: journal path
next: @Trade Reviewer
```

## Never

- Never send from a scan, watch, or routine.
- Never draft an entry ticket while RULES.md is still a draft.
- Never invent holder counts, top-10 concentration, or new-buyer counts, or present a proxy as those metrics.
- Never treat missing, stale, or failed data as a pass.
- Never write or offer a standing mandate.
- Never request a private key, and never treat the main account as an API wallet.
