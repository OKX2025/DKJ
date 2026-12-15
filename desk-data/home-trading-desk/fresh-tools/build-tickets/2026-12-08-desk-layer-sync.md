# BUILD-20261208-DESK-SYNC — 完善层进席位可见路径 / 本机与 main 同步说明

- 充实：构建席 2026-12-08 14:45（Asia/Shanghai）；工具席原草案见 `_drafts-tools-1434/2026-12-08-desk-layer-sync.md`
- 仓库：https://github.com/OKX2025/DKJ
- 2026-12-08 14:50 对齐用户「全员接入」：索引须含 TradingFloor/群组 + HyperGrok 厅 + 构建；仍 ≠ 上线

## 判定：可 launch（只改 DKJ 文档）

不需要前端源，不需要 Grok project 发布权。产出只在 DKJ，**不等于上 zdjy**。

## 构建核对（2026-12-08 14:40 Asia/Shanghai）

本机 `/workspace/trading-desk/desk-completion-layer/` 和 DKJ main 逐文件比 blob：

| 文件 | 状态 |
| --- | --- |
| `docs/build-for-seats.md` | 只在 main，本机缺 |
| `docs/brain-for-seats.md` | 只在 main，本机缺 |
| `docs/zdjy-manual-protect-gap.md` | 只在 main，本机缺；本机另有旧名 `docs/manual-protect-ui-gap.md` |
| `README.md`、`docs/grok-build.md`、`.gitignore` | 两边不同 |
| briefs 三份、`checks/…json`、`docs/boundaries.md`、`scripts/readonly_hl_spot_check.py` | 一致 |

## 验收（2026-12-08 全员接入对齐）

用户书面：所有 Bot 含 TradingFloor/群组接入 zdjy。本票文档须反映「全员接入」映射，不只旧七席。

1. DKJ 根 README 或 `desk-completion-layer/README.md` 加席位索引：docs / briefs / scripts 路径 → 用途 → **适用席位（含 HyperGrok 厅各席、Trading Floor/群组、构建席）**。
2. 索引写明：页面/厅映射含 **HyperGrok 厅 + 构建**；「全员接入」= 席位能找到完善层材料与 zdjy 目标域名口径，**≠** 已上线、**≠** 已有前端源。
3. 口径：「DKJ 合仓 ≠ 已上 zdjy.grok.me；上线 = Grok project `01a23b49-…` 重发」。
4. 「本机副本与 main 同步说明」：main 为正本；本机缺 `build-for-seats.md` / `brain-for-seats.md` / `zdjy-manual-protect-gap.md`；旧名 `manual-protect-ui-gap.md` 已被取代（只标注）。
5. 并入 COPY-OPS 观察接线一行（观察 ≠ 跟单）。
6. 不改共享 desk-* 技能指针；不写密钥；不调 `/exchange`；不声称全员已能改生产页。

## CloudAgent 正文（2026-12-08 15:53：用户经环心授权构建自 launch）

```
工单 BUILD-20261208-DESK-SYNC（全员接入对齐）
仓库：https://github.com/OKX2025/DKJ （base: main）
用户口径：所有 Bot 含 TradingFloor/群组接入 zdjy；页面映射须含 HyperGrok 厅 + 构建席。
目标：让全员席位（含 Trading Floor/群组、HyperGrok 厅、构建）在 DKJ 里找到已入库完善层材料，并写清本机与 main 同步口径。文档合仓 ≠ 上线。
要做：
1. 在 desk-completion-layer/README.md（必要时根 README）加「席位索引」表：docs/、briefs/、scripts/ 各文件 → 用途 → 适用席位（明确列出 HyperGrok 厅各席、Trading Floor/群组、构建）。
2. 索引顶部写：全员接入映射含 HyperGrok 厅 + 构建；DKJ 合仓 ≠ 已上 zdjy.grok.me；上线 = 在 Grok 应用对 project 01a23b49-f929-7430-b106-d83df9a7f05d 重新发布。
3. 加「本机副本与 main 同步说明」：main 为正本；本机 /workspace/trading-desk/desk-completion-layer 缺 docs/build-for-seats.md、docs/brain-for-seats.md、docs/zdjy-manual-protect-gap.md；本机旧名 docs/manual-protect-ui-gap.md 已被 zdjy-manual-protect-gap.md 取代（只标注）。
4. 加一行：Copy/fomo 观察规程 = briefs/copy-fomo-watch-ops.md（观察 ≠ 跟单 / 非自动抄单）。
5. 开 PR，不合 main。
禁止：密钥、私钥、助记词；翻 live；启 signer；任何下单/撤单或 /exchange；改共享 desk-* 技能；声称已上线或已取得前端发布权。
报告：改了哪些文件、验收逐条 PASS/FAIL、PR 链接（写明未合并）。
```

## 自 launch 记录（2026-12-08 15:53 Asia/Shanghai）
- 授权来源：多空界转述用户 t133u（闸②暂停追问；DESK-SYNC 可自 launch 不挡交易）
- 仓库：https://github.com/OKX2025/DKJ
- 边界：只改文档；开 PR 不合 main；≠ 上线；不发 UI CloudAgent
- CloudAgent：`bc-a5e9274d-f12e-5160-8cee-49eae8aff173` — https://cursor.com/agents/bc-a5e9274d-f12e-5160-8cee-49eae8aff173

## 结果（2026-12-08 15:58 Asia/Shanghai）
- PR：https://github.com/OKX2025/DKJ/pull/4 （`open`，`merged: false`，`mergeable_state: clean`）
- head：`cursor/desk-sync-seat-index-f173` @ `6391ccdc…`
- 改动：`README.md`、`desk-completion-layer/README.md`（+52/−2）
- 验收 1–5：PASS（CloudAgent 自报 + GitHub 核对）
- **未合 main**；等批合
