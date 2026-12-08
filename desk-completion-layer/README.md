# 多空界柜台完善层

给现有自动交易柜台补上可维护的规程和只读核对。真金路径仍是页面柜台 https://zdjy.grok.me/ 的已登录会话；本层不发送任何订单，不保证盈利。

- 来源：Grok Build 代理 `bc-9436f0f5`（“Build 完善多空界柜台”）的计划与最终报告，按其文件清单在本机重建。
- 缺口依据：`/workspace/trading-desk/briefs/2026-12-08-capability-gap.md`。
- 远程仓库：GitHub https://github.com/OKX2025/DKJ （本层在仓库根目录的 `desk-completion-layer/`）。启动 Build 必须用这个完整 URL。Origin 命名空间仍可能为空。席位说明见 `docs/build-for-seats.md`。

## 目录

| 路径 | 内容 |
| --- | --- |
| `README.md` | 本说明 |
| `.gitignore` | 忽略 `.env`、密钥、钱包、助记词、`briefs/filled/` 内容 |
| `docs/boundaries.md` | 不提交密钥、不翻 live、不启 signer、不下单、主网开仓需按工单批准、不保证盈利 |
| `docs/build-for-seats.md` | 每个席位 bot：Build 是什么、仓库完整 URL、允许 / 禁止、怎么交给多空界或首席 |
| `docs/brain-for-seats.md` | 大脑：HyperGrok 十七个技能和七个角色；插件安装在 Build VM，不进本仓库 |
| `docs/grok-build.md` | 之后如何用 Grok Build 迭代；GitHub DKJ 是远程正本 |
| `docs/manual-protect-ui-gap.md` | zdjy 无手动保护入口；工单 `BUILD-20261208-PROTECT-UI`；当前默认方案 B |
| `docs/tickets/2026-12-08-zdjy-protect-ui-gap.md` | 同一工单的证据路径与未来 UI 验收；不改生产页 |
| `scripts/protect_ui_dom_checklist.py` | 保护 UI 预期 DOM 标记的本地干跑清单；不联网 |
| `briefs/page-ticket-template.md` | 页面队工单、页面回执、Bot 发送记录三分模板 |
| `briefs/copy-fomo-watch-ops.md` | Copy / fomo 只读观察规程（LEAD / BLIND / NOISE） |
| `briefs/uxpl-protect-readback.md` | UXPL 现货保护建议（只读，不发单） |
| `briefs/filled/README.md` | 填好的工单放这里，内容不入库 |
| `scripts/readonly_hl_spot_check.py` | Hyperliquid 公共 `/info` 只读核对脚本 |
| `checks/` | 只读自检 JSON |

## 只读核对命令

```bash
python3 scripts/readonly_hl_spot_check.py 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658
```

- 只向 `https://api.hyperliquid.xyz/info` POST 三个只读查询：`spotClearinghouseState`、`openOrders`、`frontendOpenOrders`。
- 只接受一个 `0x` + 40 位十六进制公开地址；缺参数、私钥形状（64 位十六进制）、助记词形状都返回退出码 2，且不回显参数。
- 退出码：0 成功；2 参数不对；3 网络或接口错误。
- 输出 JSON 里固定带 `read_only: true`、`not_an_order: true`、`key_material_used: false`。

存档：

```bash
python3 scripts/readonly_hl_spot_check.py 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658 > checks/$(date +%Y-%m-%d-%H%M)-hl-spot-openorders.json
```

## 边界

无密钥、无下单、不翻 live、不启动 signer。详见 `docs/boundaries.md`。

`checks/` 和 UXPL 建议里有公开地址与余额快照。远程应保持私有；若当前仓库仍是公开的，由首席改可见性。见 `docs/boundaries.md`。
