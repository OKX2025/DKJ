#!/usr/bin/env python3
"""Read-only UXPL+HXMR unprotected watch. Prints one JSON object to stdout."""
import json, os, re, datetime, urllib.request
from zoneinfo import ZoneInfo

API = "https://api.hyperliquid.xyz/info"
ACCT = "0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658"
SNAP = "/home/box/trading-desk/watch/2026-12-08-uxpl-hxmr-rug-alert.md"
WHEEL = "/home/box/trading-desk/wheel.log"
DASH = "/home/box/trading-desk/dashboard-state.json"
SH = ZoneInfo("Asia/Shanghai")

PRICE_SHOCK_PCT = 10.0
DEPTH_DRAIN_RATIO = 0.20  # bid depth within 1% falls below 20% of previous
HXMR_FLAT_NTL = 0.05
UXPL_DUST_NTL = 0.50

def post(body):
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)

def fnum(x):
    try:
        if x is None or x == "":
            return None
        return float(x)
    except Exception:
        return None

def book_stats(book):
    levels = book.get("levels") or [[], []]
    bids = levels[0] if len(levels) > 0 else []
    asks = levels[1] if len(levels) > 1 else []
    bid = fnum(bids[0]["px"]) if bids else None
    ask = fnum(asks[0]["px"]) if asks else None
    mid = (bid + ask) / 2 if bid is not None and ask is not None else None
    def ntl(side, ref, is_bid):
        s = 0.0
        if ref is None:
            return 0.0
        for lv in side:
            px = fnum(lv.get("px"))
            sz = fnum(lv.get("sz"))
            if px is None or sz is None:
                continue
            if is_bid and px >= ref * 0.99:
                s += px * sz
            if (not is_bid) and px <= ref * 1.01:
                s += px * sz
        return s
    return {
        "bid": bid,
        "ask": ask,
        "mid": mid,
        "bidDepthNtl1pct": ntl(bids, bid, True),
        "askDepthNtl1pct": ntl(asks, ask, False),
        "bookEmpty": (not bids) or (not asks),
    }

def balances(spot):
    out = {}
    for b in spot.get("balances") or []:
        coin = b.get("coin")
        if coin in ("UXPL", "HXMR", "USDC"):
            out[coin] = {
                "total": fnum(b.get("total")) or 0.0,
                "hold": fnum(b.get("hold")) or 0.0,
                "entryNtl": fnum(b.get("entryNtl")) or 0.0,
            }
    for c in ("UXPL", "HXMR"):
        out.setdefault(c, {"total": 0.0, "hold": 0.0, "entryNtl": 0.0})
    return out

def is_related(order):
    coin = str(order.get("coin") or "")
    # spot pairs: @210 UXPL, @1193 HXMR. Do not treat @233 as HXMR.
    if coin in ("@210", "@1193", "UXPL", "HXMR"):
        return True
    return False

def is_hxmr_order(order):
    coin = str(order.get("coin") or "")
    return coin in ("@1193", "HXMR")

def is_protection(order):
    if not is_hxmr_order(order):
        return False
    side = str(order.get("side") or "")
    reduce_only = bool(order.get("reduceOnly"))
    is_trigger = bool(order.get("isTrigger"))
    is_tpsl = bool(order.get("isPositionTpsl"))
    sell = side in ("A", "Sell", "sell", "S")
    # spot protective/sell resting orders and trigger/tpsl
    return reduce_only or is_trigger or is_tpsl or sell

def order_brief(order):
    keys = [
        "coin", "side", "sz", "limitPx", "oid", "timestamp", "orderType",
        "origSz", "reduceOnly", "isTrigger", "triggerPx", "triggerCondition",
        "isPositionTpsl", "tif", "cloid",
    ]
    return {k: order.get(k) for k in keys if k in order}

def pct(new, old):
    if new is None or old is None or old == 0:
        return None
    return (new - old) / old * 100.0

def fmt_pct(x):
    if x is None:
        return "—"
    return f"{x:+.2f}%"

def fmt_px(x, digits=None):
    if x is None:
        return "—"
    if digits is None:
        return f"{x:.8f}".rstrip("0").rstrip(".") if abs(x) < 1 else f"{x:.2f}"
    return f"{x:.{digits}f}"

def cost_px(b):
    if not b["total"]:
        return None
    return b["entryNtl"] / b["total"]

def mtime_sh(path):
    if not os.path.exists(path):
        return None
    ts = os.path.getmtime(path)
    return datetime.datetime.fromtimestamp(ts, SH).strftime("%Y-%m-%d %H:%M:%S")

def port_8787():
    import subprocess
    try:
        p = subprocess.run(["ss", "-ltn"], capture_output=True, text=True, timeout=10)
        lines = [ln for ln in p.stdout.splitlines() if ":8787" in ln]
        if lines:
            return "listening"
        return "not_listening"
    except Exception as e:
        return f"unknown:{e}"

def dash_server_time():
    try:
        d = json.load(open(DASH))
        return d.get("server_time")
    except Exception:
        return None

def last_snapshot_block(text):
    parts = re.split(r"(?=^## 续盯快照)", text, flags=re.M)
    blocks = [p for p in parts if p.startswith("## 续盯快照")]
    return blocks[-1] if blocks else ""

def parse_prev_from_file(text):
    block = last_snapshot_block(text)
    prev = {"source": "watch-file", "rawHeader": ""}
    m = re.search(r"^## 续盯快照 — .*?/ (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)", block, re.M)
    if m:
        prev["asOfUtc"] = m.group(1)
        prev["rawHeader"] = m.group(0)
    # table rows
    for coin, key in (("UXPL", "uxpl"), ("HXMR", "hxmr")):
        row = None
        for ln in block.splitlines():
            if ln.startswith(f"| {coin} "):
                row = ln
        if not row:
            continue
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        # expected: 币, total, hold, entryNtl, L2 bid/ask, mid, ...
        rec = {}
        if len(cells) >= 4:
            rec["total"] = fnum(cells[1])
            rec["hold"] = fnum(cells[2])
            rec["entryNtl"] = fnum(cells[3])
        if len(cells) >= 5 and "/" in cells[4] and "未重拉" not in cells[4]:
            a, b = cells[4].split("/", 1)
            rec["bid"] = fnum(a)
            rec["ask"] = fnum(b)
        if len(cells) >= 6 and cells[5] not in ("—", "-", ""):
            rec["mid"] = fnum(cells[5])
        # depth columns exist only on the wider table
        if len(cells) >= 11:
            rec["bidDepthNtl1pct"] = fnum(cells[9])
            rec["askDepthNtl1pct"] = fnum(cells[10])
        prev[key] = rec
    prot = 0
    if re.search(r"保护单[：:].*保护单=([1-9]\d*)", block) or re.search(r"保护已见", block):
        prot = 1
    # explicit zero
    if re.search(r"保护单=0", block) or re.search(r"frontendOpenOrders=0", block) or "保护尚未挂上" in block:
        if not re.search(r"保护单=[1-9]", block):
            prot = 0
    prev["protectionOrderCount"] = prot
    return prev

def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    now_sh = now.astimezone(SH)
    utc_s = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sh_s = now_sh.strftime("%Y-%m-%d %H:%M:%S")

    spot = post({"type": "spotClearinghouseState", "user": ACCT})
    orders = post({"type": "frontendOpenOrders", "user": ACCT})
    b210 = post({"type": "l2Book", "coin": "@210"})
    b1193 = post({"type": "l2Book", "coin": "@1193"})
    meta = post({"type": "spotMetaAndAssetCtxs"})
    fills = post({"type": "userFills", "user": ACCT})

    bals = balances(spot)
    d210 = book_stats(b210)
    d1193 = book_stats(b1193)

    ctx_note = {}
    ctxs = meta[1] if isinstance(meta, list) and len(meta) > 1 else []
    for ctx in ctxs:
        c = ctx.get("coin")
        if c in ("@210", "@1193", "@233"):
            ctx_note[c] = {
                "midPx": ctx.get("midPx"),
                "markPx": ctx.get("markPx"),
                "dayNtlVlm": ctx.get("dayNtlVlm"),
            }

    if not isinstance(orders, list):
        orders = []
    related = [o for o in orders if isinstance(o, dict) and is_related(o)]
    prot = [o for o in orders if isinstance(o, dict) and is_protection(o)]

    # previous baseline passed in via env JSON
    prev_state = None
    prev_path = os.environ.get("RUG_PREV_STATE_FILE", "/tmp/rug_prev_state.json")
    if os.path.exists(prev_path):
        try:
            prev_state = json.load(open(prev_path))
        except Exception:
            prev_state = None

    file_text = open(SNAP).read() if os.path.exists(SNAP) else ""
    file_prev = parse_prev_from_file(file_text)

    def newer(a, b):
        if not a:
            return False
        if not b:
            return True
        return a > b

    prev = {}
    prev_label = "none"
    state_t = (prev_state or {}).get("asOfUtc")
    file_t = file_prev.get("asOfUtc")
    if prev_state and newer(state_t, file_t):
        prev = prev_state
        prev_label = f"{state_t} (routine-state)"
    elif file_t:
        # merge: file positions/prices, but if file missed a book, fall back to state same coin if state older? 
        prev = dict(file_prev)
        if prev_state:
            for k in ("uxpl", "hxmr"):
                fp = prev.get(k) or {}
                sp = prev_state.get(k) or {}
                merged = dict(sp)
                merged.update({kk: vv for kk, vv in fp.items() if vv is not None})
                prev[k] = merged
            if "protectionEverSeen" in prev_state:
                prev["protectionEverSeen"] = prev_state["protectionEverSeen"]
            if "footer" in prev_state:
                prev["footer"] = prev_state["footer"]
        prev_label = f"{file_t} (watch-file)"
    elif prev_state:
        prev = prev_state
        prev_label = f"{state_t} (routine-state)"

    ux = bals["UXPL"]
    hx = bals["HXMR"]
    ux_cost = cost_px(ux)
    hx_cost = cost_px(hx)

    prev_ux = prev.get("uxpl") or {}
    prev_hx = prev.get("hxmr") or {}

    ux_mid_chg = pct(d210["mid"], prev_ux.get("mid"))
    hx_mid_chg = pct(d1193["mid"], prev_hx.get("mid"))
    ux_cost_chg = pct(d210["mid"], ux_cost)
    hx_cost_chg = pct(d1193["mid"], hx_cost)

    prev_hx_bid_depth = prev_hx.get("bidDepthNtl1pct")
    hx_depth_ratio = None
    if prev_hx_bid_depth and prev_hx_bid_depth > 0:
        hx_depth_ratio = d1193["bidDepthNtl1pct"] / prev_hx_bid_depth

    # fills since previous snapshot time
    prev_utc = prev.get("asOfUtc") or file_t or state_t
    cutoff_ms = None
    if prev_utc:
        try:
            cutoff_ms = datetime.datetime.strptime(prev_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp() * 1000
        except Exception:
            cutoff_ms = None
    new_fills = []
    if isinstance(fills, list) and cutoff_ms is not None:
        for f in fills:
            if str(f.get("coin")) in ("@210", "@1193") and (f.get("time") or 0) > cutoff_ms:
                ts = datetime.datetime.fromtimestamp(f["time"] / 1000, datetime.timezone.utc)
                new_fills.append({
                    "utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "sh": ts.astimezone(SH).strftime("%Y-%m-%d %H:%M:%S"),
                    "coin": f.get("coin"),
                    "side": f.get("side"),
                    "dir": f.get("dir"),
                    "sz": f.get("sz"),
                    "px": f.get("px"),
                    "fee": f.get("fee"),
                    "feeToken": f.get("feeToken"),
                })
        new_fills.sort(key=lambda x: x["utc"])

    wheel_m = mtime_sh(WHEEL)
    dash_m = mtime_sh(DASH)
    dash_st = dash_server_time()
    p8787 = port_8787()

    prot_count = len(prot)
    related_count = len(related)
    frontend_count = len(orders)
    prev_prot = int(prev.get("protectionOrderCount") or 0)
    protection_ever = bool(prev.get("protectionEverSeen")) or prev_prot > 0 or prot_count > 0

    hx_ntl = (hx["total"] * d1193["mid"]) if d1193["mid"] is not None else None
    ux_ntl = (ux["total"] * d210["mid"]) if d210["mid"] is not None else None

    # Flat means the token quantity is gone, not that price collapsed.
    # A price crash with tokens still held is a red flag, not "已平净".
    flat = (
        hx["total"] <= 1e-6
        and related_count == 0
        and prot_count == 0
        and (ux["total"] <= 1e-4 or (ux_ntl is not None and ux_ntl < UXPL_DUST_NTL))
    )

    alerts = []
    # protection newly seen
    if prot_count > 0 and prev_prot == 0 and not bool(prev.get("protectionEverSeen")):
        alerts.append("protection_new")
    # protection disappeared
    if prot_count == 0 and (prev_prot > 0 or bool(prev.get("protectionEverSeen"))) and hx["total"] > 1e-8 and not flat:
        alerts.append("protection_disappeared")
    # liquidity drain
    drain = False
    if d1193["bookEmpty"]:
        drain = True
    if hx_depth_ratio is not None and hx_depth_ratio < DEPTH_DRAIN_RATIO and (prev_hx_bid_depth or 0) > 1000:
        drain = True
    if drain:
        alerts.append("liquidity_drain")
    # sudden price
    shock = False
    if hx_mid_chg is not None and abs(hx_mid_chg) >= PRICE_SHOCK_PCT:
        shock = True
    if shock:
        alerts.append("price_shock")
    if flat:
        alerts.append("flat")

    # verdict text
    if flat:
        verdict = "HXMR≈0 且无相关挂单、UXPL 仅粉尘：已平净。"
    elif "protection_new" in alerts:
        verdict = "HXMR 保护已见。"
    elif "protection_disappeared" in alerts:
        verdict = "保护曾挂上又异常消失 → Escalate。"
    elif "liquidity_drain" in alerts:
        verdict = "流动性抽干迹象 → Emergency Exit 候选（本席不执行平仓）。"
    elif "price_shock" in alerts:
        verdict = "价骤变 → Escalate。"
    elif prot_count == 0 and hx["total"] > 1e-8:
        verdict = "无新红旗。仍无保护 Escalate（状态延续，非新恶意红旗）。无抽池。维持只读，不重发、不催减仓、不建议砸盘。"
    else:
        verdict = "无实质变化。维持只读。"

    def q(b):
        return f"{b['total']:.10f}".rstrip("0").rstrip(".") if b["total"] < 1 else f"{b['total']:.6f}"

    def fmt_total(x):
        s = f"{x:.10f}".rstrip("0").rstrip(".")
        return s if s else "0"

    def fmt_entry(x):
        return f"{x:.8f}".rstrip("0").rstrip(".")

    def pair(bid, ask, coin):
        if bid is None or ask is None:
            return "—"
        if coin == "UXPL":
            return f"{bid:.6f} / {ask:.6f}"
        return f"{bid:.2f} / {ask:.2f}"

    def midfmt(mid, coin):
        if mid is None:
            return "—"
        if coin == "UXPL":
            return f"{mid:.8f}".rstrip("0").rstrip(".")
        return f"{mid:.5f}".rstrip("0").rstrip(".")

    def depthfmt(x):
        if x is None:
            return "—"
        return f"{x:.2f}"

    prev_ux_total = prev_ux.get("total")
    prev_hx_total = prev_hx.get("total")

    fill_lines = "上一快照之后无 UXPL/HXMR 新成交。"
    if new_fills:
        lines = ["上一快照之后的 UXPL/HXMR 成交："]
        for f in new_fills:
            side = f.get("dir") or f.get("side")
            lines.append(
                f"- {f['utc']} ({f['sh']} Asia/Shanghai) {f['coin']} {side} sz {f['sz']} @ {f['px']} fee {f['fee']} {f.get('feeToken') or ''}".rstrip()
            )
        fill_lines = "\n".join(lines)

    prot_desc = f"frontendOpenOrders={frontend_count}，相关挂单={related_count}，保护单={prot_count}"
    if prot_count == 0:
        prot_desc += " → **保护尚未挂上**"
    else:
        prot_desc += " → **保护已见**"

    order_lines = ""
    if related:
        order_lines = "\n相关挂单字段：\n" + "\n".join("- " + json.dumps(order_brief(o), ensure_ascii=False) for o in related)

    ctx210 = ctx_note.get("@210") or {}
    ctx1193 = ctx_note.get("@1193") or {}
    ctx233 = ctx_note.get("@233") or {}

    footer_known = (
        wheel_m and wheel_m.startswith("2026-12-08 10:40:22") and p8787 == "not_listening"
    )
    footer_line = (
        f"页脚：wheel.log mtime {wheel_m or '缺失'} Asia/Shanghai；"
        f"dashboard-state.json mtime {dash_m or '缺失'} Asia/Shanghai；"
        f"dashboard.server_time {dash_st or '缺失'}；"
        f"8787 {'未监听' if p8787 == 'not_listening' else p8787}。"
    )
    if footer_known:
        footer_line += " 与既有已知过旧态一致，不单列新恶意红旗。"

    snap = f"""
## 续盯快照 — {sh_s} Asia/Shanghai / {utc_s}
Seat: 跑路监控 (RUG) — 开闸后只读盯 HXMR 保护是否挂上、页脚、恶意信号；不发单、不持钥、不平仓、不建议砸盘
对比上一快照：{prev_label}

| 币 | total | hold | entryNtl | L2 bid/ask | mid | 成本价 | 相对上一L2 | 相对成本 | 买盘±1%名义 | 卖盘±1%名义 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| UXPL @210 | {fmt_total(ux['total'])} | {fmt_total(ux['hold'])} | {fmt_entry(ux['entryNtl'])} | {pair(d210['bid'], d210['ask'], 'UXPL')} | {midfmt(d210['mid'], 'UXPL')} | {fmt_px(ux_cost, 8) if ux_cost else '—'} | {fmt_pct(ux_mid_chg)} | {fmt_pct(ux_cost_chg)} | {depthfmt(d210['bidDepthNtl1pct'])} | {depthfmt(d210['askDepthNtl1pct'])} |
| HXMR @1193 | {fmt_total(hx['total'])} | {fmt_total(hx['hold'])} | {fmt_entry(hx['entryNtl'])} | {pair(d1193['bid'], d1193['ask'], 'HXMR')} | {midfmt(d1193['mid'], 'HXMR')} | {fmt_px(hx_cost, 9) if hx_cost else '—'} | {fmt_pct(hx_mid_chg)} | {fmt_pct(hx_cost_chg)} | {depthfmt(d1193['bidDepthNtl1pct'])} | {depthfmt(d1193['askDepthNtl1pct'])} |

保护单：{prot_desc}。hold UXPL={fmt_total(ux['hold'])} HXMR={fmt_total(hx['hold'])}。
数量对比上一快照：UXPL {prev_ux_total if prev_ux_total is not None else '—'} → {fmt_total(ux['total'])}；HXMR {prev_hx_total if prev_hx_total is not None else '—'} → {fmt_total(hx['total'])}。
{fill_lines}
spotMeta ctx 按 ctx.coin：@210 midPx={ctx210.get('midPx')}；@1193 midPx={ctx1193.get('midPx')}；@233 dayNtlVlm={ctx233.get('dayNtlVlm')}（空簿，不用作标价）。
标价只用 L2：UXPL=@210，HXMR=@1193。
{footer_line}{order_lines}
判定：{verdict}
"""
    skip_append = False
    if file_t:
        try:
            last_dt = datetime.datetime.strptime(file_t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            age = (now - last_dt).total_seconds()
            # Avoid a second snapshot if this same fire re-runs the saved script within 3 minutes and nothing qualifies.
            if age < 300 and not alerts:
                skip_append = True
        except Exception:
            skip_append = False
    if not skip_append:
        with open(SNAP, "a") as f:
            if file_text and not file_text.endswith("\n"):
                f.write("\n")
            f.write(snap if snap.startswith("\n") else "\n" + snap)

    new_state = {
        "asOfUtc": utc_s,
        "asOfSh": sh_s,
        "uxpl": {
            "total": ux["total"],
            "hold": ux["hold"],
            "entryNtl": ux["entryNtl"],
            "bid": d210["bid"],
            "ask": d210["ask"],
            "mid": d210["mid"],
            "bidDepthNtl1pct": d210["bidDepthNtl1pct"],
            "askDepthNtl1pct": d210["askDepthNtl1pct"],
            "bookEmpty": d210["bookEmpty"],
        },
        "hxmr": {
            "total": hx["total"],
            "hold": hx["hold"],
            "entryNtl": hx["entryNtl"],
            "bid": d1193["bid"],
            "ask": d1193["ask"],
            "mid": d1193["mid"],
            "bidDepthNtl1pct": d1193["bidDepthNtl1pct"],
            "askDepthNtl1pct": d1193["askDepthNtl1pct"],
            "bookEmpty": d1193["bookEmpty"],
        },
        "protectionOrderCount": prot_count,
        "relatedOpenOrders": related_count,
        "frontendOpenOrders": frontend_count,
        "protectionEverSeen": bool(protection_ever and (prot_count > 0 or prev.get("protectionEverSeen") or prev_prot > 0)),
        "footer": {
            "wheelMtimeSh": wheel_m,
            "dashboardMtimeSh": dash_m,
            "dashboardServerTime": dash_st,
            "port8787": p8787,
        },
    }
    # protectionEverSeen sticky if ever seen
    if prot_count > 0 or prev_prot > 0 or bool(prev.get("protectionEverSeen")):
        new_state["protectionEverSeen"] = True
    else:
        new_state["protectionEverSeen"] = False

    result = {
        "asOfUtc": utc_s,
        "asOfSh": sh_s,
        "prevLabel": prev_label,
        "alerts": alerts,
        "flat": flat,
        "protCount": prot_count,
        "relatedCount": related_count,
        "frontendCount": frontend_count,
        "hxmr": new_state["hxmr"],
        "uxpl": new_state["uxpl"],
        "hxNtl": hx_ntl,
        "uxNtl": ux_ntl,
        "hxMidChgPct": hx_mid_chg,
        "uxMidChgPct": ux_mid_chg,
        "hxDepthRatio": hx_depth_ratio,
        "orders": [order_brief(o) for o in related],
        "footer": new_state["footer"],
        "verdict": verdict,
        "newState": new_state,
        "snapshotAppended": (not skip_append),
    }
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()
