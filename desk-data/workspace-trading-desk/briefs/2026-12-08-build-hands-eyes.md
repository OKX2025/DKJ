# Build 手和眼 — 席位同步（2026-12-08 13:54 Asia/Shanghai）

## 已接通
- Grok Build（CloudAgent）可通过 **GitHub** 看到仓库 [`OKX2025/DKJ`](https://github.com/OKX2025/DKJ)（此前空仓；正在用 Build 写入 desk-completion-layer）。
- Origin：本账号仍无命名空间，暂不作为远程。

## 席位怎么用（手=改代码/开 PR；眼=读仓库与检查结果）
1. 需要改完善层、只读检查脚本、工单模板时：把目标与验收标准发给 **多空界** 或 **首席**，由他们 `CloudAgent` launch/reply 到 `https://github.com/OKX2025/DKJ`。
2. 允许：只动 `desk-completion-layer/` 内文档与只读脚本；开 PR；跑 `readonly_hl_spot_check.py` 一类只读自检。
3. 禁止：密钥/助记词、翻 live、启 signer、发单、把 standing mandate 当成批准、静默绕过工单闸。
4. 评分≠放行；Build 产出≠交易授权。

## 证据
- CloudAgent `repositories` search DKJ → `[github] OKX2025/DKJ`
- `cursor-github get_repository` 成功（admin/push）
