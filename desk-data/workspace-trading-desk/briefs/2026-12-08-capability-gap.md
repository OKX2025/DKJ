# 能力缺口盘点：Hyperliquid / pump.fun / fomo 页面队（2026-12-08）

- 编写：多空界执行助手
- 时间：2026-12-08 12:30–12:45（Asia/Shanghai，UTC+8）
- 依据：`/workspace/trading-desk/page-seat-map.md`、`/workspace/trading-desk/desk.md`（HyperGrok 柜台记录）、`/home/box/trading-desk/desk.md`（PumpGrok 柜台记录）、`/workspace/pumpgrok`、`/workspace/hypergrok`、`/workspace/pumpgrok-setup`、`/workspace/trading-desk/night-review/`、已装技能 `/home/box/sand-data/workflows/`
- 本次动作：只读检查 + 写本报告。**没有**下单、**没有**翻 live 旗、**没有**启动 signer、**没有**读取或写入任何密钥、**没有**改任何技能或群成员。
- 不保证盈利。用户 2026-12-08 约 12:28（UTC+8）说把两个账户交给多空界带队，但这不等于按工单逐笔批准，也不等于 standing mandate；开仓和加仓仍要按工单号经用户批准。

---

## 1. 已就绪 / 阻塞 / 可自学补齐

### 1.1 已就绪

| 项 | 证据 | 说明 |
| --- | --- | --- |
| 页面席位映射 | `page-seat-map.md` §1、§6 | 页面 19 个节点都已映射到现有 Bot；2026-12-08 补齐了 工具 / 质疑 / 合约把关 / 夜班 四席 |
| 群组 | `page-seat-map.md` §3、§6；`desk.md` | 环心调度 `b47e81ee-…`（满 6）、环心扩展 `3ffaf6e5-…`；两个 Trading Floor 都满 6，未改成员 |
| 质疑席操作规程 | `briefs/skeptic-ops.md` | 两条硬理由才 VETO；评分不等于放行；不推翻风控 KILL |
| PumpGrok onboarding（T-11） | `/home/box/trading-desk/fresh-tools/readiness-2026-12-08.md`；本次 `pumpgrok doctor --json` exit 0 | seat_tool_access present（ledger）、rpc_endpoint present（ledger，mainnet-beta:443）；wallet_public_address not-read |
| Hyperliquid 只读数据 | `night-review/hl-*.json`（11:56 UTC+8） | /info 只读可读；无需密钥 |
| Solana 只读数据 | `night-review/sol-*.json`（11:57 UTC+8） | 公共 RPC 可读 |
| HyperGrok 技能内容 | 已装 `desk-*` / `hyperliquid-*` 与 `/workspace/hypergrok/skills` 正文一致 | 差异只在 frontmatter（仓库多 license/metadata 字段）加一个空行 |
| PumpGrok 指针技能 | 27 个指针技能的 Canonical file 都存在 | 如 live-gate-procedure、desk-doctor、risk-audit、jupiter-routing |
| 风控限额（Hyperliquid 侧） | `/workspace/trading-desk/risk-limits.md` v2 | 用户设定：每笔 0.5%、总敞口 2%、日损 -10%、止损必须挂交易所、仅 reduce-only 保护止损常设批准 |

### 1.2 阻塞（不能靠自学解除，或必须由人决定）

1. **PumpGrok 本 release 没有能用的 live 发送路径。** 本次复跑 `uv run pumpgrok run --mode live --once --replay tests/fixtures/replay/smoke` → **exit 3**，6/9 项未满足（见 §2）。`/home/box/trading-desk/operator.toml`：`[live] enabled = false`，notional cap 0.2 SOL。把 `PUMPGROK_CONFIG` 指向该文件后，命令在配置阶段就被拒绝（exit 1）：`live start refused: retyping the wallet allowlist needs an interactive terminal`。
2. **HyperGrok Bot 侧发送路径没打通。** `desk.md`：exchange approval gate unverified；standing mandate none；`hypergrok/docs/STANDING_MANDATE.md` 写明只有 Claude Code 带强制检查，其他运行时（含 Grok Bot）忽略 mandate，一律按工单批准。
3. **API 钱包记录前后不一致。** `/workspace/trading-desk/desk.md` 仍写“No API wallet provisioned”；夜班快照 `night-review/hl-extraAgents.json`（11:56 UTC+8）显示交易所侧已授权 **3 个** API 钱包（dkj-115c94、dkj-379a08、dkj-7105f2，有效期分别到 2027-05-11、2027-02-17、2027-02-17 UTC+8）。`/home/box/trading-desk/desk.md` 已记下这条不一致，并注明本机没有挂载任何 API 钱包私钥。**只能报告，不能据此认为 Bot 可以发送。**
4. **无保护敞口。** HL 现货 UXPL 386.33616（约 10.17 USDC），`frontendOpenOrders` 为 0，没有保护单；`/home/box/trading-desk/desk.md` 记“页面队已在跑（近期 UXPL Long 3x，余额约 $20）”。夜班算的 portfolio day 约 **-6.92%**（手续费约 4.94 USDC，closedPnl 约 -1.31），没到 -10% 日损线。Solana 钱包 AWMiMB9S…UL8b：0.2237 SOL + Token-2022 `4nudep46…pump`（Jesus）3972.47 枚（约 0.57 USD）。
5. **页面实时状态读不到。** 页脚“团队在跑/重连”由浏览器端决定；本地 wheel.log 自 10:18（UTC+8）没有新记录，看板 8787 没在监听。本执行助手没有浏览器，无法确认已登录会话的实时状态。
6. **Finance 连接器** needsAuth（用户当时选择跳过）。

### 1.3 可自学补齐（不需要新密钥、不需要翻 live 旗）

| 缺口 | 现状 | 可自学补法 |
| --- | --- | --- |
| Copy（跟单） | 主力只做分析，不做自动抄单；fomo 7 日/30 日榜在浏览器里常读不到 | 写“跟单观察”规程：只读记录聪明钱地址/榜单，产出 LEAD，不执行；读不到就标 BLIND |
| Setup | 没有独立设置席；登录和私钥只在页面 | 挂首席做就绪清单；不新建管密钥的 Bot |
| fomo 数据源 | 仓库技能和文档里没有 fomo 专门规程（只在 `risk-audit` 里把 “FOMO pressure” 当作不能软化 KILL 的理由） | 页面 JS（`night-review/zdjy-routes.js`）里有 fomo 热池字段 `e.fomo`；可从页面静态代码整理 fomo 席的输入/输出格式 |
| 页面工单格式 | PumpGrok 工单 `SOL-YYYYMMDD-NNN` 要走 Human Approval；页面队没有统一的工单/回执格式 | 新写一份“页面队工单 + 回执”模板（台账保存），把页面执行和 Bot 发送分开记 |
| PumpGrok 风险限额 | `/home/box/trading-desk/risk-limits.md` 标题是 “STARTER — proposed, not approved”，用户规则仍标 “encode after interview” | 只整理成待用户确认的草案；不替用户定值 |
| 本地研究轮停摆 | wheel.log 自 10:18 停；8787 未监听 | 工具席查原因并记档；不重启 signer、不改 live 配置 |

---

## 2. PumpGrok 九项 live 门禁（LIVE_READINESS.md + go_live runbook）

### 2.1 文档定义（`docs/LIVE_READINESS.md` §4、`docs/runbooks/go_live.md`）

| # | 门禁 id | 含义 |
| --- | --- | --- |
| 1 | mode_live | 有效模式是 live，且 `[live] enabled` 为 true |
| 2 | live_enable_env | `PUMPGROK_LIVE_ENABLE=1` |
| 3 | min_paper_days | source=paper 账本事件满 14 天（replay 行不算） |
| 4 | performance_thresholds | paper 行：已平仓 ≥50、profit factor ≥1.2、回撤 ≤0.15 |
| 5 | wallet_allowlist | `[wallet] allowlist` 至少有一个公钥 |
| 6 | notional_cap | 0 < cap ≤ 1 SOL |
| 7 | confirmation_record | `var/live_confirmation.json` 能对上 config hash（本 release 没有校验器） |
| 8 | adapter_registered | 注册了 live adapter |
| 9 | no_active_stop | halt / kill switch / breaker 可读且都未触发 |

go_live runbook：live 启动一律拒绝；`live confirm` 只能由人操作（`--by human:<name>`），而且不会改变有效模式；第 7、8、9 项在本 release 永远不满足。出口例外（RSK-09）：门禁关闭只拒绝新买入，不会困住已有持仓，平仓走 `pumpgrok killswitch flatten`。

### 2.2 本次实测（2026-12-08 约 12:35 UTC+8，默认环境）

```
LIVE GATE: refusing to start in mode=live. 6 of 9 preconditions unmet:
  [ ] 1 mode_live effective mode is live but [live] enabled is not true
  [ ] 2 live_enable_env PUMPGROK_LIVE_ENABLE is not 1
  [ ] 3 min_paper_days 1 of 14 days on source=paper events
  [ ] 4 performance_thresholds closed 0, pf 0.00, dd 0.0 % on source=paper events
  [ ] 5 wallet_allowlist wallet.allowlist is empty; no public key is allowlisted
  [x] 6 notional_cap live.notional_cap_lamports is 1000000000 (ceiling 1 SOL)
  [ ] 7 confirmation_record var/live_confirmation.json missing
  [x] 8 adapter_registered adapter 'signer' registered through the closed registry
  [x] 9 no_active_stop no active stop: halt, kill switch and breakers readable and clear
Fix every unmet line or run in mode=paper. No transaction was attempted.
exit=3
```

### 2.3 文档与实测不一致（要如实记录）

- `LIVE_READINESS.md` 说第 8 项“no live adapter implementation ships in this release”、第 9 项“not readable”。本机实测第 8、9 项都打了 `[x]`。`/workspace/pumpgrok-setup/live-path.md` 解释：注册表里登记的名字是 `signer`，但门禁没开、没有 arm 时不会构造它；live adapter 的 quote/simulate/place 在接通前抛 `NotYetImplemented`。所以第 8 项打勾**不代表**能真实发送。
- 第 5 项：实测（默认环境）说 allowlist 为空；`/home/box/trading-desk/operator.toml` 里写了公钥 `AWMiMB9S…UL8b`，但只有通过 `PUMPGROK_CONFIG` 才会加载。加上该变量后，命令因为需要交互式终端重新输入 allowlist 而在配置阶段被拒绝（exit 1），没走到门禁表。
- 结论：不管哪一种读法，**live 都没开**。已装的 live-gate-procedure 指针技能原文：“This release has no live adapter. `pumpgrok run --mode live` is expected to exit 3. Do not claim live trading is enabled.”

### 2.4 doctor（T-11 后，本次复核）

| 项 | 状态 |
| --- | --- |
| seat_tool_access | present（ledger） |
| rpc_endpoint | present（ledger） |
| wallet_public_address | not-read |
| hmac_confirmation_key | optional absent |
| xai_api_key | optional absent |

doctor 通过只是健康证据，不是 live 授权。

---

## 3. 过期 / 缺失的 desk 技能与脚本（只建议，不改动）

### 3.1 8 个共享 `desk-*` 名字：已装的是 HyperGrok 正文，PumpGrok 指针被覆盖

- 路径：`/home/box/sand-data/workflows/{desk-execution-protocol,desk-incident-response,desk-monitoring,desk-operating-model,desk-post-trade-review,desk-risk-limits,desk-strategy-lab,desk-trade-lifecycle}/SKILL.md`
- 现状：内容与 `/workspace/hypergrok/skills/<同名>` 正文一致；与 `/workspace/pumpgrok/skills/<同名>` 差异很大（115–198 行）。
- PumpGrok 原指针备份在 `/home/box/trading-desk/pumpgrok-skill-backups/*.SKILL.md`（8 个，每个都写着 “When this skill is used, read `/workspace/pumpgrok/skills/<name>/SKILL.md`”）。备份与已装版本不一致。
- 影响：PumpGrok 中文席（首席、风控等）加载这些名字时，读到的是 Hyperliquid 规则。例如 PumpGrok 规范 `desk-monitoring` 是日损 ≥5% 停新单，HyperGrok 日损上限是 -10%。
- **建议（不执行）**：不要把备份恢复回共享名字，否则会破坏 HyperGrok。更稳妥的是 PumpGrok 席在交接里**直接写明规范路径** `/workspace/pumpgrok/skills/<name>/SKILL.md`；如果以后要分开命名，由用户决定，另起新名字（例如 `pumpgrok-desk-monitoring`），不动共享名。

### 3.2 指针技能：27 个都正常

- 其余已装 PumpGrok 技能都是指针，Canonical file 全部存在，没有缺失。

### 3.3 HyperGrok 技能：frontmatter 差异，不算过期

- 已装 `hyperliquid-*`、`hypergrok-bootstrap`、共享 `desk-*` 与仓库只差 frontmatter（仓库有 license/metadata version，例如 hyperliquid-orders 1.2.1）和一个空行，正文相同。不需要处理。

### 3.4 两份 desk.md 记录不一致

- `/workspace/trading-desk/desk.md`（HyperGrok）第 33、62 行：“No API wallet provisioned”。
- `/home/box/trading-desk/desk.md`（PumpGrok）“Night Review 不一致”一节：extraAgents=3，原说法过时，但本机未挂载私钥。
- 建议：由台账在 `/workspace/trading-desk/desk.md` 追加一条更正（只追加，不删原文），写明“交易所侧 3 个 API 钱包授权 ≠ Bot 发送路径可用”。本次没有改。

### 3.5 文档过期：LIVE_READINESS.md 第 8、9 项

- 见 §2.3。建议：在 desk 日志里记“本机实测第 8/9 项为 met，但 live adapter 未接通、exit 3”，不改仓库文档。

### 3.6 人工专用脚本

- `/home/box/trading-desk/fresh-tools/grant-all-once.sh` 标着 “HUMAN-ONLY. Agents must not run this.” T-11 已完成（144/144），不需要再跑。

### 3.7 缺失：页面队规程

- 没有页面队（zdjy.grok.me）的工单、审批、回执规程；没有 fomo 数据规程；Copy 没有观察规程。这些可以作为新文件自学补齐（见 §5）。

---

## 4. GitHub 公开材料（只读）

cursor-github MCP 可用，只做了仓库搜索：

| 仓库 | 要点 |
| --- | --- |
| `galleonlabs/hypergrok-trading-desk`（680★，MIT） | “Hyperliquid trading desk for AI agents: 7 roles, 17 skills and keyless market tools. Research first; execution requires your API wallet and approved tickets.” 即：研究优先，执行要有 API 钱包 **和** 已批准工单。与本柜台边界一致。最后推送 2026-12-02（UTC） |
| `swcstudiospace/PumpGrok`（100★，AGPL-3.0，4 个 open issue） | “Memecoin & Crypto Trading Desk for Grok Bot”。最后推送 2026-12-08 12:22（UTC+8），上游比本地 checkout 新；本次没有拉取或比对 |
| `kingwize1/pumpgrok-desk` | “Visual PumpGrok trading desk (research only). No keys, no live trading.” |
| `buddies2705/awesome-memecoin-trading`（27★） | pump.fun 等 meme 工具清单（终端、狙击、聪明钱追踪、rug 检测、MCP），可作侦察/主力的数据源目录 |
| make.fun “Pump.fun Paper Sprint” 系列（多个 0★ 小仓库） | 都是 **paper-trading** 回放机器人（agent-fun/replay/v2），可作策略回放参考，没有 live 能力 |

user-GitHub-xai：可用，但本次没有另外调用（cursor-github 已覆盖）。没有找到能绕过本柜台门禁的官方材料；公开材料都把真实执行放在人工批准和钱包授权之后。

---

## 5. 接下来 3 个可执行动作（供环心调度）

前提：不需要新密钥，不翻 live 旗，不启动 signer，不动共享 `desk-*` 技能名。

1. **无保护敞口与账户对账（夜班 + 合约把关 + 台账，只读）。** 重新只读拉 HL（clearinghouseState、spotClearinghouseState、frontendOpenOrders、extraAgents、portfolio）和 Solana 余额，核对 UXPL 现货约 10.17 USDC 是否仍无保护单、day 盈亏离 -10% 日损线多远；按 `risk-limits.md` v2（60 分钟无保护期限、只允许 reduce-only 保护止损）写一份“保护建议”草案，存 `/workspace/trading-desk/briefs/`。不发送任何订单；是否在页面挂保护单由页面队按工单处理。
2. **页面队工单 + 回执模板（工具 + 台账 + 质疑）。** 新建 `/workspace/trading-desk/briefs/page-ticket-template.md`（中文）：字段包括工单号、场所（HL / pump.fun / fomo）、标的、方向、规模、止损、风控结论（CLEAR/CONDITIONAL/KILL）、质疑结论（VETO/HOLD/NO_VETO）、用户按工单批准、页面执行回执（时间、成交、tx/订单号）、台账归档。把页面执行和 Bot 发送分开记，杜绝“声称 live 已开”。
3. **补 Copy / fomo 观察规程，并标注 PumpGrok 规范路径（侦察 + 主力 + 工具）。** 新建 `/workspace/trading-desk/briefs/copy-fomo-watch-ops.md`：只读观察聪明钱和 fomo 热池，输出 LEAD，读不到就写 BLIND，不执行跟单。同时在该文件和席位交接里写明：PumpGrok 席读 `/workspace/pumpgrok/skills/desk-*/SKILL.md` 规范文件，HyperGrok 席读已装共享 `desk-*`；不恢复备份。

---

## 6. 一句话阻塞

PumpGrok live 门禁实测 exit 3（6/9 未满足），HyperGrok 没有可用的 Bot 侧发送路径、审批门未验证，所以真金只能走 https://zdjy.grok.me/ 页面已登录会话，而那里的实时状态和审批方式本机读不到，需要在已登录浏览器里确认。
