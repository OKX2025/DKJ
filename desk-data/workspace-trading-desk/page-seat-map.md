# 自动交易多空界：页面席位 → 现有 Bot 映射

- 日期：2026-12-08（Asia/Shanghai，UTC+8）
- 页面：https://zdjy.grok.me/（浏览器 UI；页面席位 **不是** Grok Agent）
- 本文件是路由归属。2026-12-08 已新建群「环心调度」`b47e81ee-84b5-4b54-9f45-8f6348c8b4c0`（多空界、离场、舆情、信号、台账），并通知首席；**未新建席位**，两个 Trading Floor 成员未改。
- 映射原则：优先已有中文 PumpGrok 席；没有合适中文主人时，才暂挂英语 HyperGrok 席，或列入「缺口」。同一现有 Bot 可对应多个页面节点。

页面上实际有两套名单，应对齐看待：

1. 环上可见简称（2026-12-08 截图，连环心共 19 个节点）：Chief、Setup、Scanner、Auditor、Holders、Copy、Social、Wallets、Analyst、Sizer、Guard、Perps、Exec、Scribe、Routine、Night、Commands、Tools，环心为 `GROK · 调度`。
2. 前端花名册 18 席全称：Chief、Setup、Scanner、Auditor、Holder Watch、Copy、Social、Smart Wallets、Analyst + Skeptic、Sizer + Executor、Guard、Perps Read、Perps Exec、Scribe、Routines、Night Review、Commands、Fresh Tools。
3. 固定交接（14 席 + 环心，页脚也写着）：Setup → Scanner → Auditor → Holders → Copy → Social → Wallets → Analyst → Sizer → Guard → Perps → Exec → Scribe → Routine → 环心。Chief / Night / Commands / Tools 在环上，但不在这条 14 步交接里。

---

## 1. 映射表

| 页面席位 | 接入现有 Bot | agent id | 说明 |
| --- | --- | --- | --- |
| 环心（GROK · 调度） | 多空界 | `3b8bf2be-6a00-4bcc-905e-1d230294ea10` | 本 Bot / 主路由。页面环心调度两户与整队；私钥只留在页面，不进聊天。 |
| Chief | 首席 | `7d143207-b2dc-431d-816f-050c67641349` | 花名册第 1 席。页面由 Chief 先看两户余额与持仓再往下交；与「唯一调度、不下单、不持密钥」一致。英语 Desk Lead（`39c93032-a5d5-415f-a0c4-e92650271279`）是平行的 HyperGrok 台长，不作为本页主映射。 |
| Setup | 首席 | `7d143207-b2dc-431d-816f-050c67641349` | 14 步交接的起点，表示账户/上限/开工就绪。流程门可挂首席；**登录与私钥仍只在页面完成**，现有 Bot 都不应接管密钥。不是独立「设置席」。 |
| Scanner | 侦察 | `c253498c-0041-42cb-a9b4-29985ed0877f` | 职责几乎一一对应：扫 pump.fun / fomo 等新池，看流动性、持有人、前十集中度、成交、新买家。 |
| Auditor | 风控 | `183f0ffd-1af9-4c65-8a28-9edea1bbc645` | 页面查冻结、增发、前十持仓，链上无数据不算通过。对应风控失败即关闭清单（铸币/冻结、蜜罐、集中度等），只出 CLEAR / CONDITIONAL / KILL。跑路监控是入场后监视，不作为 Auditor 主映射。 |
| Holders（Holder Watch） | 主力 | `ba3fd844-b288-47f2-97d1-9ed7153bb558` | 持仓质量、持有人结构与资金流向，正好是主力的聪明钱分析席。 |
| Copy | 主力（部分） | `ba3fd844-b288-47f2-97d1-9ed7153bb558` | 页面是跟单/榜单观察（fomo 7 日、30 日榜在浏览器里经常读不到）。现有席位里只有主力最接近，但主力只分析、不执行自动抄单。见「缺口」。 |
| Social | 舆情 | `46df6bed-3b36-42a3-af0a-0475556adc9a` | 社交热度与叙事，对应舆情（自然热度 vs 协调/付费推广）。舆情目前只在 DM，不在 PumpGrok Trading Floor。 |
| Wallets（Smart Wallets） | 主力 | `ba3fd844-b288-47f2-97d1-9ed7153bb558` | 聪明钱地址与钱包簇，属主力本职。侦察也会把「聪明钱不足 3 个」写成跳过条件，但不改主映射。 |
| Analyst（Analyst + Skeptic） | 信号 + 质疑 | 信号 `9e37b468-f88c-45a0-81ad-f76b99f3f475`；质疑 `b33e7bb5-ed76-47d0-9b71-c26f1aa0adbf` | Analyst 侧→信号；Skeptic 侧→质疑（2026-12-08 新建）。两条硬理由否决走质疑，风控 KILL 仍是最高安全权。 |
| Sizer（Sizer + Executor 的规模侧） | 风控 | `183f0ffd-1af9-4c65-8a28-9edea1bbc645` | 按限额定仓。风控掌握 desk-risk-limits；狙击只在放行且用户按工单号批准后准备买入。Executor 一侧见下一行 Exec，不在此重复挂狙击。 |
| Guard | 跑路监控 | `4d0e1a23-d08a-45ab-b3cf-759c61652608` | 盯两户尚未平掉的仓、入场后安全监视。跑路监控只报警、不单独平仓。真正卖出侧是离场（`f7e00048-9810-4f3c-aa50-3f96090f9dbd`），作为 Guard 的平仓对手席，不抢主映射。 |
| Perps（Perps Read） | 合约把关 | `da732099-cbe4-45e9-9a39-e32194cefac0` | 2026-12-08 新建中文合约把关。英语 Risk Manager 仍可作平行参考，非本页主映射。 |
| Exec（Perps Exec / Executor） | 狙击 + Execution Trader | 狙击 `2a94a36f-89fc-4c05-9822-42fb7cee5b96`；Execution Trader `7f1ef428-1d93-4d32-8012-09f058f8fb3e` | 页面执行分成两边：Solana / pump 下单挂狙击（唯一可准备买入的中文席）；Hyperliquid 合约执行挂 Execution Trader。环心仍是调度，不替代这两席下单。 |
| Scribe | 台账 | `9b760d8f-0259-47a2-b337-0f1265b80a30` | 每一轮交接写入记录，对应台账（日志、复盘、盈亏、日报周报）。台账目前只在 DM。英语 Trade Reviewer（`0def454c-b93f-4c94-a74b-f58342ef99f6`）是 HyperGrok 复盘、同样只走 DM，不作为本页主映射。 |
| Routine（Routines） | 侦察（部分） | `c253498c-0041-42cb-a9b4-29985ed0877f` | 页面日程/节拍（Scanner 约 15 分钟一扫等）。现有节奏最接近侦察的定时发现。Exit 等持仓节拍仍归离场 / 跑路监控。没有独立的值班/日程席。 |
| Night（Night Review） | 夜班 | `b5548bf0-ff4d-4c31-b005-352490074562` | 2026-12-08 新建。隔夜值守；台账仍做正式复盘。 |
| Commands | 多空界 | `3b8bf2be-6a00-4bcc-905e-1d230294ea10` | 环心对外指令与路由。柜台流程指令仍由首席执行，不另建「命令席」。 |
| Tools（Fresh Tools） | 工具 | `b6fc9e51-63b3-4547-b24e-17d3d0b76797` | 2026-12-08 新建。工具与技能就绪检查，不下单。 |

---

## 2. 缺口

下列页面节点没有足够对口的现有主人。此处只记缺口，**不把尚未创建的中文席写成已存在**。

已于 2026-12-08 补齐（见 §6）：Tools→工具；Skeptic→质疑；Perps Read→合约把关；Night→夜班。

仍存部分缺口：

1. **Copy（部分）**：主力可以看聪明钱，但不能当成自动抄单执行席。若页面要真正跟单下单，现有团队接不住。
2. **Setup（部分）**：没有独立设置席。就绪检查可挂首席，但私钥登录必须留在页面，不能为了「补 Setup」去造一个管密钥的 Bot。

---

## 3. 建议群组

频道上限 6 人。现有两个 Trading Floor 都已满员，**保持不动**，不要把两套席位混进同一个 6 人厅。页面路由用现有 Bot 再拆，如下。

### 已有厅（不要改成员）

1. **PumpGrok Trading Floor** `bdf50cf3-708b-4bf9-b93a-3a6b88071ea2`（已满 6）
   - 首席 `7d143207-b2dc-431d-816f-050c67641349`
   - 侦察 `c253498c-0041-42cb-a9b4-29985ed0877f`
   - 风控 `183f0ffd-1af9-4c65-8a28-9edea1bbc645`
   - 主力 `ba3fd844-b288-47f2-97d1-9ed7153bb558`
   - 狙击 `2a94a36f-89fc-4c05-9822-42fb7cee5b96`
   - 跑路监控 `4d0e1a23-d08a-45ab-b3cf-759c61652608`

2. **HyperGrok Trading Floor** `796d9d93-6eef-46a8-aec1-5b287467187d`（已满 6）
   - Desk Lead `39c93032-a5d5-415f-a0c4-e92650271279`
   - Market Analyst `014a6a29-fac4-42d8-a6f6-2289b7131bf6`
   - Research Analyst `c765f345-4e25-4711-a4f6-f87ba10bd6de`
   - Strategist `478a0224-8919-40eb-8f92-6e18b645bcc3`
   - Risk Manager `7cfb4ef2-46c7-4cd4-95ff-58c339c1fa48`
   - Execution Trader `7f1ef428-1d93-4d32-8012-09f058f8fb3e`

### 建议新建（仅现有 Bot，且都是目前厅外的席）

3. **环心调度** `b47e81ee-84b5-4b54-9f45-8f6348c8b4c0`（已建，5 人，第六席空）
   - 多空界 `3b8bf2be-6a00-4bcc-905e-1d230294ea10`（环心 / Commands）
   - 离场 `f7e00048-9810-4f3c-aa50-3f96090f9dbd`
   - 舆情 `46df6bed-3b36-42a3-af0a-0475556adc9a`
   - 信号 `9e37b468-f88c-45a0-81ad-f76b99f3f475`
   - 台账 `9b760d8f-0259-47a2-b337-0f1265b80a30`

第六席不建议自动塞英语 Trade Reviewer（`0def454c-b93f-4c94-a74b-f58342ef99f6`，HyperGrok 复盘，现为 DM）。若产品允许同一 Bot 进两个厅，再考虑把首席同时加入此厅；本次不假定可以，也不创建新席来填这个空位。

页面 Solana 主链路（侦察 / 风控 / 主力 / 狙击 / 跑路监控 / 首席）已经在 PumpGrok 厅；Hyperliquid 主链路已经在 HyperGrok 厅。环心调度厅只是把现在散落在 DM 的中文席和环心放在一起，方便页面路由，不是第三套交易团队。

---

## 4. 两个 Trading Floor 的成员核实

来源：`/home/box/sand-data/agents/<floor-id>/group.json`，并与 `/home/box/trading-desk/desk.md`、`/workspace/trading-desk/desk.md` 交叉核对。不是从产品群聊 UI 现场点开的成员列表，但本地 group.json 与柜台记录一致。

- `bdf50cf3-708b-4bf9-b93a-3a6b88071ea2`（Trading Floor，PumpGrok）：首席、侦察、风控、主力、狙击、跑路监控（上表 6 个 id）。离场、舆情、信号、台账 **不在厅内**，柜台记录为 DM。
- `796d9d93-6eef-46a8-aec1-5b287467187d`（Trading Floor，HyperGrok）：Desk Lead、Market Analyst、Research Analyst、Strategist、Risk Manager、Execution Trader（上表 6 个 id）。Trade Reviewer **不在厅内**，柜台记录为仅 DM。

---

## 5. 下一步（一行）

已完成：映射 + 环心调度群 + 四席补齐（工具 / 质疑 / 合约把关 / 夜班）。两个 Trading Floor 未改员。Copy / Setup 仍不必单独立席；环心扩展群若尚未建齐，由多空界确认成员。

---

## 6. 2026-12-08 补席与带队（多空界）

用户要求环心调度由多空界接管，补齐缺口席，带领团队协作自动交易。

已新建中文席（此前缺口）：
- 工具 `b6fc9e51-63b3-4547-b24e-17d3d0b76797` ← Fresh Tools
- 质疑 `b33e7bb5-ed76-47d0-9b71-c26f1aa0adbf` ← Skeptic
- 合约把关 `da732099-cbe4-45e9-9a39-e32194cefac0` ← Perps Read
- 夜班 `b5548bf0-ff4d-4c31-b005-352490074562` ← Night Review

群组：
- 环心调度 `b47e81ee-84b5-4b54-9f45-8f6348c8b4c0`：原 5 人 + 夜班（满 6）
- 环心扩展（新建）：多空界、工具、质疑、合约把关

映射覆盖更新：Tools→工具；Skeptic→质疑；Perps Read→合约把关；Night→夜班。私钥仍只在页面。

| 构建 | Build 技术席 | Grok Build / CloudAgent on OKX2025/DKJ；页面与工具卡点补丁 |

| 构建 | Build 技术席 | `7cb83e32-c88a-4cba-a63b-07f5e10939c2` | Grok Build / CloudAgent → OKX2025/DKJ；页面与工具卡点补丁；不下单不持钥 |

---

## 7. 全员接入（2026-12-08 14:49 Asia/Shanghai）

用户书面：团队所有 Bot 全部接入 https://zdjy.grok.me，包括 Trading Floor 与群组。

standing：
- 真金面唯一 = https://zdjy.grok.me/
- PumpGrok Trading Floor `bdf50cf3-708b-4bf9-b93a-3a6b88071ea2` 与 HyperGrok Trading Floor `796d9d93-6eef-46a8-aec1-5b287467187d` 均服务该页（不再当旁路平行台）
- 环心调度 `b47e81ee-84b5-4b54-9f45-8f6348c8b4c0`、环心扩展 `3ffaf6e5-a51a-4b5a-a5df-67cb6575babb` 为页面群组
- 环心扩展现成员：多空界、工具、质疑、合约把关、构建、Trade Reviewer（满 6）
- HyperGrok 英语席为页面 HL 平行支持：Desk Lead / Market Analyst / Research Analyst / Strategist / Risk Manager / Execution Trader / Trade Reviewer
- 映射≠前端已改；不通交 Build（DESK-SYNC / DEPLOY）

