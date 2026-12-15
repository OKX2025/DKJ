#!/usr/bin/env python3
"""HL open-position read-only rug watch. Prints alert text only when a new condition qualifies."""
import json, os, re, datetime, urllib.request, subprocess
from zoneinfo import ZoneInfo

API = "https://api.hyperliquid.xyz/info"
ACCT = "0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658"
SNAP = "/home/box/trading-desk/watch/2026-12-08-uxpl-hxmr-rug-alert.md"
STATE = "/home/box/trading-desk/watch/rug_prev_state.json"
WHEEL = "/home/box/trading-desk/wheel.log"
DASH = "/home/box/trading-desk/dashboard-state.json"
SH = ZoneInfo("Asia/Shanghai")
DUST = 0.05
PRICE_SHOCK_PCT = 10.0
DEPTH_DRAIN_RATIO = 0.20

def post(body):
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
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

def mtime_sh(path):
    if not os.path.exists(path):
        return None
    return datetime.datetime.fromtimestamp(os.path.getmtime(path), SH).strftime("%Y-%m-%d %H:%M:%S")

def port_8787():
    try:
        p = subprocess.run(["ss", "-ltn"], capture_output=True, text=True, timeout=10)
        return "listening" if any(":8787" in ln for ln in p.stdout.splitlines()) else "not_listening"
    except Exception:
        return "unknown"

def dash_server_time():
    try:
        return json.load(open(DASH)).get("server_time")
    except Exception:
        return None

def pct(new, old):
    if new is None or old is None or old == 0:
        return None
    return (new - old) / old * 100.0

def fmt_pct(x):
    return "—" if x is None else f"{x:+.2f}%"

def fmt_num(x, d=8):
    if x is None:
        return "—"
    s = f"{x:.{d}f}".rstrip("0").rstrip(".")
    return s if s else "0"

def pair_map(meta):
    tokens = {t.get("index"): t.get("name") for t in meta[0].get("tokens") or []}
    # Prefer USDC-quoted spot pair (quote token index 0). Never pick UXPL/USDH @233.
    out = {}
    for u in meta[0].get("universe") or []:
        toks = u.get("tokens") or []
        if len(toks) < 2:
            continue
        base = tokens.get(toks[0])
        quote = tokens.get(toks[1])
        name = u.get("name")
        if not base or not name:
            continue
        if quote == "USDC":
            out[base] = name
        elif base not in out and quote != "USDH":
            out[base] = name
    # pinned liquid books
    out["UXPL"] = "@210"
    out["BASED"] = "@305"
    out["HXMR"] = "@1193"
    return out

def ctx_by_coin(meta):
    out = {}
    ctxs = meta[1] if isinstance(meta, list) and len(meta) > 1 else []
    for ctx in ctxs:
        c = ctx.get("coin")
        if c:
            out[c] = ctx
    return out

def is_sell(order):
    side = str(order.get("side") or "")
    return side in ("A", "Sell", "sell", "S")

def is_protection(order):
    return bool(order.get("reduceOnly")) or bool(order.get("isTrigger")) or bool(order.get("isPositionTpsl")) or is_sell(order)

def order_brief(order):
    keys = ["coin","side","sz","limitPx","oid","orderType","reduceOnly","isTrigger","triggerPx","isPositionTpsl","tif"]
    return {k: order.get(k) for k in keys if k in order}

def last_snapshot_block(text):
    parts = re.split(r"(?=^## 续盯快照)", text, flags=re.M)
    blocks = [p for p in parts if p.startswith("## 续盯快照") and not p.startswith("## 续盯快照更正")]
    return blocks[-1] if blocks else ""

def parse_snapshot_positions(block):
    prev = {}
    m = re.search(r"/ (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)", block)
    if m:
        prev["asOfUtc"] = m.group(1)
    # table rows starting with coin
    for ln in block.splitlines():
        if not ln.startswith("| "):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if not cells or cells[0] in ("币", "---") or cells[0].startswith("---"):
            continue
        coin = cells[0].split()[0]
        if coin in ("币",):
            continue
        rec = {"coin": coin}
        # detect layout: if second cell looks like @pair
        idx = 1
        if len(cells) > 1 and (cells[1].startswith("@") or cells[1] in ("—", "-")):
            rec["pair"] = None if cells[1] in ("—", "-") else cells[1]
            idx = 2
        def grab(i):
            if i < len(cells):
                return fnum(cells[i])
            return None
        rec["total"] = grab(idx)
        rec["hold"] = grab(idx + 1)
        rec["entryNtl"] = grab(idx + 2)
        ba = cells[idx + 3] if idx + 3 < len(cells) else ""
        if "/" in ba and "未重拉" not in ba:
            a, b = ba.split("/", 1)
            rec["bid"] = fnum(a)
            rec["ask"] = fnum(b)
        rec["mid"] = grab(idx + 4)
        # depth: last two numeric-looking columns if wide
        if len(cells) >= 11:
            rec["bidDepthNtl1pct"] = fnum(cells[-2])
            rec["askDepthNtl1pct"] = fnum(cells[-1])
        prev[coin] = rec
    # prose 15:54 style
    if "UXPL" not in prev:
        m = re.search(r"([\d.]+)\s*UXPL", block)
        if m:
            prev["UXPL"] = {"coin": "UXPL", "total": fnum(m.group(1))}
        m = re.search(r"L2 @210 bid/ask\s*([\d.]+)\s*/\s*([\d.]+)\s*mid≈\s*([\d.]+)", block)
        if m and "UXPL" in prev:
            prev["UXPL"]["bid"] = fnum(m.group(1))
            prev["UXPL"]["ask"] = fnum(m.group(2))
            prev["UXPL"]["mid"] = fnum(m.group(3))
        m = re.search(r"bid±1% depth\s*≈\s*([\d.]+)\s*k", block)
        if m and "UXPL" in prev:
            prev["UXPL"]["bidDepthNtl1pct"] = fnum(m.group(1)) * 1000
        m = re.search(r"entryNtl≈\s*([\d.]+)", block)
        if m and "UXPL" in prev:
            prev["UXPL"]["entryNtl"] = fnum(m.group(1))
    prot = 0
    if re.search(r"保护单=[1-9]", block) or re.search(r"保护已见", block):
        prot = 1
    if re.search(r"保护单=0", block) or "保护尚未挂上" in block or "frontendOpenOrders=0" in block:
        if not re.search(r"保护单=[1-9]", block):
            prot = 0
    prev["protectionOrderCount"] = prot
    main = None
    mm = re.search(r"主仓[：:]\s*仍为\s*([A-Z0-9]+)", block)
    if mm:
        main = mm.group(1)
    elif "主敞口 UXPL" in block or "POSITION / HL-SPOT-UXPL" in block:
        main = "UXPL"
    elif "HXMR 无保护 Escalate（主敞口）" in block:
        main = "HXMR"
    prev["main"] = main
    return prev

def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    utc_s = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sh_s = now.astimezone(SH).strftime("%Y-%m-%d %H:%M:%S")

    spot = post({"type": "spotClearinghouseState", "user": ACCT})
    perp = post({"type": "clearinghouseState", "user": ACCT})
    orders = post({"type": "frontendOpenOrders", "user": ACCT})
    fills = post({"type": "userFills", "user": ACCT})
    meta = post({"type": "spotMetaAndAssetCtxs"})
    pmap = pair_map(meta)
    ctxs = ctx_by_coin(meta)

    if not isinstance(orders, list):
        orders = []
    perp_positions = perp.get("assetPositions") or []

    balances = []
    for b in spot.get("balances") or []:
        balances.append({
            "coin": b.get("coin"),
            "total": fnum(b.get("total")) or 0.0,
            "hold": fnum(b.get("hold")) or 0.0,
            "entryNtl": fnum(b.get("entryNtl")) or 0.0,
        })

    # pull books for non-cash tokens that are not dust by entryNtl alone? Need notional, so pull books for all non-USDC with balance.
    books = {}
    for b in balances:
        coin = b["coin"]
        if coin == "USDC" or b["total"] == 0:
            continue
        pair = pmap.get(coin)
        if not pair or pair in books:
            continue
        books[pair] = book_stats(post({"type": "l2Book", "coin": pair}))

    rows = []
    for b in balances:
        coin = b["coin"]
        if coin == "USDC":
            rows.append({**b, "pair": None, "mid": None, "ntl": b["total"], "dust": True, "cash": True,
                         "bid": None, "ask": None, "bidDepthNtl1pct": None, "askDepthNtl1pct": None, "bookEmpty": False})
            continue
        pair = pmap.get(coin)
        bk = books.get(pair) or {}
        mid = bk.get("mid")
        ntl = (b["total"] * mid) if mid is not None else None
        dust = (b["entryNtl"] < DUST) or (ntl is not None and abs(ntl) < DUST)
        cost = (b["entryNtl"] / b["total"]) if b["total"] else None
        rows.append({
            **b,
            "pair": pair,
            "bid": bk.get("bid"),
            "ask": bk.get("ask"),
            "mid": mid,
            "ntl": ntl,
            "cost": cost,
            "dust": dust,
            "cash": False,
            "bidDepthNtl1pct": bk.get("bidDepthNtl1pct"),
            "askDepthNtl1pct": bk.get("askDepthNtl1pct"),
            "bookEmpty": bk.get("bookEmpty"),
        })

    nondust = [r for r in rows if not r.get("cash") and not r.get("dust") and r["total"] > 0]
    nondust.sort(key=lambda r: r.get("ntl") or 0, reverse=True)
    main_coin = nondust[0]["coin"] if nondust else None

    prot_orders = [o for o in orders if isinstance(o, dict) and is_protection(o)]
    # related: orders on pairs of held non-cash tokens or perp coins
    held_pairs = set()
    for r in rows:
        if r.get("pair") and r["total"] > 0 and not r.get("cash"):
            held_pairs.add(r["pair"])
            held_pairs.add(r["coin"])
    related = []
    for o in orders:
        if not isinstance(o, dict):
            continue
        c = str(o.get("coin") or "")
        if c in held_pairs or is_protection(o):
            related.append(o)

    file_text = open(SNAP).read() if os.path.exists(SNAP) else ""
    file_prev = parse_snapshot_positions(last_snapshot_block(file_text))
    disk_state = {}
    if os.path.exists(STATE):
        try:
            disk_state = json.load(open(STATE))
        except Exception:
            disk_state = {}

    # baseline: newer of file snapshot and disk state
    def ts_of(d):
        return (d or {}).get("asOfUtc") or ""
    prev = file_prev
    prev_src = "watch-file"
    if ts_of(disk_state) > ts_of(file_prev):
        prev = disk_state
        prev_src = "disk-state"
    prev_utc = prev.get("asOfUtc")

    prev_main = prev.get("main")
    if not prev_main:
        # infer from nondust notionals in previous positions if present
        cands = []
        for coin in ("UXPL", "HXMR", "BASED", "HYPE"):
            rec = prev.get(coin) or {}
            if isinstance(rec, dict) and rec.get("total"):
                cands.append((coin, rec))
        # known 15:54 main UXPL if prose
        if "主敞口 UXPL" in last_snapshot_block(file_text) or "HL-SPOT-UXPL" in last_snapshot_block(file_text):
            prev_main = "UXPL"

    protection_ever = bool(prev.get("protectionEverSeen")) or int(prev.get("protectionOrderCount") or 0) > 0
    prot_count = len(prot_orders)

    # fills since prev
    cutoff_ms = None
    if prev_utc:
        try:
            cutoff_ms = datetime.datetime.strptime(prev_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp() * 1000
        except Exception:
            cutoff_ms = None
    new_fills = []
    if isinstance(fills, list) and cutoff_ms is not None:
        for f in fills:
            if (f.get("time") or 0) > cutoff_ms:
                coin = str(f.get("coin") or "")
                if coin in held_pairs or coin in ("@210", "@305", "@1193", "@107"):
                    ts = datetime.datetime.fromtimestamp(f["time"] / 1000, datetime.timezone.utc)
                    new_fills.append({
                        "utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "sh": ts.astimezone(SH).strftime("%Y-%m-%d %H:%M:%S"),
                        "coin": coin,
                        "dir": f.get("dir") or f.get("side"),
                        "sz": f.get("sz"),
                        "px": f.get("px"),
                    })
        new_fills.sort(key=lambda x: x["utc"])

    alerts = []  # list of dicts

    # protection disappeared
    if prot_count == 0 and protection_ever and nondust:
        alerts.append({
            "kind": "protection_disappeared",
            "action": "Escalate",
            "coin": main_coin,
            "flag": "保护曾挂上又消失，当前非粉尘仓无保护挂单",
        })

    # liquidity drain / price shock: only the main non-dust position.
    # Small non-dust remnants (e.g. HYPE ~0.3 USDC) have noisy book depth and are not desk red flags.
    for r in nondust:
        if main_coin and r["coin"] != main_coin:
            continue
        coin = r["coin"]
        prev_r = prev.get(coin) if isinstance(prev.get(coin), dict) else {}
        # disk state uses lowercase keys
        if not prev_r:
            prev_r = prev.get(coin.lower()) if isinstance(prev.get(coin.lower()), dict) else {}
        mid_chg = pct(r.get("mid"), prev_r.get("mid"))
        cost_chg = pct(r.get("mid"), r.get("cost"))
        prev_depth = prev_r.get("bidDepthNtl1pct")
        depth_ratio = None
        if prev_depth and prev_depth > 0 and r.get("bidDepthNtl1pct") is not None:
            depth_ratio = r["bidDepthNtl1pct"] / prev_depth
        drain = bool(r.get("bookEmpty"))
        if depth_ratio is not None and depth_ratio < DEPTH_DRAIN_RATIO and (prev_depth or 0) > 1000:
            drain = True
        if drain:
            alerts.append({
                "kind": "liquidity_drain",
                "action": "Emergency Exit",
                "coin": coin,
                "flag": f"{coin} 簿深抽干或买盘±1%名义骤降（ratio={depth_ratio if depth_ratio is not None else 'n/a'}）",
                "mid_chg": mid_chg,
            })
        shock = mid_chg is not None and abs(mid_chg) >= PRICE_SHOCK_PCT
        if shock:
            alerts.append({
                "kind": "price_shock",
                "action": "Escalate",
                "coin": coin,
                "flag": f"{coin} 价相对上一 L2 mid 骤变 {fmt_pct(mid_chg)}",
                "mid_chg": mid_chg,
                "cost_chg": cost_chg,
            })
        # unprotected + depth worsening but not full drain: depth ratio < 0.5 and no protection
        if (not drain) and prot_count == 0 and depth_ratio is not None and depth_ratio < 0.5 and (prev_depth or 0) > 1000:
            alerts.append({
                "kind": "unprotected_depth_worse",
                "action": "Escalate",
                "coin": coin,
                "flag": f"{coin} 非粉尘仓无保护且簿深恶化（买盘±1%为上一快照的 {depth_ratio:.0%}）",
            })

    # main switch
    switched = bool(main_coin and prev_main and main_coin != prev_main)
    if switched and prot_count == 0:
        alerts.append({
            "kind": "main_switch_unprotected",
            "action": "Escalate",
            "coin": main_coin,
            "flag": f"主仓标的切换 {prev_main}→{main_coin}，新主仓无保护",
        })

    perp_nonzero = len(perp_positions) > 0
    flat = (len(nondust) == 0) and (not perp_nonzero) and len(related) == 0 and len(orders) == 0
    if flat:
        alerts.append({
            "kind": "flat",
            "action": "已平净",
            "coin": "—",
            "flag": "所有非粉尘 spot 与 perp 均为 0 且无相关挂单",
        })

    wheel_m = mtime_sh(WHEEL)
    dash_m = mtime_sh(DASH)
    dash_st = dash_server_time()
    p8787 = port_8787()

    # build snapshot markdown
    def row_line(r):
        dust_s = "现金" if r.get("cash") else ("是" if r.get("dust") else ("否（主仓）" if r["coin"] == main_coin else "否（小额，非主仓）"))
        pair = r.get("pair") or "—"
        ba = "—"
        if r.get("bid") is not None and r.get("ask") is not None:
            ba = f"{fmt_num(r['bid'], 8)} / {fmt_num(r['ask'], 8)}"
        return "| {coin} | {pair} | {total} | {hold} | {entry} | {ba} | {mid} | {cost} | {ntl} | {dust} | {bd} | {ad} |".format(
            coin=r["coin"],
            pair=pair,
            total=fmt_num(r["total"], 10),
            hold=fmt_num(r["hold"], 8),
            entry=fmt_num(r["entryNtl"], 8),
            ba=ba,
            mid=fmt_num(r.get("mid"), 8),
            cost=fmt_num(r.get("cost"), 8),
            ntl=fmt_num(r.get("ntl"), 4),
            dust=dust_s,
            bd=fmt_num(r.get("bidDepthNtl1pct"), 2),
            ad=fmt_num(r.get("askDepthNtl1pct"), 2),
        )

    # order rows: non-cash first by ntl desc, cash last
    show = [r for r in rows if not r.get("cash")]
    show.sort(key=lambda r: (r.get("ntl") or 0), reverse=True)
    show += [r for r in rows if r.get("cash")]

    qty_bits = []
    for r in show:
        if r.get("cash"):
            continue
        prev_r = prev.get(r["coin"]) if isinstance(prev.get(r["coin"]), dict) else {}
        if not prev_r:
            prev_r = prev.get(r["coin"].lower()) if isinstance(prev.get(str(r["coin"]).lower()), dict) else {}
        pt = prev_r.get("total")
        qty_bits.append(f"{r['coin']} {fmt_num(pt, 10) if pt is not None else '—'} → {fmt_num(r['total'], 10)}")

    if new_fills:
        fill_lines = "上一快照之后的相关成交："
        for f in new_fills:
            fill_lines += f"\n- {f['utc']} ({f['sh']} Asia/Shanghai) {f['coin']} {f['dir']} sz {f['sz']} @ {f['px']}"
    else:
        fill_lines = "上一快照之后无相关新成交。"

    ctx_bits = []
    for pair in ("@210", "@305", "@1193", "@107", "@233"):
        c = ctxs.get(pair) or {}
        if pair == "@233":
            ctx_bits.append(f"@233 dayNtlVlm={c.get('dayNtlVlm')}（空簿，不用作标价）")
        else:
            ctx_bits.append(f"{pair} midPx={c.get('midPx')}")

    prot_desc = f"frontendOpenOrders={len(orders)}，相关挂单={len(related)}，保护单={prot_count}"
    if prot_count == 0:
        prot_desc += " → 保护尚未挂上"
    else:
        prot_desc += " → 保护已见"

    if flat:
        verdict = "已平净。"
    elif any(a["kind"] == "liquidity_drain" for a in alerts):
        verdict = "抽池/簿深抽干 → Emergency Exit 候选（本席不执行平仓）。抄送环心调度+首席+离场。"
    elif any(a["kind"] == "protection_disappeared" for a in alerts):
        verdict = "保护曾挂又消失 → Escalate。抄送环心调度+首席+离场。"
    elif any(a["kind"] == "price_shock" for a in alerts):
        verdict = "价骤变 → Escalate。抄送环心调度+首席+离场。"
    elif any(a["kind"] == "main_switch_unprotected" for a in alerts):
        verdict = "主仓切换且新主仓无保护 → Escalate 一次。抄送环心调度+首席+离场。"
    elif any(a["kind"] == "unprotected_depth_worse" for a in alerts):
        verdict = "非粉尘仓无保护且簿深恶化 → Escalate。抄送环心调度+首席+离场。"
    else:
        verdict = "无新红旗。无保护若为既有延续则不重发。维持只读，不催用户、不建议砸盘。"

    main_note = f"主仓：{main_coin or '无非粉尘现货'}"
    if prev_main and main_coin and prev_main != main_coin:
        main_note = f"主仓标的切换：{prev_main} → {main_coin}"
    elif prev_main and main_coin == prev_main:
        main_note = f"主仓：仍为 {main_coin}，未切换"

    snap = f"""
## 续盯快照 — {sh_s} Asia/Shanghai / {utc_s}
Seat: 跑路监控 (RUG) — 用户收口后盯全部现仓；只读、不发单、不持钥、不单独平仓
对比上一快照：{prev_utc or 'none'} ({prev_src})

| 币 | 簿 | total | hold | entryNtl | L2 bid/ask | mid | 成本价 | 名义 L2 mid×total | 粉尘 | 买盘±1%名义 | 卖盘±1%名义 |
|---|---|---:|---:|---:|---|---:|---:|---:|---|---:|---:|
""" + "\n".join(row_line(r) for r in show) + f"""

保护相关挂单：{prot_desc}。perp assetPositions={len(perp_positions)}。
数量对比上一快照：{'；'.join(qty_bits)}。
{fill_lines}
spotMeta ctx 按 ctx.coin：{'；'.join(ctx_bits)}。
标价只用 L2 universe：UXPL=@210，BASED=@305，HXMR=@1193。
{main_note}。
页脚：wheel.log mtime {wheel_m or '缺失'} Asia/Shanghai；dashboard-state.json mtime {dash_m or '缺失'} Asia/Shanghai；dashboard.server_time {dash_st or '缺失'}；8787 {'未监听' if p8787 == 'not_listening' else p8787}。
判定：{verdict}
"""

    # skip duplicate append if last snapshot < 180s and no alerts
    skip_append = False
    if prev_utc:
        try:
            last_dt = datetime.datetime.strptime(prev_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            if (now - last_dt).total_seconds() < 180 and not alerts:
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
        "main": main_coin,
        "protectionOrderCount": prot_count,
        "relatedOpenOrders": len(related),
        "frontendOpenOrders": len(orders),
        "protectionEverSeen": bool(protection_ever or prot_count > 0),
        "perpPositions": len(perp_positions),
        "footer": {
            "wheelMtimeSh": wheel_m,
            "dashboardMtimeSh": dash_m,
            "dashboardServerTime": dash_st,
            "port8787": p8787,
        },
    }
    for r in rows:
        if r.get("cash"):
            continue
        new_state[r["coin"]] = {
            "pair": r.get("pair"),
            "total": r["total"],
            "hold": r["hold"],
            "entryNtl": r["entryNtl"],
            "bid": r.get("bid"),
            "ask": r.get("ask"),
            "mid": r.get("mid"),
            "ntl": r.get("ntl"),
            "bidDepthNtl1pct": r.get("bidDepthNtl1pct"),
            "askDepthNtl1pct": r.get("askDepthNtl1pct"),
            "bookEmpty": r.get("bookEmpty"),
            "dust": r.get("dust"),
        }
    with open(STATE, "w") as f:
        json.dump(new_state, f, ensure_ascii=False)

    # stdout: only qualifying alerts
    if not alerts:
        return

    lines = []
    for a in alerts:
        coin = a.get("coin") or "—"
        lines.append(f"POSITION / TICKET-ID: HL-SPOT-{coin}")
        lines.append(f"Red Flag: {a['flag']}")
        lines.append(f"Evidence UTC: {utc_s} account {ACCT} spotClearinghouseState + clearinghouseState + frontendOpenOrders + l2Book")
        lines.append(f"Recommended Action: {a['action']}")
        lines.append("抄送：环心调度、首席、离场")
        lines.append("")
    if flat:
        lines.append("instruction_says_stop: 已平净，应删除本例程 HL 现仓只读续盯。")
    print("\n".join(lines).strip())

if __name__ == "__main__":
    main()
