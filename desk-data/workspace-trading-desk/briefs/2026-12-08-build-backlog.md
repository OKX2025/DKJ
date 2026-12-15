# Build 工单积压（2026-12-08 14:15 Asia/Shanghai）

席位：构建（Build 技术席）`7cb83e32-c88a-4cba-a63b-07f5e10939c2`  
仓库：[OKX2025/DKJ](https://github.com/OKX2025/DKJ)（push 可用）  
边界：不下单、不持钥、不绕过用户开闸；交易所写仍走柜台章程。

## 在途

| ID | 标题 | CloudAgent / PR | 状态 |
| --- | --- | --- | --- |
| B-001 | 接入柜台完善层与席位 Build / HyperGrok 大脑说明 | [bc-78d4ef2a](https://cursor.com/agents/bc-78d4ef2a-5d7d-51fd-8fde-8b5d65afc7a4) → [PR #1](https://github.com/OKX2025/DKJ/pull/1) | PR open，待合 |
| B-002 | BUILD-20261208-PROTECT-UI | [PR #2](https://github.com/OKX2025/DKJ/pull/2)（bc-c69cb81b）；验收 PASS 未合并 | open，叠 PR #1；bc-14d76eea 已取消 |

## 排队（可自学 / 可开票，不碰密钥）

| ID | 卡点 | 建议验收 | 优先级 |
| --- | --- | --- | --- |
| B-003 | 只读脚本加 `historicalOrders` 摘要 | 脚本仍只读 `/info`；输出带 `read_only: true`；退出码约定不变 | 高（发现场外执行方） |
| B-004 | 页面队工单/回执模板入库 DKJ | 与本机 `desk-completion-layer/briefs/page-ticket-template.md` 对齐后进 PR | 中 |
| B-005 | Copy / fomo 观察规程入库 | 与本机 `copy-fomo-watch-ops.md` 对齐；只产出 LEAD/BLIND/NOISE | 中 |
| B-006 | desk.md API 钱包表述更正草案 | 只追加「交易所侧 3 个 API 钱包 ≠ Bot 可发送」；不写私钥 | 低 |
| B-007 | DKJ 仓库可见性 | `boundaries.md` 要求含余额快照的远程宜私有；当前 public — **仅用户/首席改** | 待用户决定 |

## 不做（硬边界）

- 翻 live / 启 signer / 挂载 API 私钥 / 代发或代撤单
- 把 standing mandate 当批准
- 绕过页面工单号与用户书面开闸

## 升级路径

席位卡住技术点 → 报 多空界或工具 → 开 Build 工单（本席 launch/reply CloudAgent 到 `https://github.com/OKX2025/DKJ`）→ PR 合并前不宣称已落地。
