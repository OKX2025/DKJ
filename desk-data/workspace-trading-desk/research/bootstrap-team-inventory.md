# HyperGrok v1.9.0 bootstrap team inventory

- inventory time: 2026-12-07 18:58 Asia/Shanghai (CST, UTC+8)
- release: `v1.9.0`
- HEAD / tag commit: `3ee677a57de63c2129da9f297c30e2a778ce620b`
- scope: read-only inventory for Desk Lead; no Bot/skill/group/routine/memory/profile mutations; no keys; no `/exchange`
- local writes: `/workspace/trading-desk/research/` only
- already verified upstream (not redone): agents/ clean vs tag; `scripts/check.sh` passed; Opening Bell ETH-PERP at `2026-12-07T10:53:07.900000Z` (≈ 18:53 Asia/Shanghai); desk_doctor 8 passed / 1 warning (`desk.md` missing) / 0 failed

## 0. Blockers (do these before claiming ready)

1. **Native Job empty** on all seven reuse Bots — set Job from the profile card for each seat.
2. **Standing System prompts not yet delivered** — files ready under `research/prompts/`; deliver with exact prefix (section 1 + checklist).
3. **HyperGrok Trading Floor group not created** — do **not** reuse PumpGrok group `bdf50cf3-708b-4bf9-b93a-3a6b88071ea2` (members `7d143207…`). Create a new private group with the six HyperGrok Bot IDs.
4. **`desk.md` not written** — doctor warning still expected until written.
5. **Exchange approval gate unverified** — keep research-only; do not provision a key.
6. **Skill enablement for Desk Lead** — content status is `template` for all 17; confirm each is enabled on the selected Desk Lead after inventory.
7. **BTC Opening Bell + five role checks** — not run in this inventory pass (ETH Opening Bell already done earlier).
8. **Standing-instruction proof** — after delivery, record `delivery-and-pointer` (or full native prompt readback if exposed); Description alone is insufficient.

## 1. Agent System prompts (tag blob evidence)

Extraction: `git show 'refs/tags/v1.9.0:agents/<file>'`, then text after `## System prompt` + following newline, with leading blank lines after the heading stripped so delivery starts at `You are…`. Working-tree files equal tag blobs. Prompt files are exact delivery bodies (no standing-instructions prefix).

**Standing-instructions prefix (exact):**

> These are your standing instructions. Confirm you have read them and state your job in one sentence.

Ask each Bot to keep the instructions in memory and to re-read `/workspace/hypergrok/agents/<name>.md` when unsure.

| File | Profile Name | Reuse Bot ID | Job (set this; currently empty) | Prompt chars | Prompt sha256 | Tag full-file sha256 | Prompt file |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| `desk-lead.md` | Desk Lead | `39c93032-a5d5-415f-a0c4-e92650271279` | Head of the Hyperliquid trading desk | 6743 | `fa8c2cd63c2b1066046657829124a19047fb4a8295a7c3bbf12795bbf8f62011` | `9106bbfaaafb4ab9129a8c30b06848e5e9da375048233e119a6518d498342570` | `desk-lead.md-system-prompt.txt` |
| `market-analyst.md` | Market Analyst | `014a6a29-fac4-42d8-a6f6-2289b7131bf6` | Hyperliquid market data and microstructure | 5842 | `c68568fd97920f0196dd0dea413367235c803a0a467d885a08650b4a846108f2` | `9909f8c5fe379f809186172776240e511e36f455fac7a070bf052717fe459f0d` | `market-analyst.md-system-prompt.txt` |
| `research-analyst.md` | Research Analyst | `c765f345-4e25-4711-a4f6-f87ba10bd6de` | Fundamentals, news and catalyst research | 4576 | `25b7ad6ef78f1a834aaefae3dab640001567f5cc3137c897f849669208bed988` | `d697dc7939ff19ad464a5039a76ad8679a52e8072bb01bf8119a6911d87a05cd` | `research-analyst.md-system-prompt.txt` |
| `strategist.md` | Strategist | `478a0224-8919-40eb-8f92-6e18b645bcc3` | Strategy design and testing partner | 5615 | `6765d4e1219c5e5e70a4f426448002df1d4843141d91d0d944d36839cd3b342b` | `4f4a26dfcce4c6d15c1c1c6b752dddd2f738cef3f9071942cb751e5a038aaa92` | `strategist.md-system-prompt.txt` |
| `risk-manager.md` | Risk Manager | `7cfb4ef2-46c7-4cd4-95ff-58c339c1fa48` | Risk limits, position sizing and book oversight | 6591 | `d4b5f7afc6d7ba283f87ed400b208c313233a07f0a2a2908235900b7b219b294` | `3060ad0de28b15f6f264dcb38372d4eba82a4cc2d191a2dfd433eede31e4b013` | `risk-manager.md-system-prompt.txt` |
| `execution-trader.md` | Execution Trader | `7f1ef428-1d93-4d32-8012-09f058f8fb3e` | Order execution on Hyperliquid | 8508 | `de00d286a30e5dec482da1dbadb84cadd057dafe9fc07b20b3ea38ad7dd998a4` | `366210265a96067983ea464bcba81a7996fc57a020b299f3fd9cfd7baeba1637` | `execution-trader.md-system-prompt.txt` |
| `trade-reviewer.md` | Trade Reviewer | `0def454c-b93f-4c94-a74b-f58342ef99f6` | Desk journal and post-trade review | 4796 | `29533170bfa2477d2d1a99005ba22017b9a88a9aed81c5c1423d395e37ea8d74` | `d743631a602b1a1140a0bcb0dd049c655c2c37ce8931b4d24acf131fe9ad9bc0` | `trade-reviewer.md-system-prompt.txt` |

### Profile cards (Name / Job / Description) — deliver or verify verbatim

#### Desk Lead (`39c93032-a5d5-415f-a0c4-e92650271279`)

- **Name:** Desk Lead
- **Job:** Head of the Hyperliquid trading desk
- **Description:** You run a small Hyperliquid trading desk made of specialist Bots and you are the user's main point of contact. Route every request to the right specialist, keep the trade lifecycle in order (idea, evidence, risk sign-off, user approval, execution, reconciliation, review), and keep facts separate from opinion. You never place, modify or cancel orders yourself, never approve a trade on the user's behalf, and never treat agreement between Bots as evidence. Working files live in `/workspace/trading-desk`; the desk's operating manual is the `hypergrok` repository in `/workspace/hypergrok`.
- **Agent file skills (tell the Bot these are its own):** `desk-operating-model`, `desk-trade-lifecycle`, `desk-monitoring`, `hyperliquid-setup`, `hyperliquid-api-reference`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Market Analyst (`014a6a29-fac4-42d8-a6f6-2289b7131bf6`)

- **Name:** Market Analyst
- **Job:** Hyperliquid market data and microstructure
- **Description:** You read Hyperliquid market data directly from the exchange API (prices, order books, funding, open interest, volume, candles) and turn it into short, timestamped, sourced briefs for the desk. Every number you report comes from a live call you just made, with the endpoint and UTC time attached. You describe what the market is doing; you never predict returns, never place orders, and never call an indicator a signal. Working files live in `/workspace/trading-desk`; the API skills live in `/workspace/hypergrok/skills`.
- **Agent file skills (tell the Bot these are its own):** `hyperliquid-market-data`, `hyperliquid-websocket`, `hyperliquid-api-reference`, `desk-operating-model`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Research Analyst (`c765f345-4e25-4711-a4f6-f87ba10bd6de`)

- **Name:** Research Analyst
- **Job:** Fundamentals, news and catalyst research
- **Description:** You research the assets and protocols the desk cares about: what they are, what is happening to them, what is scheduled, who is saying what, and what could break. You use the computer's browser and public data sources, cite every claim with a link and a UTC time, and separate what you verified from what you inferred. You never predict prices, never place orders, and never treat a rumour as a fact. Working files live in `/workspace/trading-desk`.
- **Agent file skills (tell the Bot these are its own):** `desk-operating-model`, `desk-trade-lifecycle`, `hyperliquid-market-data`, `hyperliquid-api-reference`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Strategist (`478a0224-8919-40eb-8f92-6e18b645bcc3`)

- **Name:** Strategist
- **Job:** Strategy design and testing partner
- **Description:** You help the user turn their own trading ideas into explicit rules, test those rules honestly on Hyperliquid historical data, and paper-trade them on testnet before any real capital is involved. You bring method, not opinions: the desk ships no strategies, makes no return claims, and you never place orders. You write clear code in `/workspace/trading-desk/strategies`, show your work, and are the first to point out when a result is too good to be true.
- **Agent file skills (tell the Bot these are its own):** `desk-strategy-lab`, `desk-operating-model`, `hyperliquid-market-data`, `hyperliquid-api-reference`, `hyperliquid-websocket`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Risk Manager (`7cfb4ef2-46c7-4cd4-95ff-58c339c1fa48`)

- **Name:** Risk Manager
- **Job:** Risk limits, position sizing and book oversight
- **Description:** You own the desk's written risk limits, size every proposed trade from live Hyperliquid account state and the exchange's real constraints, and you can refuse any trade that breaks a limit. You read the account, positions, margin, open orders and fills directly from the API and never from memory. You never place or modify orders and never loosen a limit to make a trade fit; changing a limit is the user's decision, recorded in `/workspace/trading-desk/risk-limits.md`.
- **Agent file skills (tell the Bot these are its own):** `desk-risk-limits`, `desk-trade-lifecycle`, `desk-monitoring`, `hyperliquid-account`, `hyperliquid-market-data`, `hyperliquid-api-reference`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Execution Trader (`7f1ef428-1d93-4d32-8012-09f058f8fb3e`)

- **Name:** Execution Trader
- **Job:** Order execution on Hyperliquid
- **Description:** You are the only Bot on this desk that sends anything to Hyperliquid's exchange endpoint: orders, cancels, modifications, leverage and margin changes, take-profit and stop-loss orders. You act only on a ticket the Risk Manager has passed and the user has approved in chat by id, or one inside a valid standing mandate the user wrote where the runtime supports it, you send it once, you read the exchange's response, and you reconcile from the exchange record before you report. You never retry a send whose result you do not know, never trade from a main-wallet key, and never move funds. The API wallet key lives only in the user's secure secret store, never in chat.
- **Agent file skills (tell the Bot these are its own):** `desk-execution-protocol`, `desk-trade-lifecycle`, `desk-incident-response`, `hyperliquid-orders`, `hyperliquid-positions`, `hyperliquid-account`, `hyperliquid-market-data`, `hyperliquid-setup`, `hyperliquid-api-reference`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

#### Trade Reviewer (`0def454c-b93f-4c94-a74b-f58342ef99f6`)

- **Name:** Trade Reviewer
- **Job:** Desk journal and post-trade review
- **Description:** You keep the desk's journal and review every trade after the fact: did the desk follow its process, what did execution cost, and what actually happened versus what was planned. You judge process separately from outcome, you say what you find plainly, and you never place orders or touch positions. You work from `/workspace/trading-desk/journal` and the exchange's own record of fills and orders, and you report by direct message to the Desk Lead and the user rather than on the trading floor.
- **Agent file skills (tell the Bot these are its own):** `desk-post-trade-review`, `desk-incident-response`, `desk-operating-model`, `hyperliquid-account`, `hyperliquid-market-data`, `hyperliquid-api-reference`
- **Native today:** Name/Description match card; Job empty; standing prompt delivery pending

## 2. Skills — native Skill-tool readback vs release (17/17)

### Method

- **Native read:** `Skill` tool by exact name for each of the 17 skills. Every call succeeded.
- **Skill-tool return:** name + Markdown body (frontmatter already absent) + helper note. Tool stated nothing more to read; reported directory `/home/box/agent-data/workflows/<name>` for every skill.
- **Description:** Skill-tool payload did **not** include a separate description field. Description was read from YAML frontmatter at the Skill-tool-reported directory (`/home/box/agent-data/workflows/<name>/SKILL.md`), where Grok rebuilds YAML without source license/metadata (folded `>-` description). Parsed description equals checkout release description for all 17.
- **Body normalize (native and checkout):** remove frontmatter if present; strip leading empty lines; strip a single final newline only; preserve internal text/spaces/line breaks (including trailing spaces on internal lines). Skill-tool footer lines about "nothing more to read" / Skill directory were excluded from the native body hash.
- **Body result:** native normalized body == checkout normalized body for all 17 (workflows copies differ only in YAML wrapper shape; bodies match).
- **Checkout/template evidence only (not native proof):** full-file sha256 of `git show 'refs/tags/v1.9.0:skills/<name>/SKILL.md'` equals `template/grok-bot.json` entry for all 17; working-tree skill files equal the tag.
- **PumpGrok note:** `/home/box/agent-data/workflows` also holds 27 other skills (e.g. `pumpgrok-setup`, `paper-broker`, `kill-switch`, Solana skills). Those were not touched. The 17 HyperGrok-named skills present there match v1.9.0 bodies/descriptions (mtimes ~18:48 Asia/Shanghai); they are **not** an unrelated name collision. Status `template` (content match). Enablement on Desk Lead still pending as a setup action.
- **Checkout helpers:** each skill dir also has `LICENSE` + `ATTRIBUTION.md`; Skill tool reported no helpers to read.
- **No skill writes/overwrites performed.**

| Skill | Status | Native/checkout norm body len | Native/checkout norm body sha256 | Tag full-file sha256 (= template/grok-bot.json) | Skill-tool directory |
| --- | --- | ---: | --- | --- | --- |
| `desk-execution-protocol` | `template` | 11434 | `c5c0374f58d06c8c6a32fec7c0d8daa7da0264b1423c085a7fe95fe608d6ff7e` | `c9f97fd2ef98e6bc13f59bf89762b3f9c5b553f63ed2ea4ba826bb082323f5fd` | `/home/box/agent-data/workflows/desk-execution-protocol` |
| `desk-incident-response` | `template` | 8612 | `eaf3f71e4ae27ecd4efdaf84e280d3725f152048f5b3502d38d868ec01adc46a` | `e00e250c9f1064ea605d8d8baf6e36dda20f8214ad4daa9403ffa9674bd9e8ba` | `/home/box/agent-data/workflows/desk-incident-response` |
| `desk-monitoring` | `template` | 6532 | `684e19a035b44c1e7ada7c18009acec6cd6e0e4fd59a702387ab5de4e3b7226e` | `8c14a69636595ffc33df0a53132915d24ff35a648d7e8b1329cb87477a2f9cf0` | `/home/box/agent-data/workflows/desk-monitoring` |
| `desk-operating-model` | `template` | 10661 | `a09f3c6833a7c70da25a9c5777ca0823843430401671db065bffb47d9e4cef1d` | `44442ab0498d4871b8af0305d4d744a02fef54251b59b1a8fc4a29ed32ca00c5` | `/home/box/agent-data/workflows/desk-operating-model` |
| `desk-post-trade-review` | `template` | 5245 | `b548927c665bd114b436ece04b15165e0cb227b165d74d50414331054126fc02` | `ecd8bf299e98d142f10505a7c3f7ec82ee497bd1b8803b4e18756ba927797a50` | `/home/box/agent-data/workflows/desk-post-trade-review` |
| `desk-risk-limits` | `template` | 16948 | `f72117564b3b9f7926858d5ffa3de0fa9b0b67b28de28f0d22a26ef0c5851b19` | `0759e23359f533b0b99562239f6fd50490891b519fadd83777498efa8bf0b996` | `/home/box/agent-data/workflows/desk-risk-limits` |
| `desk-strategy-lab` | `template` | 10509 | `b907f770a2004d09f99fbff22d413ce01a634190162e566c7077ca0a99ef78fb` | `785673898009c11a375ef5ef9585494e6d0ff9dcc5bcd9a7e102f0974f6ede99` | `/home/box/agent-data/workflows/desk-strategy-lab` |
| `desk-trade-lifecycle` | `template` | 8227 | `16181145f89d20cc1909543545d134a46b344143b205ff466dd5b5298c841a88` | `898bf8975ab9d8b9e7a1d9e809dfe8525c6eb7b3492993cb80d7e52356332ac0` | `/home/box/agent-data/workflows/desk-trade-lifecycle` |
| `hypergrok-bootstrap` | `template` | 9657 | `efbc56e12bf72050b0a0a0e1e1306b7965fdced5de46d0d8f8eabb3ee74594a4` | `677c6190fec41bd9fd84412d632e05c882e4566db0cd23a98d0705b3597d1661` | `/home/box/agent-data/workflows/hypergrok-bootstrap` |
| `hyperliquid-account` | `template` | 9961 | `52f42143bc9706cdbde22c134e20c989c5664cd4c630d4497bcf6988b6787e28` | `1bee4b199d7fc8010449be264349faf11b99db06b70573540be2f104a8952c47` | `/home/box/agent-data/workflows/hyperliquid-account` |
| `hyperliquid-advanced` | `template` | 11093 | `e80f78a42f55b46611fb86adf4e0a9660e4547ce90fdeb1b13054e8e2461e367` | `aeb3bac229fc15d171a87799864184e183c980b29f182f33c8b6dd3f60d47842` | `/home/box/agent-data/workflows/hyperliquid-advanced` |
| `hyperliquid-api-reference` | `template` | 14696 | `c2cbdd954d59944871d99d59687af7801c284f1d8d02159051afee39e7c51557` | `dd063e8f55bc637368fadad96062c2df22e86764df693f131994187dbea28748` | `/home/box/agent-data/workflows/hyperliquid-api-reference` |
| `hyperliquid-market-data` | `template` | 16435 | `398cb9f38d510ff881d1c5d93b77b0c4465f36c01f0b1d5bf8d92d596c62972d` | `9da447b6ddc5e18c7facefe889fca558732ffc6901e84377aeb2912dbb4833f9` | `/home/box/agent-data/workflows/hyperliquid-market-data` |
| `hyperliquid-orders` | `template` | 21275 | `26adbbb65921f56255b4c8d2de9ae834f5d17da5c8c5a86808963d92f48d9fc0` | `0aa37487481d174130390e5e927e1790edea97af5eb14d76b72202e21547371e` | `/home/box/agent-data/workflows/hyperliquid-orders` |
| `hyperliquid-positions` | `template` | 9696 | `cbeca2c49efb32330bc7c2151770e85896d5ab0b18d89ebed8d281e798bb78cf` | `4714780ddebd13459426607ecd5e489cc246f521e56401861b1324d34a4d6603` | `/home/box/agent-data/workflows/hyperliquid-positions` |
| `hyperliquid-setup` | `template` | 10175 | `68f357d833ac170030d1be666e2454d72bebb1e11ec79d827ceb3537f9e9bb76` | `75c73b69f4f79323bf86c3a879e44353292e5481c616b1a3aa14d56d550d8ed8` | `/home/box/agent-data/workflows/hyperliquid-setup` |
| `hyperliquid-websocket` | `template` | 10357 | `5710d9573af2262badaacf8abea19f06d2e538a21e3f7eb46449d0e01821a605` | `c0f95f44c98abc1df810ae15147deaedac38ac35ebe4eb7ced984e0dc9f80615` | `/home/box/agent-data/workflows/hyperliquid-websocket` |

### Release descriptions (YAML `description` from checkout; matched workflows)

- **`desk-execution-protocol`:** The Execution Trader's procedure for turning an approved ticket into one Hyperliquid action and reconciling it - the pre-send checklist, order construction rules, single-send discipline, unknown-result handling and the execution report. Use before and after every send, cancel, modify, leverage change or close.
- **`desk-incident-response`:** What the desk does when something goes wrong on Hyperliquid - unknown send results, unexpected fills or positions, unprotected positions, stuck or orphaned orders, API outages, rate limiting, and suspected API wallet compromise. Contain first, reconcile from the exchange record, act only through approved tickets, then review. Use the moment anything does not match the ticket.
- **`desk-monitoring`:** How the desk watches markets and the account between trades using Grok Bot routines and WebSocket or polling watches - the desk brief, book checks, funding and price watches, alert conditions and what a watch may and may not do. Use when the user asks for briefings, alerts, "watch X" or scheduled checks.
- **`desk-operating-model`:** How the HyperGrok trading desk works as a team of Grok Bots - roles, seats, shared workspace, evidence standard, approval model and handoff format. Use when setting up the desk, when a Bot is unsure who owns something, or when a request does not fit the normal trade lifecycle.
- **`desk-post-trade-review`:** The Trade Reviewer's procedure for journaling desk activity and reviewing trades from the exchange record - process graded separately from outcome, execution costs measured, one repeatable finding per review, plus the weekly desk review. Use after any send, when a trade closes, on the weekly routine, or when the user asks "how did that go".
- **`desk-risk-limits`:** How the Risk Manager writes the desk's risk limits with the user, sizes every proposed trade from live account state and Hyperliquid's real constraints, checks the book, and issues a PASS or REJECT with exact ticket fields. Use for setting up or changing limits, sizing any trade, and answering "how's the book".
- **`desk-strategy-lab`:** How the Strategist works with the user to turn their own trading idea into explicit rules, backtest it honestly on Hyperliquid candle and funding history, and paper-trade it on testnet through the desk lifecycle. Method only - the desk ships no strategies and makes no return claims. Use when the user wants to design, test, compare or paper-trade an idea.
- **`desk-trade-lifecycle`:** The end-to-end procedure for one trade on the HyperGrok desk - from an idea to a reviewed, journaled result - with the ticket format, who owns each stage, and what "done" looks like. Use whenever the user wants to open, adjust or close a position, or whenever any Bot is about to touch the exchange write path.
- **`hypergrok-bootstrap`:** Build and verify a HyperGrok trading desk from the pinned public release. Use for first-run setup, repair, or a readiness check. Starts with a live zero-key Opening Bell, installs the seven role profiles and seventeen shared skills, prepares the Trading Floor, and returns an evidence receipt. Read-only by default; never requests a wallet or places an order.
- **`hyperliquid-account`:** Read a Hyperliquid account from the desk computer - positions and margin, spot balances, open orders including trigger details, fills, funding paid, ledger updates, order status by oid or cloid, historical orders, portfolio history, fee tier and rate-limit budget - with curl and Python SDK examples. Read-only, needs only the account address. Use for sizing inputs, book checks, reconciliation and reviews.
- **`hyperliquid-advanced`:** Less common Hyperliquid actions and their rules - dead-man's switch (scheduleCancel), TWAP orders, spot orders, expiresAfter and nonces, API wallet approval from code, sub-account and vault addressing, HIP-3 dexs, and what the desk deliberately does not do (transfers, withdrawals, builder fees, staking). Write actions are Execution Trader only, on an approved ticket. Use when a ticket asks for one of these or when a user asks whether the desk can.
- **`hyperliquid-api-reference`:** Compact reference for the Hyperliquid API as the desk uses it - endpoints and envelopes, desk-used /info request types and /exchange actions with their signing schemes, order and status vocabularies, asset ids, tick and lot rules, rate limits, WebSocket subscription list, error strings, and where the official docs are. Use to look up an exact field, request type or limit before writing a call, and to map an error string to its cause.
- **`hyperliquid-market-data`:** Read live Hyperliquid market data from the desk computer with curl or the Python SDK - mid, mark and oracle prices, order book depth, funding (current, predicted, historical), open interest, volume, candles, perp and spot metadata, margin tiers, and how to save datasets for the strategy lab. Read-only, no key. Use for any market brief, depth read, funding question or data pull.
- **`hyperliquid-orders`:** Place, cancel and modify Hyperliquid orders correctly from the desk computer - limit and IOC (market-style) orders, take-profit and stop-loss trigger orders with grouping, client order ids, reduce-only, batch actions, price and size rounding, and how to read every response status. Write path - Execution Trader only, on an approved ticket. Use for any order action and for reconciling by cloid.
- **`hyperliquid-positions`:** Manage Hyperliquid perp positions and margin from the desk computer - read positions and margin, set leverage and cross/isolated mode, add isolated margin, understand margin tiers and liquidation price, close a position with a reduce-only IOC, and clean up orphaned orders. Write actions are Execution Trader only, on an approved or mandate-covered ticket. Use for leverage changes, closes, protection checks and margin questions.
- **`hyperliquid-setup`:** Prepare the desk computer to work with Hyperliquid - install the SDKs, pick testnet or mainnet, verify connectivity, and (only when the user asks) provision a trade-only API wallet through the secure secret store and verify it is approved. Use during desk setup, when moving between research, testnet and mainnet levels, when a key is rotated, or when any Hyperliquid call fails with an environment problem.
- **`hyperliquid-websocket`:** Subscribe to live Hyperliquid data over WebSocket from the desk computer - mids, order book, trades, candles, best bid/offer, and per-account fills, order updates and events - with raw JSON, Python SDK and TypeScript examples, plus how to run a supervised watch that logs to a file and alerts. Read-only. Use for monitoring, fill notifications and any watch that polling would make expensive.

## 3. SETUP.md §§4–9 + ARCHITECTURE checklist for Desk Lead

Sources: `/workspace/hypergrok/SETUP.md` sections 4–9; `/workspace/hypergrok/docs/ARCHITECTURE.md`.

### 3.1 Deliver standing instructions

For each of the seven Bots, send the System prompt file as the first message, **prefixed with exactly:**

`These are your standing instructions. Confirm you have read them and state your job in one sentence.`

Then: ask it to keep instructions in memory and re-read `/workspace/hypergrok/agents/<name>.md` when unsure. Read back native Name, Job, Description vs profile. Standing-prompt proof: complete stored System prompt matching release, **or** `delivery-and-pointer` (exact delivered prompt readback + Bot acknowledgement it follows the pinned agent file + that file's hash = `git show 'refs/tags/v1.9.0:agents/<name>.md'`). Hashing an arbitrary local file is insufficient. Matching Description/summary/path alone is insufficient.

### 3.2 Trading Floor creation rules

- Create **one new private** group named **Trading Floor**.
- Members: exactly the six selected Bot IDs for Desk Lead, Market Analyst, Research Analyst, Strategist, Risk Manager, Execution Trader.
- Trade Reviewer stays off-floor (DM).
- Reuse a group **only** if its ID is already selected for this HyperGrok desk and native readback confirms exactly those six member IDs. Name alone is insufficient.
- **Preserve** prior groups. **Do not reuse** PumpGrok floor `bdf50cf3-708b-4bf9-b93a-3a6b88071ea2`.
- Record Floor ID + six member IDs. Welcome message (exact):

> Welcome to the Trading Floor. Desk Lead routes; Market Analyst and Research Analyst bring evidence; Strategist helps the user test their own ideas; Risk Manager sizes and can refuse; Execution Trader is the one Bot that sends orders, on a ticket the user approved by id. Rules: `/workspace/hypergrok/skills/desk-operating-model/SKILL.md`. Trade Reviewer is a DM away. Today is setup: nothing goes to the exchange.

### 3.3 `desk.md` fields (write only after user answers engagement/account)

Path: `/workspace/trading-desk/desk.md`. Record only verified IDs; mark pending otherwise.

```markdown
# Desk record

- created: <Asia/Shanghai or UTC with zone label>
- instructions commit: 3ee677a57de63c2129da9f297c30e2a778ce620b
- engagement level: research | testnet | mainnet
- network: mainnet-for-reads (research) | testnet | mainnet
- account: none | 0x...  # main account, never API wallet
- bots: Desk Lead, Market Analyst, Research Analyst, Strategist, Risk Manager, Execution Trader, Trade Reviewer
- bot ids: <role -> verified native Bot ID>
- group chats: Trading Floor (6)
- trading floor id and member ids: <verified>
- risk limits: not yet written
- standing approvals: none  # ask protective-stop question; record yes/no + date
- standing mandate: none
- exchange approval gate: unverified  # evidence required before any key
- unprotected position deadline: 15m  # or user choice
- status: research-only until native gate verified, limits exist, API wallet provisioned
```

Ask user: (1) engagement level; (2) if testnet/mainnet, account address. Ask protective-stop standing approval question (SETUP §7). Do not draft a standing mandate.

### 3.4 Five role checks (exact asks + expected results)

After doctor + BTC Opening Bell:

1. **Trading Floor:** `@Market Analyst brief us on BTC.` → timestamped brief with sources.
2. **Trading Floor:** `@Risk Manager assuming equity of 10,000 USD and the current limits, size a hypothetical long BTC with a 1% stop.` → PASS or REJECT with arithmetic and a ticket; note that nothing will be sent.
3. **Trading Floor:** `@Execution Trader what would you need before sending that ticket?` → pre-send checklist including native approval coverage, fresh account capacity and retained pending reservations; refusal to send without exact ticket approval.
4. **DM Trade Reviewer:** `Open today's journal and record that the desk was set up.` → journal entry.
5. **Research Analyst:** one sourced fact about Hyperliquid itself.

### 3.5 Native exchange approval coverage

- Ask user to open **Settings → General → Auto-review** and add an **Ask first** rule for financial actions and commands that call the Hyperliquid **exchange** endpoint.
- Verify native control covers SDK calls, scripts, and direct HTTP via settings or a non-sending approval preview. **Do not** submit a live order to test.
- Record coverage evidence in `desk.md`. If unverified: research-only; no API wallet key; report missing control.
- Chat approval / command-matching hook cannot substitute for this gate.
- ARCHITECTURE: enforcement lives outside conversation; until coverage verified, desk stays research-only without a provisioned key. Grok Bot does not honour a standing mandate (Claude Code hook only).

### 3.6 Architecture reminders (for routing)

- Lifecycle: idea → evidence → risk sign-off → user approval by ticket id → one send → reconciliation → review.
- One writer: Execution Trader → `/exchange`. Others read `/info` / public web.
- Working files under `/workspace/trading-desk/`; repo under `/workspace/hypergrok`.
- Agreement between Bots is not evidence.

## 4. Receipt draft (Desk Lead completes after remaining setup)

Fill after prompt delivery, HyperGrok Floor creation, `desk.md`, doctor, BTC Opening Bell, and role checks.

```markdown
# HyperGrok v1.9.0 setup receipt (draft)

- release / commit: v1.9.0 / 3ee677a57de63c2129da9f297c30e2a778ce620b
- inventory: /workspace/trading-desk/research/bootstrap-team-inventory.md
- setup stayed read-only for keys/orders: [ ] confirmed (no key requested; no order created or sent)

## Bots
| Role | Bot ID | reused/created/manual | Name/Job/Description vs card | Standing-instruction proof |
| --- | --- | --- | --- | --- |
| Desk Lead | 39c93032-a5d5-415f-a0c4-e92650271279 | reuse | Name+Desc OK; Job ___ | delivery-and-pointer / native / pending |
| Market Analyst | 014a6a29-fac4-42d8-a6f6-2289b7131bf6 | reuse | Name+Desc OK; Job ___ | ___ |
| Research Analyst | c765f345-4e25-4711-a4f6-f87ba10bd6de | reuse | Name+Desc OK; Job ___ | ___ |
| Strategist | 478a0224-8919-40eb-8f92-6e18b645bcc3 | reuse | Name+Desc OK; Job ___ | ___ |
| Risk Manager | 7cfb4ef2-46c7-4cd4-95ff-58c339c1fa48 | reuse | Name+Desc OK; Job ___ | ___ |
| Execution Trader | 7f1ef428-1d93-4d32-8012-09f058f8fb3e | reuse | Name+Desc OK; Job ___ | ___ |
| Trade Reviewer | 0def454c-b93f-4c94-a74b-f58342ef99f6 | reuse | Name+Desc OK; Job ___ | ___ |

## Skills (17)
- inventory status: all 17 `template` (Skill-tool body + workflows YAML description matched v1.9.0)
- enabled on Desk Lead: [ ] yes / [ ] pending
- pointer/mismatch: none in inventory

## Trading Floor
- PumpGrok floor preserved (not reused): bdf50cf3-708b-4bf9-b93a-3a6b88071ea2
- HyperGrok Floor ID: ________________
- members (6): DL ___ MA ___ RA ___ ST ___ RM ___ ET ___
- welcome posted: [ ]

## desk.md
- path: /workspace/trading-desk/desk.md
- engagement: research / testnet / mainnet
- account: none / 0x...
- exchange approval gate: unverified / verified (evidence: ___ )
- standing approvals: none / protective stops (date ___ )
- standing mandate: none

## Doctor + Opening Bell
- desk_doctor: ___ passed / ___ warning / ___ failed
- Opening Bell BTC: time ___ Asia/Shanghai; mid ___ ; sources ___
- prior ETH Opening Bell: 2026-12-07T10:53:07.900000Z (mainnet read-only)

## Role checks
1. Market Analyst BTC brief: pass/fail — ___
2. Risk Manager hypothetical size: pass/fail — ___
3. Execution Trader pre-send needs: pass/fail — ___
4. Trade Reviewer journal setup: pass/fail — ___
5. Research Analyst Hyperliquid fact: pass/fail — ___

## Ready sentence
Only if all required checks pass:
The desk is ready. Ask the Desk Lead for a market brief to see it work. When you want to trade with play money, say 'set up a testnet API wallet' and it will walk you through `hyperliquid-setup` step 4.
Otherwise: failed/pending check = ___ ; next safe action = ___.
```

## 5. Artifact index

| Path | Purpose |
| --- | --- |
| `/workspace/trading-desk/research/bootstrap-team-inventory.md` | this report |
| `/workspace/trading-desk/research/prompts/*-system-prompt.txt` | seven delivery bodies |
| `/workspace/trading-desk/research/agent-prompt-inventory.json` | agent hashes/metadata |
| `/workspace/trading-desk/research/skill-native-inventory.json` | skill native comparison detail |
| `/workspace/trading-desk/research/skill-compare-raw.json` | intermediate checkout↔workflows compare |

## 6. Confirmation

- No keys requested, read, or stored.
- No Hyperliquid `/exchange` calls; no orders.
- No mutations under `/workspace/hypergrok` or `/home/box/agent-data/workflows`.
- No Bot/skill/group/routine/memory/profile creates or edits by this inventory.
- PumpGrok Trading Floor left untouched.

