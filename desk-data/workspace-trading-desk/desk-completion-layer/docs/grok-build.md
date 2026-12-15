# 用 Grok Build 迭代本层

本文件说明之后如何用 Grok Build（Cloud Agent）继续完善 `/workspace/trading-desk/desk-completion-layer/`。

## 1. 现状：Origin 命名空间

Origin 本账号目前没有可用的命名空间（Build 代理 bc-9436f0f5 三次 `create-repo` 都返回 “Origin can't set up a personal namespace for this account”，`list_namespaces` 为空），所以没有远程仓库和 PR；本层文件落在本机 `/workspace/trading-desk/desk-completion-layer/`。

## 2. 借用的公开 HyperGrok 思路

来源：公开仓库 `galleonlabs/hypergrok-trading-desk` 的 `docs/hyperliquid-grok-build.md`（只借用边界，不安装插件，不搬运技能树）：

- “starts read-only on public market data”：先用公共行情做研究。
- “sends an order only for a ticket you approve by id with a trade-only API wallet you provide”：真要下单，也要按工单号批准，并且只用只能交易、不能提款的 API 钱包。
- “A standing mandate is not honoured in Grok Build”：Grok Build 不执行 standing mandate，每笔发送仍要按工单号批准。

以上都不是实盘授权。

## 3. 下一次 Grok Build 开工清单

1. 先读本层 `docs/boundaries.md`，确认不碰密钥、不翻 live、不启动 signer、不下单。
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

- 在只读脚本里加 `historicalOrders` 摘要，用来发现“交易所侧有执行方在反复下单”的情况（本次 12:51 HXMR 换仓就是这样发现的）。加之前先确认不扩大到任何写接口。
- 把页面工单模板做成台账可直接追加的空白表。
- 若 Origin 命名空间可用，再由用户命名并创建**私有**仓库，把本层推上去。
