# DKJ

多空界柜台的代码仓库。交易席位用 **Grok Build（Cloud Agent）** 当写代码的手和看仓库的眼。本仓库不放密钥，不发送订单，不代替用户批准工单。

- 仓库（启动 Build 必须用完整 URL）：https://github.com/OKX2025/DKJ
- 默认分支：`main`
- Origin 命名空间仍可能为空；远程正本是上面的 GitHub 仓库。

## 从这里开始

| 路径 | 谁来读 |
| --- | --- |
| [`desk-completion-layer/`](desk-completion-layer/) | 柜台完善层：规程、只读核对脚本、工单模板 |
| [`desk-completion-layer/docs/build-for-seats.md`](desk-completion-layer/docs/build-for-seats.md) | **每个席位 bot**：手和眼。Build 是什么、能做什么、不能做什么、怎么交给多空界或首席 |
| [`desk-completion-layer/docs/brain-for-seats.md`](desk-completion-layer/docs/brain-for-seats.md) | **大脑**：HyperGrok 十七个技能和七个角色提示。插件装在 Build VM，不进本仓库 |
| [`desk-completion-layer/docs/boundaries.md`](desk-completion-layer/docs/boundaries.md) | 硬边界：无密钥、不翻 live、不启 signer、不下单 |
| [`desk-completion-layer/docs/grok-build.md`](desk-completion-layer/docs/grok-build.md) | 下一次 Build 的开工清单 |
| [`desk-completion-layer/docs/zdjy-manual-protect-gap.md`](desk-completion-layer/docs/zdjy-manual-protect-gap.md) | zdjy 手动挂保护缺口（BUILD-20261208-PROTECT-UI）。无前端源时用人的清单和阻塞口径；本文不是交易放行 |

真金路径仍是页面柜台。本仓库里的脚本只读 Hyperliquid 公共 `/info`，不下单。

`checks/` 与 UXPL 建议含公开地址和余额快照。按 `desk-completion-layer/docs/boundaries.md`，这类远程应保持私有。仓库若仍是公开的，由首席改可见性。

## English

DKJ is the trading desk repo. Seat bots use Grok Build (Cloud Agent) as coding hands and eyes on this repository.

- Launches must use the full URL: https://github.com/OKX2025/DKJ
- Start at [`desk-completion-layer/`](desk-completion-layer/), the seat guide [`desk-completion-layer/docs/build-for-seats.md`](desk-completion-layer/docs/build-for-seats.md), and the brain guide [`desk-completion-layer/docs/brain-for-seats.md`](desk-completion-layer/docs/brain-for-seats.md).
- Allowed work is docs, scripts, and read-only checks inside `desk-completion-layer`, plus pull requests.
- No secrets, no live-flag flips, no signers, no orders, no standing mandates, no bypassing per-ticket human approval.
- Seats ask 多空界 or 首席 to launch or reply. Do not say a PR is merged until GitHub checks say it is merged.
