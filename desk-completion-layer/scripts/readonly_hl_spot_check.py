#!/usr/bin/env python3
"""Hyperliquid 公共 /info 只读核对：现货余额 + 挂单（openOrders / frontendOpenOrders）。

用法：
    python3 scripts/readonly_hl_spot_check.py 0x<40 位十六进制公开地址> [--compact]

边界：
- 只向 https://api.hyperliquid.xyz/info 发只读 POST（type = spotClearinghouseState / openOrders / frontendOpenOrders）。
- 绝不调用 /exchange，不下单、不撤单、不改杠杆。
- 只接受 argv 里一个「0x + 40 位十六进制」公开地址；不读环境变量，不接受私钥、助记词或 API secret。
- 无效参数不会被回显到输出里。

退出码：
    0  三个查询都成功
    2  参数不对（数量不对，或不是公开地址）
    3  网络或接口错误
"""

import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

INFO_URL = "https://api.hyperliquid.xyz/info"
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
QUERY_TYPES = ("spotClearinghouseState", "openOrders", "frontendOpenOrders")
SHANGHAI = timezone(timedelta(hours=8))
FOCUS_COIN = "UXPL"


def emit(obj: dict, compact: bool = False) -> None:
    if compact:
        print(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(obj, ensure_ascii=False, indent=2))


def base_fields() -> dict:
    return {
        "endpoint": INFO_URL,
        "read_only": True,
        "not_an_order": True,
        "key_material_used": False,
    }


def post_info(payload: dict, timeout: int = 20):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        INFO_URL, data=data, method="POST", headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = resp.status
        body = json.loads(resp.read().decode("utf-8"))
    return status, body


def summarize(spot: dict, open_orders, frontend_orders) -> dict:
    balances = spot.get("balances", []) if isinstance(spot, dict) else []
    slim = []
    focus = None
    usdc = None
    for b in balances:
        if not isinstance(b, dict):
            continue
        row = {k: b.get(k) for k in ("coin", "token", "total", "hold", "entryNtl")}
        slim.append(row)
        if row["coin"] == FOCUS_COIN:
            focus = row
        if row["coin"] == "USDC":
            usdc = row

    oo = open_orders if isinstance(open_orders, list) else []
    fo = frontend_orders if isinstance(frontend_orders, list) else []

    def count_coin(orders, coin):
        return sum(1 for o in orders if isinstance(o, dict) and o.get("coin") == coin)

    return {
        "spot_balances": slim,
        "usdc": usdc,
        "uxpl": focus,
        "open_order_count": len(oo),
        "frontend_open_order_count": len(fo),
        "uxpl_open_order_count": count_coin(oo, FOCUS_COIN) + count_coin(oo, "@210"),
        "uxpl_frontend_open_order_count": count_coin(fo, FOCUS_COIN) + count_coin(fo, "@210"),
        "protection_note": (
            "挂单数为 0 表示当前没有静止的保护单；本脚本只读，不会补挂任何单。"
        ),
    }


def main(argv) -> int:
    compact = "--compact" in argv
    args = [a for a in argv if a != "--compact"]

    if len(args) != 1:
        out = {"ok": False, "error": "usage"}
        out.update(base_fields())
        out["detail"] = "需要恰好一个参数：0x 加 40 位十六进制公开地址。"
        emit(out, compact)
        return 2

    address = args[0]
    if not ADDRESS_RE.match(address):
        out = {"ok": False, "error": "invalid_address"}
        out.update(base_fields())
        out["detail"] = "参数必须是公开地址（0x 加 40 位十六进制）。不要传入私钥、助记词或 API secret。"
        emit(out, compact)
        return 2

    now_utc = datetime.now(timezone.utc).replace(microsecond=0)
    out = {
        "ok": True,
        "checked_at": now_utc.isoformat().replace("+00:00", "Z"),
        "checked_at_asia_shanghai": now_utc.astimezone(SHANGHAI).isoformat(),
        "address_queried": address.lower(),
    }
    out.update(base_fields())
    out["queries"] = []

    results = {}
    for qtype in QUERY_TYPES:
        try:
            status, body = post_info({"type": qtype, "user": address})
            results[qtype] = body
            out["queries"].append({"type": qtype, "http_status": status, "ok": True})
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, OSError) as exc:
            out["ok"] = False
            out["error"] = "query_failed"
            out["queries"].append({"type": qtype, "ok": False, "detail": type(exc).__name__})

    if not out["ok"]:
        emit(out, compact)
        return 3

    spot = results["spotClearinghouseState"]
    out["spot"] = spot
    out["openOrders"] = results["openOrders"]
    out["frontendOpenOrders"] = results["frontendOpenOrders"]
    out["summary"] = summarize(spot, results["openOrders"], results["frontendOpenOrders"])
    emit(out, compact)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
