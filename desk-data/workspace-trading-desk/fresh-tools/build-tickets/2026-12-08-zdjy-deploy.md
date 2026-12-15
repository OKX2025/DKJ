# BUILD-20261208-DEPLOY — 建设总览票（zdjy.grok.me 接管 + Build 建设）

- 票号正本：**BUILD-20261208-DEPLOY**。旧别名 ZDJY-DEPLOY / ZDJY-TICKET-RECEIPT / PROTECT-UI-V2 / ZDJY-PAGE-STATE / ZDJY-COPY-FOLLOW 一律废弃。
- 充实：构建席 2026-12-08 14:45（Asia/Shanghai）；工具席原草案备份在 `_drafts-tools-1434/`
- 目标域名：https://zdjy.grok.me/
- 用户书面：「团队做好全部放到这个域名更新 https://zdjy.grok.me」；「团队全部接管 zdjy.grok.me，不通的让Build建设」
- **上线口径：zdjy 上线 = 在 Grok 应用里对 project `01a23b49-f929-7430-b106-d83df9a7f05d` 重新发布。合 DKJ main 不等于上线。**

## 1. 结论：BLOCKER（B）

Build 现在**没有**能改 zdjy 前端、也**没有**能把东西发到 zdjy.grok.me 的路径：

1. **没有前端源。** 构建能读写的 GitHub 仓只有 `OKX2025/DKJ`（公开，has_pages=false）。DKJ main 的文件树只有 `README.md` 和 `desk-completion-layer/`（规程、briefs、只读脚本、checks），没有页面工程（没有 package.json / vite / src）。Origin 命名空间为空。本机也没有前端 checkout，也没有 deploy / wrangler / vercel 脚本。
2. **没有 Grok project 发布权。** 页面 HTML 带 `grok-project-id` / `grok:app_id` = `01a23b49-f929-7430-b106-d83df9a7f05d`，并加载 `https://grok.com/grok-app-builder/extensions.js`（本机 curl 返回 403），说明 zdjy 是 Grok 应用构建器（App Builder）托管的项目。公开页没有 deploy / admin 入口（多空界 computerUse 快照）。构建席没有任何 Grok 应用项目的发布工具。
3. **Cloudflare / Pages 这条路不通，也不是这条路。** 用户 Cloudflare 账户（whoami 已确认）：zones 为空（没有 grok.me）；Workers scripts 为空；Pages projects 返回 403，缺 `page.read`。DNS 上 grok.me 的 NS 是 Cloudflare（`cartman.ns.cloudflare.com` / `dns.cloudflare.com`），但不在用户账户下。响应头有 `x-vercel-id`、`server: cloudflare`，即源站在 Vercel，前面套了 Cloudflare。
4. **线上构建没有变过。** 11:57（Asia/Shanghai）抓的静态副本和 14:31 实时抓取的资源哈希完全一致：`index-Lu-u-xfl.js`、`routes-BrWKtBUj.js`、`styles-CpeV7lM3.css`、`routes-3Eu7YmwI.css`。PR #1（`c8f8ac42`，14:22）和 #2（`e483536e`，14:23）合进 main 之后，zdjy 的构建没有变化。线上 JS 没有 source map（`.map` 返回 404），不能从线上产物还原可维护的源码。

所以：主票和四个要改页面的子票都是 **BLOCKER**。只有 **DESK-SYNC** 能在 DKJ 仓内做，已写成可 launch 的 CloudAgent 正文。

## 2. 票索引（按工具 INDEX 正本号）

| 票号 | 主题 | 构建判定 | 文件 |
| --- | --- | --- | --- |
| **BUILD-20261208-DEPLOY** | 把已就绪的规程、席位映射、缺口说明真正上到 zdjy（Grok project 重发） | **BLOCKER**：缺 project 发布权 + 缺前端源 | 本文件 §3–§5 |
| **BUILD-20261208-PROTECT-UI-A** | 生产页手动 reduce 保护 / 减仓入口（工单号闸 + reduce-only + 回执 oid） | **BLOCKER**：缺前端源 + 缺书面允改 UI + 缺发布权 | `2026-12-08-protect-ui-frontend.md` |
| **BUILD-20261208-TICKET-UI** | 页面工单号闸 + 回执面 | **BLOCKER**（页面）；DKJ 里的字段规格可以先写 | `2026-12-08-page-ticket-ui.md` |
| **BUILD-20261208-STATUS-READ** | 页脚「团队在跑 / 重连」等页面运行态的只读外读 | **BLOCKER**（要改页面才有只读出口）；只读对照清单可进 DKJ | `2026-12-08-status-export.md` |
| **BUILD-20261208-COPY-OPS** | Copy / fomo 观察规程上页 / 席位接线（非自动抄单） | **BLOCKER**（上页）；席位接线文档可进 DKJ；自动跟单仍是缺口 | `2026-12-08-copy-fomo-ops.md` |
| **BUILD-20261208-DESK-SYNC** | 完善层进席位可见路径 / 本机与 main 同步说明 | **可 launch**（只改 DKJ 文档） | `2026-12-08-desk-layer-sync.md` |
| BUILD-20261208-PROTECT-UI | 手动保护缺口文档（方案 B） | 文档已合 main（#2），**未上页** | `2026-12-08-zdjy-manual-protect-ui.md` |

## 3. 证据路径

| 证据 | 路径 / 来源 |
| --- | --- |
| 用户域名 standing | `/workspace/trading-desk/desk.md`「系统更新目标域名」；`/workspace/trading-desk/night-review/standing.md` |
| 页面静态副本（11:57） | `/workspace/trading-desk/night-review/zdjy-index.html`、`zdjy-routes.js`、`zdjy-app.js` |
| 实时页面（14:31） | `curl https://zdjy.grok.me/`：资源哈希同上；meta `grok-project-id` = `01a23b49-f929-7430-b106-d83df9a7f05d` |
| 响应头 | `x-vercel-id: iad1::…`、`server: cloudflare`、`x-robots-tag: noindex` |
| DNS | `dns.google`：grok.me NS = `cartman.ns.cloudflare.com`、`dns.cloudflare.com`；zdjy A = 104.16.87/88.25 |
| GitHub 仓库列表 | OKX2025 下只有 `DKJ`（connected 账户可见的也只有它）；DKJ main = README + desk-completion-layer |
| Origin | `list_namespaces` = `[]` |
| Cloudflare | zones `[]`；workers scripts `[]`；pages projects 403（缺 `page.read` / `page.write` / `pages.metadata_read`） |
| 先前无前端源结论 | DKJ `desk-completion-layer/docs/zdjy-manual-protect-gap.md` §1 |
| 本机与 DKJ main 差异 | 本机 `/workspace/trading-desk/desk-completion-layer/` 缺 `docs/build-for-seats.md`、`docs/brain-for-seats.md`、`docs/zdjy-manual-protect-gap.md`；本地多一个旧名 `docs/manual-protect-ui-gap.md`；`README.md`、`grok-build.md`、`.gitignore` 与 main 不同 |

## 4. 用户最小开闸清单（勾选）

要让 Build 真正建设并落到 zdjy.grok.me，用户至少要给下面的前三项；第 4、5 项按子票需要。

- [x] **1. Grok project 所有权 / 发布权**（2026-12-08 15:38 Asia/Shanghai）：用户确认 project `01a23b49-f929-7430-b106-d83df9a7f05d`（zdjy.grok.me）发布权归 **@Okx2020**。构建仍不能代发；发布须该账号另批。
- [ ] **2. 前端源**（路径已定，核验未完成）：用户选 **在 Grok Builder 里授权编辑**（2026-12-08 15:38）。原二选一仍作对照：
  - (a) Grok 应用项目能不能导出代码、能不能连 GitHub 仓。能的话，把仓 URL 给构建（建议推到 `OKX2025` 下的私有仓）。
  - (b) 另有源仓的话，给 URL 和读权限。
  - **当前执行（构建 15:39）**：Builder 内分享不够。请 @Okx2020 **Export to GitHub** → `OKX2025/<私有仓>` → 交仓 URL；无 Export 则回报菜单选项/截图。核验可读前端工程后勾选完成；仍不能代发布。
- [x] **3. 书面允改 zdjy UI**（2026-12-08 15:22 Asia/Shanghai）：用户经多空界转达「授权 Build 按票号改 zdjy UI，先看预览再决定是否发布」。覆盖 PROTECT-UI-A / TICKET-UI / STATUS-READ / COPY-OPS 上页范围；**发布另批**；不给私钥不下单。① 发布权与 ② 前端源仍缺 → 前端建设票仍 BLOCKER。
- [ ] **4.（可选）Cloudflare Pages 权限**：只在用户决定把页面迁出 Grok 托管、自己托管时才需要。现在不需要，因为 grok.me 不归用户。
- [ ] **5. HL Connect**：HXMR 保护执行线仍等用户连 app.hyperliquid.xyz 钱包。这和页面建设是两条线，页面建设不会替它解锁。

不在清单里的：给构建私钥、API 钱包、页面登录信息。这些一律不需要，也不要给。

## 5. 用户按票号批准句模板

```
授权 Build 在 Grok project 01a23b49-f929-7430-b106-d83df9a7f05d 的前端源中实施 BUILD-20261208-<票号>，
范围限于该票验收列出的控件；改完先给我看预览，我再决定是否发布到 https://zdjy.grok.me。
不给私钥，不下单。
```

发布要单独再批一句：

```
批准把 BUILD-20261208-<票号> 的改动发布到 https://zdjy.grok.me。
```

## 6. 主票验收（DEPLOY）

1. 用户给出 §4 第 1、2 项 → 构建把前端源纳入 Build 能读的仓，写一页「源 → Grok project → zdjy.grok.me」发布路径说明。
2. 发布以后做一次可复核的对照：抓 `https://zdjy.grok.me/` 的资源哈希，和发布前对比（当前基线：`index-Lu-u-xfl.js`、`routes-BrWKtBUj.js`）；再看页面上有没有本批约定的控件。
3. 资源哈希没变，或者约定的控件没出现 → 仍写「未上线」。
4. 保护执行线不因本票改口：仍走 **HL Connect / app.hyperliquid.xyz**，直到手动保护 UI 真上线并且有带 oid 的回执。

## 7. 边界

不持钥、不代签、不下单、不调 `/exchange`、不翻 live、不启 signer、不绕过用户按票号开闸。Build 产出不等于交易放行；文档合仓不等于上线。DESK-SYNC 已按用户经环心授权自 launch；其余 UI CloudAgent 仍不发。

## 7. 全员接入对齐（2026-12-08 14:50）

用户：所有 Bot 含 TradingFloor/群组接入 zdjy。**文档/映射层**由 DESK-SYNC 覆盖（索引含 HyperGrok 厅 + 构建）；**生产页上线**仍卡同一份 BLOCKER 开闸清单（§4），无新增权限项。全员接入 ≠ 已发布到域名。

## 用户开闸（2026-12-08 15:21）
- [x] 3. 书面允改 zdjy UI（预览后另批发布）
- [ ] 1. project 发布权
- [ ] 2. 前端源

## 8. 开闸进度（2026-12-08 15:22 Asia/Shanghai）

| 项 | 状态 |
| --- | --- |
| ① Grok project 发布权 | **已开**（归 @Okx2020，2026-12-08 15:38 Asia/Shanghai） |
| ② 前端源位置 | **仍缺**（再核 GitHub/本机后更新） |
| ③ 书面允改 UI | **已开**（先预览再发布；发布另批） |
| DESK-SYNC launch | **PR #4 open**（https://github.com/OKX2025/DKJ/pull/4；未合 main） |

## 9. 开闸进度更新（2026-12-08 15:38 Asia/Shanghai）

- ① **已开**：发布权归 @Okx2020
- ③ 仍有效：先预览再发布
- ② **仍缺（暂停追问）**：不挡 DESK-SYNC；**不** 对页面发 CloudAgent 改 UI

## 10. 闸②路径答复（2026-12-08 15:40 Asia/Shanghai）

用户选「在 Grok Builder 里授权编辑」。构建结论：

1. **CloudAgent 不能直接吃 grok.com App Builder 登录态。** 应邀「某个 Grok 邮箱」进 Builder，**不能**让 CloudAgent 改源；本席也没有现成可用的 Grok/X 登录身份可填。
2. **最短可核验路径（推荐）**：@Okx2020 在该 project 上 **Export to GitHub** → 推到 `OKX2025/<repo>`（建议私有）→ 把仓 URL 交给构建。这才是闸②真正到位。
3. **核验**：GitHub 可见前端工程（如 `package.json` / `src`）；CloudAgent 能在该仓开 PR。**仍不能代点发布**到 zdjy；闸③：先预览再由 @Okx2020 另批发布。
4. 源可读前：**不** 发 UI CloudAgent；DESK-SYNC 已按用户授权自 launch（文档票）。

## 11. 并行口径（2026-12-08 15:53 Asia/Shanghai）
- 闸②：**暂停向用户追问 Export/登录**（用户经环心：交易优先；无仓 URL）
- DESK-SYNC：构建 **自 launch**（DKJ 文档，不挡交易）
- UI CloudAgent：无可读源前仍不发
- Remix：仅 fork 研究，不上线冒充
- 发布：仍须 @Okx2020 另批；Build≠放行

## 12. DESK-SYNC 结果（2026-12-08 15:58 Asia/Shanghai）
- https://github.com/OKX2025/DKJ/pull/4 open/clean；席位索引已写入；≠ 上线
- 合 main 等批；构建不合
