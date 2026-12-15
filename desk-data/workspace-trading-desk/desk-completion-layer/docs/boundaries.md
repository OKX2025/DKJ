# 边界说明（多空界柜台完善层）

本层是规程和只读核对工具，**不是交易系统**。以下边界对所有席位和所有后续 Grok Build 迭代都有效。

## 1. 硬边界

| # | 边界 | 说明 |
| --- | --- | --- |
| 1 | **不提交密钥** | 私钥、助记词、API secret、页面登录信息都不进仓库、CI、环境变量、文档示例或聊天。`.gitignore` 忽略 `.env`、钱包、助记词等 |
| 2 | **不翻 live** | 不改 PumpGrok `[live] enabled`、不设 `PUMPGROK_LIVE_ENABLE`、不写 live 确认记录。PumpGrok 本 release 没有可用的 live 发送路径，`pumpgrok run --mode live` 预期 exit 3 |
| 3 | **不启动 signer** | 不启用任何签名器或 live adapter |
| 4 | **不下单** | 本层脚本只向 Hyperliquid 公共 `https://api.hyperliquid.xyz/info` 发只读请求，不调用 `/exchange` |
| 5 | **主网开仓需用户按工单批准** | 开仓、加仓、提高杠杆，以及任何可能增大敞口的动作，都要用户在对话里按工单号批准。常设批准只覆盖 reduce-only 保护止损（且只适用于可减的永续仓） |
| 6 | **不保证盈利** | 本层不给收益承诺，也不把任何评分、线索当放行 |

## 2. 记录与措辞

- 页面执行回执和 Bot 发送记录分开写（见 `briefs/page-ticket-template.md`）。
- 没有交易所回读或门禁证据时，不写“live 已开”“已自动发送”。
- 交易所侧的 API 钱包授权（extraAgents）只说明授权存在，不说明本机可以发送。
- 读不到的数据写 BLIND，不用旧数据冒充。

## 3. 私钥与钱包交接

- 页面柜台的 EVM / SOL 登录只在页面上由用户本人完成，密钥只留在页面。
- Hyperliquid 若将来要让 Bot 发送，只接受用户通过安全秘密存储提供的 trade-only API 钱包；本层不配置、不索取。

## 4. 仓库可见性

- `checks/` 和 UXPL 建议里含公开地址与余额快照。若以后建立远程仓库，保持**私有**，不要推到公开远程。
