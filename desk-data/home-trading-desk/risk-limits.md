# PumpGrok risk limits (STARTER — proposed, not approved)

Status: draft for RISK / CHIEF interview. Not approved policy. Engagement stays **research**.

## Constitution caps (always on)

- Throwaway wallet only; treat capital as already lost; ≤ **$200 USDC** + SOL for fees.
- Never request, accept, or store seed phrases / private keys in chat, skills, memory, or desk files. Signing only via separate desk-signer outside git if live were ever armed.
- RISK KILL is final for that token path in-session.
- Daily loss ≥ **5%** of wallet equity → CHIEF freezes all new entries.
- If live were ever armed: official ceiling is 1 SOL (`live.notional_cap_lamports` ≤ 1e9). Operator default after the cap question was dismissed: **0.2 SOL** per send (200_000_000 lamports), still with a human arm record and per-ticket approval. The user may later raise it, but not above 1 SOL.
- Human must approve every spend by exact ticket ID + mint + size + max slippage.

## User-proposed trading rules (encode after interview)

1. **Sniper / bundler concentration:** if sniper-associated holders > **20%** at open → **out** (KILL / skip). Aligns with tightening top-holder concentration vs overlay warn 20% / fail 25%.
2. **Smart money:** do **not** buy unless **≥ 3** desk-recognized smart wallets hold.
3. **Momentum:** 5-minute volume must reach **3×** the comparison window; else no buy.
4. **Chief gate:** all four of (RISK clear path, sniper≤20%, ≥3 smart wallets, volume 3×) → allow **scale-in** ticket; otherwise **skip**.
5. **Liquidity pull:** RUG alerts; EXIT exits (emergency path with human confirm unless written auto-exit). Target detection faster than Grok routines via box poller; repo default stop poll **15s**, not 2s.
6. **Sizing:** regular setups = small/fast clips under normal fraction caps; at most **one** larger “best of day” position; still inside throwaway and (if live) ≤1 SOL notional.
7. **Profits:** reinvested in the throwaway desk wallet; no desk auto-withdraw.

## Paper overlay reference ceilings (repo defaults; not a raise authority)

From `src/pumpgrok/config/overlays/paper.toml` / agent desk-cycle text:

- max_trade_fraction 0.02
- max_token_fraction 0.05
- daily_loss_halt_fraction 0.05
- drawdown_halt_fraction 0.15
- max_open_positions 3
- max_trades_per_day 20
- liquidity_floor_multiple 10 (recommended 20)

RISK interview should confirm or tighten these and write the approved copy over this starter file.
