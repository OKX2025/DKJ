# Build 大脑 — 席位同步（2026-12-08 13:57 Asia/Shanghai）

## 官方 vs 社区
- **官方 Grok Build**：Cursor/Grok Bot 的 CloudAgent（本台已连 GitHub `OKX2025/DKJ`）。
- **HyperGrok for Grok Build**：社区插件 `galleonlabs/hypergrok-trading-desk@v1.10.2`（非 xAI 官市），给 Build 会话装 17 技能 + 7 角色提示，当作「大脑」。

## 三件套
| 件 | 含义 | 怎么用 |
| --- | --- | --- |
| 眼 | 读仓位/行情/仓库/检查 | 夜班·跑路监控·只读脚本·Build 读 PR |
| 手 | 改完善层、开 PR | CloudAgent → DKJ；禁止发单/密钥 |
| 脑 | 操作规程与角色边界 | 先 load `desk-operating-model`；Build 装 HyperGrok 技能包；评分≠放行 |

## 边界
不下单、不持钥、不翻 live、不把 standing mandate 当批准。用户书面工单号批准仍有效。
