# Night Review 首轮体检 — 2026-12-08 11:56–11:58 Asia/Shanghai (03:56–03:58 UTC)

结论：两边交易所/链只读连通正常；HL 无 perp 仓、无挂单；HL 有现货 UXPL 敞口约 10.17 USDC（无保护单）；HL「day」窗口净值 -6.9%（未触 -10% 日损停）；Solana 钱包有一笔小额 pump 代币 Jesus ≈0.57 USD；PumpGrok 本地研究流水线自 10:18 起无新日志，本地看板 8787 未在监听；页面页脚状态为浏览器端，本地无「页脚停跑」证据。

## HL 0x52C15ba2…d658 (11:56:26 CST)
- userAbstraction: unifiedAccount → 以 spotClearinghouseState 为准
- clearinghouseState: accountValue 0.0, perp positions 0
- frontendOpenOrders: 0
- spot: USDC 10.22415963; UXPL 386.33616 (mark 0.026333 ≈ 10.1734, entryNtl 10.19987275); HYPE 0.005 (≈0.2931); 其余粉尘
- 标记后合计 ≈ 20.7005（与 portfolio 20.700434 一致）
- portfolio day（起点 12-07 10:00 CST）: 22.239047 → 20.700434, pnl -1.538613 (-6.92%)
- 窗口内成交 48 笔, closedPnl 合计 -1.31164, 手续费合计 4.93643（QONE 买入手续费 2.84）
- 资金/账本更新: 0
- extraAgents: 3 个已授权 API 钱包 (dkj-115c94, dkj-379a08, dkj-7105f2)，desk.md 记录「No API wallet provisioned」— 不一致

## Solana AWMiMB9S…UL8b (11:57 CST)
- SOL 0.223666283
- SPL: 3 个账户，余额均 0
- Token-2022: 4nudep46…pump (Jesus / So Did Jesus) 3972.466724，DexScreener pumpswap 价 0.0001431 USD ≈ 0.57 USD，池流动性 ≈31.2k USD
- 最近链上交易 2026-12-07 03:57:56 CST

## PumpGrok
- ledger.sqlite: events 5（均为 12-07 paper JournalNote 工单 SOL-…-001..005）, snapshots 0, strategy_state 0
- var/desk/KILLSWITCH 不存在；`pumpgrok state status --seat chief` → permission_denied (not_operator_approved)
- operator.toml: [live] enabled = false, cap 0.2 SOL
- hermes: ~/.hermes 不存在；cron jobs.yaml 仅 chief-pickup enabled，其余 false
- wheel.log 最后记录 2026-12-08T10:18:19+08:00；本地看板 http://127.0.0.1:8787 连接失败

## 页面 zdjy.grok.me
- HTTP 200（静态前端）；页脚看门狗文字「团队在跑/团队重连/链路在线/正在重连」由浏览器运行时决定，未登录、未打开浏览器，无法读取实时状态
