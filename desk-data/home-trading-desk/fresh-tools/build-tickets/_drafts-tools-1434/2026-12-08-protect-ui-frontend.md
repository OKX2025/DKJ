# BUILD-20261208-PROTECT-UI-A — zdjy 手动保护/减仓前端入口

- 日期：2026-12-08 14:34 Asia/Shanghai
- 发起：工具；交接：构建
- 前置：用户/环心**书面允改 zdjy UI** + 前端源权限；无前置则本票排队不擅自改生产
- 页面：https://zdjy.grok.me/
- 仓内依据：`desk-completion-layer/docs/zdjy-manual-protect-gap.md`（已合 main）
- 禁：私钥表单、加仓快捷、无确认市价清仓、调 `/exchange` 代发

## 验收
1. 持仓行或 Guard/离场面板：「手动保护 / 减仓」与自动 IOC 分开
2. 字段：标的、可卖只读、数量、触发/限价、reduce-only 默认开
3. 提交前工单号 +「用户已按工单批准」；无则禁用
4. 回执：时间、oid、量价、余仓、openOrders 摘要 → 对齐 page-ticket-template
5. 静态/构建产物可证控件存在；未合并不声称上线
