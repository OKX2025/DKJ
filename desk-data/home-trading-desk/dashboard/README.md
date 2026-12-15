# 交易台看板（本地）

只读实盘行情 + 研究流水线可视化。`live=false`，**不会**签名或发送链上交易。

## 启动

```bash
cd /home/box/trading-desk/dashboard
python3 server.py
```

默认地址：`http://127.0.0.1:8787/`

可选环境变量：

- `DASHBOARD_HOST`（默认 `127.0.0.1`）
- `DASHBOARD_PORT`（默认 `8787`）
- `TRADING_DESK_DIR`（默认 `/home/box/trading-desk`）

## 文件

- 应用：`/home/box/trading-desk/dashboard/`
- 追加日志：`/home/box/trading-desk/wheel.log`
- 轻量状态：`/home/box/trading-desk/dashboard-state.json`
- 操作员覆盖：`/home/box/trading-desk/operator.toml`（仅公钥）

## 模式说明

界面标注 **实盘行情 / 研究 — 未开闸**。买入/卖出按钮会被服务端拒绝发送。没有已证实成交时，K 线不标假的 B/S 点，也不伪造收益曲线。
