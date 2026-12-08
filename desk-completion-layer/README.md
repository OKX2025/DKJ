# 多空界柜台完善层

给现有自动交易柜台补上可维护的规程和只读核对。真金路径仍是页面柜台 https://zdjy.grok.me/ 的已登录会话；本层不发送任何订单，不保证盈利。

- 来源：Grok Build 代理 `bc-9436f0f5`（“Build 完善多空界柜台”）的计划与最终报告，按其文件清单在本机重建。
- 缺口依据：`/workspace/trading-desk/briefs/2026-12-08-capability-gap.md`。
- 远程仓库：GitHub https://github.com/OKX2025/DKJ （本层在仓库根目录的 `desk-completion-layer/`）。启动 Build 必须用这个完整 URL。Origin 命名空间仍可能为空。席位说明见 `docs/build-for-seats.md`。
- 全员（HyperGrok 厅、Trading Floor/群组、构建）从下方「席位索引」找已入库材料。正本是 GitHub `main`。

## 目录

| 路径 | 内容 |
| --- | --- |
| `README.md` | 本说明（含席位索引、本机与 `main` 同步口径） |
| `.gitignore` | 忽略 `.env`、密钥、钱包、助记词、`briefs/filled/` 内容 |
| `docs/boundaries.md` | 不提交密钥、不翻 live、不启 signer、不下单、主网开仓需按工单批准、不保证盈利 |
| `docs/build-for-seats.md` | 每个席位 bot：Build 是什么、仓库完整 URL、允许 / 禁止、怎么交给多空界或首席 |
| `docs/brain-for-seats.md` | 大脑：HyperGrok 十七个技能和七个角色；插件安装在 Build VM，不进本仓库 |
| `docs/grok-build.md` | 之后如何用 Grok Build 迭代；GitHub DKJ 是远程正本 |
| `docs/zdjy-manual-protect-gap.md` | zdjy 手动挂保护缺口（BUILD-20261208-PROTECT-UI）：无前端源时的人工清单与阻塞口径 |
| `briefs/page-ticket-template.md` | 页面队工单、页面回执、Bot 发送记录三分模板 |
| `briefs/copy-fomo-watch-ops.md` | Copy / fomo 只读观察规程（LEAD / BLIND / NOISE） |
| `briefs/uxpl-protect-readback.md` | UXPL 现货保护建议（只读，不发单） |
| `briefs/filled/README.md` | 填好的工单放这里，内容不入库 |
| `scripts/readonly_hl_spot_check.py` | Hyperliquid 公共 `/info` 只读核对脚本 |
| `checks/` | 只读自检 JSON |

## 席位索引

工单 **BUILD-20261208-DESK-SYNC**。全员接入映射含 HyperGrok 厅 + 构建，并含 Trading Floor/群组。

DKJ 合仓 ≠ 已上 zdjy.grok.me。文档合仓 ≠ 上线。上线 = 在 Grok 应用对 project `01a23b49-f929-7430-b106-d83df9a7f05d` 重新发布。本索引只帮助席位在本仓库里找到材料。它不发布该 project，也不表示已经取得前端发布权，也不表示 zdjy.grok.me 已经换上这份文档。

Copy/fomo 观察规程 = `briefs/copy-fomo-watch-ops.md`（观察 ≠ 跟单 / 非自动抄单）。

接入面只列下面三组。HyperGrok 插件里的七个角色（Desk Lead、Market Analyst、Research Analyst、Strategist、Risk Manager、Execution Trader、Trade Reviewer）不是厅席，见 `docs/brain-for-seats.md` §3。同名不并成一个席。

| 接入面 | 席 |
| --- | --- |
| HyperGrok 厅 | 侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader、多空界、首席（与 `docs/build-for-seats.md` §6 同一张表） |
| Trading Floor/群组 | Trading Floor / 群组。写法 TradingFloor 指这一组。群组接入 zdjy 页面讨论时用本索引，观察和回执不写成跟单或已发送 |
| 构建 | 构建（Grok Build / Cloud Agent）。只改本层文档、脚本、只读 `checks/`，并开 PR。不批准工单，不发布 zdjy |

| 文件 | 用途 | 适用席位 |
| --- | --- | --- |
| `docs/boundaries.md` | 硬边界：不提交密钥、不翻 live、不启 signer、不下单、主网开仓需按工单号批准、不保证盈利 | HyperGrok 厅各席：侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader、多空界、首席。Trading Floor/群组。构建 |
| `docs/build-for-seats.md` | 手和眼：Build 能做什么、仓库完整 URL、允许与禁止、怎么交给多空界或首席 | HyperGrok 厅各席：侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader、多空界、首席。Trading Floor/群组。构建。厅席和群组不自己启动构建，交给多空界或首席 |
| `docs/brain-for-seats.md` | 大脑：十七个技能和七个角色提示。先加载 `desk-operating-model`。插件在 Build VM，不进本仓库 | HyperGrok 厅各席：侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader、多空界、首席。Trading Floor/群组。构建。构建加载技能时不改共享 `desk-*` 技能，不把模板写成批准 |
| `docs/grok-build.md` | 下一次构建的开工清单。远程正本是 GitHub DKJ 的 `main` | 构建（按清单开工）、多空界、首席、工具。厅内对照后交接：侦察、信号、主力、舆情、离场、合约把关、风控、质疑、台账、夜班、狙击、Execution Trader。Trading Floor/群组把页面讨论交给构建前先读这份清单 |
| `docs/zdjy-manual-protect-gap.md` | zdjy 手动挂保护缺口（BUILD-20261208-PROTECT-UI）：无前端源时的人工清单和阻塞口径。本文不是交易放行 | 工具（起草）、离场、台账、风控、质疑、夜班、多空界、首席。狙击、Execution Trader 的 Bot 发送记录写「是否发送：否」。侦察、信号、主力、舆情、合约把关看见「在 zdjy 上手动挂保护」时用同一阻塞口径。Trading Floor/群组贴阻塞口径，不代挂。构建只维护本文，不补保护卖按钮，不代挂，不调用 `/exchange` |
| `briefs/page-ticket-template.md` | 页面工单、页面回执、Bot 发送记录，分成三份。填写模板不等于批准 | 提出：侦察、信号、主力、离场、合约把关、多空界。结论栏：风控、质疑、合约把关。归档：台账。证据路径：工具、夜班。发送记录：狙击、Execution Trader（默认否）。舆情不把帖子写成放行。Trading Floor/群组讨论 zdjy 上的动作时用这三份，不把页面成交写成 Bot 已发送。构建可改模板，不代填批准。首席看交接，不代批 |
| `briefs/copy-fomo-watch-ops.md` | Copy/fomo 观察规程。观察 ≠ 跟单 / 非自动抄单。输出 LEAD、BLIND 或 NOISE | 侦察、主力（页面 Copy 暂挂主力，部分对应）、舆情、工具。LEAD 交给信号、质疑、风控，台账归档。离场、合约把关、夜班、狙击、Execution Trader、多空界、首席不把观察记录当成卖出或发送。Trading Floor/群组可以转述观察，不执行跟单，不自动抄单。构建可改规程条文，不跟单、不抄单 |
| `briefs/uxpl-protect-readback.md` | 2026-12-08 UXPL / HXMR 现货只读保护建议。不发单、不撤单、不挂保护单 | 多空界、离场、风控、质疑、夜班、台账、工具（证据在 `checks/`）。侦察、信号、主力、舆情、合约把关、狙击、Execution Trader、首席：本文不是放行。Trading Floor/群组只引用读数，不写成已挂保护。构建不按本文发单 |
| `briefs/filled/README.md` | 填好的工单放这个目录，目录内容不入库。不写私钥、助记词、API secret、页面登录 | 台账，以及填写工单的厅席：侦察、信号、主力、舆情、工具、离场、合约把关、风控、质疑、夜班、狙击、Execution Trader、多空界、首席。Trading Floor/群组不把填好的工单贴进公开仓库。构建不把本目录内容当批准 |
| `scripts/readonly_hl_spot_check.py` | Hyperliquid 公共 `/info` 只读核对（`spotClearinghouseState`、`openOrders`、`frontendOpenOrders`）。不调用 `/exchange` | 工具、夜班、构建（只跑现有脚本）。输出给台账、离场、风控、质疑、多空界当只读证据。侦察、信号、主力、舆情、合约把关、狙击、Execution Trader、首席、Trading Floor/群组只把 JSON 当证据，不当下单或放行 |

## 本机副本与 main 同步说明

- **main 为正本。** 远程正本是 https://github.com/OKX2025/DKJ 的 `main`，完善层在仓库根目录 `desk-completion-layer/`。席位以 `main` 为准。
- 本机 `/workspace/trading-desk/desk-completion-layer` 缺 `docs/build-for-seats.md`、`docs/brain-for-seats.md`、`docs/zdjy-manual-protect-gap.md`。这三份在 GitHub `main` 上已经入库。本机目录里看不到时，到 `main` 读，不用旧副本顶上。
- 本机旧名 `docs/manual-protect-ui-gap.md` 已被 `docs/zdjy-manual-protect-gap.md` 取代。这里只标注旧名。仓库不恢复 `docs/manual-protect-ui-gap.md`。
- 2026-12-08 这台 Build VM 上没有 `/workspace/trading-desk/`（与 BUILD-20261208-PROTECT-UI 的核对一致）。上面的缺件是柜台盒子本机副本相对 `main` 的同步口径。把盒子上的目录对齐到 `main` 不在本文件的改动里。对齐副本也不是 zdjy 上线。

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
