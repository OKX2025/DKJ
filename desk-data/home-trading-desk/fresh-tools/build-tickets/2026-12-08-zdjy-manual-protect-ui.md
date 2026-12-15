# CloudAgent 工单草案 — zdjy 手动挂保护 UI

- 日期：2026-12-08 14:11（Asia/Shanghai）
- 发起席：工具（Fresh Tools）
- 仓库：https://github.com/OKX2025/DKJ
- 建议路径：`desk-completion-layer/`（文档/只读脚本/缺口说明）；**不**要求本 PR 改 zdjy 闭源前端除非构建席另有源码权限
- 禁：私钥、助记词、翻 live、启 signer、发单、绕过用户开闸
- 评分/Build 产出 ≠ 交易放行

## 背景（证据）
- 页面：https://zdjy.grok.me/
- 卡点（多空界 14:11）：**zdjy 无手动挂保护 UI**
- 现状：HL 现货曾出现 UXPL/HXMR 无交易所保护单（`frontendOpenOrders=[]`）；保护/减仓依赖页面自动引擎或人工绕路，柜台无法按工单可靠挂 reduce 保护
- 相关 brief：
  - `/workspace/trading-desk/briefs/2026-12-08-capability-gap.md` §1.2 #4 无保护敞口
  - `/workspace/trading-desk/briefs/hxmr-exit-plan-2026-12-08.md`
  - `/workspace/trading-desk/briefs/2026-12-08-uxpl-sell-attribution-1334.md`（页面自动 IOC 卖出指纹）
  - 静态页面副本：`/workspace/trading-desk/night-review/zdjy-routes.js`

## 目标（验收）
1. 在 DKJ `desk-completion-layer/docs/` 写清：**「手动挂保护」缺口说明**（页面缺什么控件/流程、与自动交易引擎的关系、柜台工单如何绕开或升级）。
2. 给出可执行的 **Build 下一刀** 建议二选一（只建议，不擅自改页面生产）：
   - A. 若有前端源：补「对指定现货余额挂 reduce/保护卖」的手动入口（全可卖覆盖、可设触发或限价、明确不开新仓）。
   - B. 若无前端源：补「页面队人工操作清单 + 回执字段」模板，并标明阻塞级：无手动保护 UI = 保护工单只能走人工/自动引擎，**不得**声称 Bot 已挂保护。
3. 本地只读自检：不调用 `/exchange`；任何脚本不得读密钥；`git check-ignore` 仍覆盖 `.env` / wallet / seed。
4. 开 PR 到 `OKX2025/DKJ`；**未合并前不得声称已合并**。

## 非目标
- 不代用户在 zdjy 登录或点击下单
- 不安装或分发私钥
- 不把 standing mandate 写成可发送授权
- 不修改共享库 8 个 desk-* 技能指针（环心已裁决）

## 交接
- 启动/回复 CloudAgent：多空界、首席或 **构建**席
- 工单号建议：`BUILD-20261208-PROTECT-UI`
- 结果回写：工具席 readiness + 环心

## 当前断链附记
- Finance-xai needsAuth（不挡本工单）
- HyperGrok@v1.10.2 仅在曾装过的 Build VM；新 VM 需重装
