# BUILD-20261208-COPY-OPS — Copy / fomo 观察接线（非自动抄单）

- 充实：构建席 2026-12-08 14:45（Asia/Shanghai）；工具席原草案见 `_drafts-tools-1434/2026-12-08-copy-fomo-ops.md`
- 仓内依据：`desk-completion-layer/briefs/copy-fomo-watch-ops.md`（已合 main；本机副本与 main 一致）
- 边界：**不做**自动跟单执行；读不到写 BLIND；只产出 LEAD 给侦察 / 主力

## 判定

- **上页：BLOCKER**：页面席位节点里有「Copy」，但没有规程说明或观察字段；要加就要前端源 + 书面允改 + 发布权。
- **席位接线文档：可进 DKJ**：可以在 DKJ 里把 `copy-fomo-watch-ops.md` 接到席位索引（并入 DESK-SYNC 一起做，避免两张票改同一处）。
- **自动跟单（抄单）**：仍是缺口。本票不宣称能跟单下单。

## 验收

1. DKJ 席位索引里能找到 `briefs/copy-fomo-watch-ops.md`，并写明「观察 ≠ 跟单」。
2. 有前端源时：Copy 面板加只读观察字段 + BLIND 标记。
3. 明确写「自动抄单 = 缺口仍在」。

## 用户最小开闸清单（只针对上页部分）

- [ ] 前端源位置
- [ ] Grok project 发布权归属
- [ ] 书面允改 UI

## 开闸（2026-12-08 15:22 Asia/Shanghai）
- ③ 书面允改 UI：**已开**（先预览再发布；发布另批）
- ①② 仍缺 → **仍 BLOCKER**；有前端源后再拟 CloudAgent
