# 用 Grok Build 迭代本层

本文件说明之后如何用 Grok Build（Cloud Agent）继续完善本层。远程正本在 GitHub 仓库根目录的 `desk-completion-layer/`（https://github.com/OKX2025/DKJ）。柜台盒子上的副本路径可能仍是 `/workspace/trading-desk/desk-completion-layer/`。各席位怎么交接见 `docs/build-for-seats.md`。

## 1. 现状：GitHub DKJ 是远程仓库

GitHub 仓库 **https://github.com/OKX2025/DKJ** 已经可以访问，是本层的远程仓库（remote home）。默认分支是 `main`。本层在仓库里的路径是仓库根目录下的 `desk-completion-layer/`。

启动 Grok Build / Cloud Agent 时必须使用完整 URL：`https://github.com/OKX2025/DKJ`。不要只写 `DKJ` 或组织名。

Origin 命名空间仍可能是空的。此前本账号没有可用命名空间（Build 代理 bc-9436f0f5 三次 `create-repo` 都返回 “Origin can't set up a personal namespace for this account”，`list_namespaces` 为空）。不要等 Origin，也不要另建第二套远程，除非首席明确要求。

`checks/` 和 UXPL 建议里有公开地址与余额快照。`docs/boundaries.md` §4 要求这类远程保持**私有**。本仓库当前若仍是公开的，由首席改可见性；Build 不改仓库设置。

席位交接（允许、禁止、工单号、合并以检查为准）见 `docs/build-for-seats.md`。

## 2. 借用的公开 HyperGrok 思路

来源：公开仓库 `galleonlabs/hypergrok-trading-desk` 的 `docs/hyperliquid-grok-build.md`。本仓库不搬运技能树。社区插件装在 Build VM 的 `~/.grok/`，不进本仓库；安装原文和加载顺序见 `docs/brain-for-seats.md`。借用的边界是：

- “starts read-only on public market data”：先用公共行情做研究。
- “sends an order only for a ticket you approve by id with a trade-only API wallet you provide”：真要下单，也要按工单号批准，并且只用只能交易、不能提款的 API 钱包。
- “A standing mandate is not honoured in Grok Build”：Grok Build 不执行 standing mandate，每笔发送仍要按工单号批准。

以上都不是实盘授权。

## 3. 下一次 Grok Build 开工清单

1. 先读本层 `docs/boundaries.md` 和 `docs/brain-for-seats.md`。Build 会话先加载 `desk-operating-model`，再加载其余 HyperGrok 技能和七个角色提示。不把整棵树拷进本仓库。确认不碰密钥、不翻 live、不启动 signer、不下单，也不把 standing mandate 当成批准。
2. 读 `/workspace/trading-desk/briefs/2026-12-08-capability-gap.md`，确认要补的缺口是否仍存在。
3. 只在本层目录内改文件；不搬运上游 HyperGrok / PumpGrok 代码；不动共享 `desk-*` 技能名。
4. 改完运行只读自检：

   ```bash
   python3 scripts/readonly_hl_spot_check.py 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658 > checks/<日期-时间>-hl-spot-openorders.json
   echo $?
   ```

5. 检查 `.gitignore` 是否仍忽略 `.env`、钱包、助记词和 `briefs/filled/` 内容：

   ```bash
   git check-ignore -v .env wallet.json briefs/filled/ticket.md
   ```

6. 在报告里写清：改了什么、自检关键数字、哪些仍需用户或页面处理。不要联系或代替用户做批准。

## 4. 可继续补的方向（只建议）

- zdjy 手动挂保护：本仓库没有 zdjy 前端源。缺口、人工操作清单和阻塞口径在 `docs/zdjy-manual-protect-gap.md`（工单 BUILD-20261208-PROTECT-UI）。前端源进入 Build 能读的仓库之前，不写 reduce / 保护卖入口方案，也不要 Build 代挂保护。
- 在只读脚本里加 `historicalOrders` 摘要，用来发现“交易所侧有执行方在反复下单”的情况（本次 12:51 HXMR 换仓就是这样发现的）。加之前先确认不扩大到任何写接口。
- 把页面工单模板做成台账可直接追加的空白表。
- 远程正本已是 GitHub https://github.com/OKX2025/DKJ 。Origin 仍可能为空，不要另建仓库。席位交接见 `docs/build-for-seats.md`。可见性仍按 `docs/boundaries.md` §4，由首席保持或改为私有。
