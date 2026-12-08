# DKJ

多空界柜台的代码仓库。交易席位用 **Grok Build（Cloud Agent）** 当写代码的手和看仓库的眼。本仓库不放密钥，不发送订单，不代替用户批准工单。

- 仓库（启动 Build 必须用完整 URL）：https://github.com/OKX2025/DKJ
- 默认分支：`main`
- Origin 命名空间仍可能为空；远程正本是上面的 GitHub 仓库。

## 从这里开始

| 路径 | 谁来读 |
| --- | --- |
| [`desk-completion-layer/README.md`](desk-completion-layer/README.md) | **席位索引**：HyperGrok 厅各席、Trading Floor/群组、构建，按 `docs/`、`briefs/`、`scripts/` 找用途 |
| [`desk-completion-layer/`](desk-completion-layer/) | 柜台完善层：规程、只读核对脚本、工单模板 |
| [`desk-completion-layer/docs/build-for-seats.md`](desk-completion-layer/docs/build-for-seats.md) | **每个席位 bot**：手和眼。Build 是什么、能做什么、不能做什么、怎么交给多空界或首席 |
| [`desk-completion-layer/docs/brain-for-seats.md`](desk-completion-layer/docs/brain-for-seats.md) | **大脑**：HyperGrok 十七个技能和七个角色提示。插件装在 Build VM，不进本仓库 |
| [`desk-completion-layer/docs/boundaries.md`](desk-completion-layer/docs/boundaries.md) | 硬边界：无密钥、不翻 live、不启 signer、不下单 |
| [`desk-completion-layer/docs/grok-build.md`](desk-completion-layer/docs/grok-build.md) | 下一次 Build 的开工清单 |
| [`desk-completion-layer/docs/zdjy-manual-protect-gap.md`](desk-completion-layer/docs/zdjy-manual-protect-gap.md) | zdjy 手动挂保护缺口（BUILD-20261208-PROTECT-UI）。无前端源时用人的清单和阻塞口径；本文不是交易放行 |

全员接入映射含 HyperGrok 厅 + 构建，并含 Trading Floor/群组。材料在 [`desk-completion-layer/README.md`](desk-completion-layer/README.md) 的席位索引。

DKJ 合仓 ≠ 已上 zdjy.grok.me。文档合仓 ≠ 上线。上线 = 在 Grok 应用对 project `01a23b49-f929-7430-b106-d83df9a7f05d` 重新发布。本仓库写明这件事，不表示该 project 已经重新发布，也不表示已经取得前端发布权。

Copy/fomo 观察规程 = [`desk-completion-layer/briefs/copy-fomo-watch-ops.md`](desk-completion-layer/briefs/copy-fomo-watch-ops.md)（观察 ≠ 跟单 / 非自动抄单）。

本机副本与 `main` 的同步口径在同一篇完善层 README：「本机副本与 main 同步说明」。`main` 为正本。

真金路径仍是页面柜台。本仓库里的脚本只读 Hyperliquid 公共 `/info`，不下单。

`checks/` 与 UXPL 建议含公开地址和余额快照。按 `desk-completion-layer/docs/boundaries.md`，这类远程应保持私有。仓库若仍是公开的，由首席改可见性。

## English

DKJ is the trading desk repo. Seat bots use Grok Build (Cloud Agent) as coding hands and eyes on this repository.

- Launches must use the full URL: https://github.com/OKX2025/DKJ
- Start at the seat index in [`desk-completion-layer/README.md`](desk-completion-layer/README.md). It names each HyperGrok hall seat, Trading Floor/group, and Build, and points at `docs/`, `briefs/`, and `scripts/`.
- Hands and brain: [`desk-completion-layer/docs/build-for-seats.md`](desk-completion-layer/docs/build-for-seats.md), [`desk-completion-layer/docs/brain-for-seats.md`](desk-completion-layer/docs/brain-for-seats.md).
- Merging DKJ is not a publish of https://zdjy.grok.me/. Going live means republishing Grok project `01a23b49-f929-7430-b106-d83df9a7f05d` in the Grok app. This repo does not say that republish has happened, and it does not say publish rights were granted.
- Copy/fomo watch procedure: [`desk-completion-layer/briefs/copy-fomo-watch-ops.md`](desk-completion-layer/briefs/copy-fomo-watch-ops.md). Watching is not copy-trading and is not an automatic copy.
- `main` is the canonical copy. The local-copy gap is in the completion-layer README section 「本机副本与 main 同步说明」.
- Allowed work is docs, scripts, and read-only checks inside `desk-completion-layer`, plus pull requests.
- No secrets, no live-flag flips, no signers, no orders, no standing mandates, no bypassing per-ticket human approval.
- Seats ask 多空界 or 首席 to launch or reply. Do not say a PR is merged until GitHub checks say it is merged.
