#!/usr/bin/env python3
"""Read-only Hyperliquid 15-minute market scan. Never calls /exchange."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any

BASE = "https://api.hyperliquid.xyz"
NETWORK = "mainnet"
ACCOUNT = "0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658"
RULES_PATH = "/workspace/trading-desk/strategies/confirmed-move-scan-v0/RULES.md"
PLAYBOOK_PATH = "/workspace/trading-desk/watch/15m-scan-playbook.md"
SCANS_DIR = "/workspace/trading-desk/watch/scans"
TIMEOUT_S = 15
STALE_BOOK_MS = 15 * 60 * 1000
MAX_SHORTLIST = 12
PREV_CHANGE_MAX_AGE_S = 45 * 60
MIN_MOVER_DAY_VLM = 100_000.0
OFFICIAL_TOP_VLM = 6
OFFICIAL_TOP_CHG = 4
HIP3_TOP_VLM = 3
HIP3_TOP_CHG = 2
SPOT_TOP_VLM = 2
SPOT_TOP_CHG = 1
PREV_MOVE_TOP = 5


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def iso_compact(dt: datetime) -> str:
    return dt.strftime("%Y%m%d-%H%M")


def fnum(x: Any) -> float | None:
    if x is None or x == "":
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fmt_px(x: float | None) -> str:
    if x is None:
        return "unavailable"
    if x >= 1000:
        return f"{x:,.2f}"
    if x >= 1:
        return f"{x:.6f}".rstrip("0").rstrip(".")
    return f"{x:.10f}".rstrip("0").rstrip(".")


def fmt_usd(x: float | None) -> str:
    if x is None:
        return "unavailable"
    ax = abs(x)
    sign = "-" if x < 0 else ""
    if ax >= 1_000_000_000:
        return sign + "$" + f"{ax / 1_000_000_000:.2f}B"
    if ax >= 1_000_000:
        return sign + "$" + f"{ax / 1_000_000:.2f}M"
    if ax >= 1_000:
        return sign + "$" + f"{ax / 1_000:.1f}k"
    if ax >= 1:
        return sign + "$" + f"{ax:.2f}"
    return sign + "$" + f"{ax:.4f}"


def fmt_pct(x: float | None, digits: int = 2) -> str:
    if x is None:
        return "unavailable"
    return f"{x * 100:+.{digits}f}%"


def fmt_bps(x: float | None, digits: int = 1) -> str:
    if x is None:
        return "unavailable"
    return f"{x:.{digits}f} bps"


def fmt_funding_hourly(x: float | None) -> str:
    if x is None:
        return "unavailable"
    pct_h = x * 100
    ann = x * 24 * 365 * 100
    return f"{pct_h:.5f}%/h (derived ann. {ann:.1f}%)"


class HlInfo:
    def __init__(self) -> None:
        self.failures: list[dict[str, Any]] = []

    def post(self, body: dict[str, Any], label: str) -> dict[str, Any]:
        t0 = time.time()
        req = urllib.request.Request(
            BASE + "/info",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        started = utcnow()
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
                raw = resp.read()
                status = resp.status
            data = json.loads(raw)
            return {
                "ok": True,
                "data": data,
                "status": status,
                "utc": utcnow(),
                "started": started,
                "ms": int((time.time() - t0) * 1000),
                "error": None,
                "label": label,
                "bytes": len(raw),
            }
        except Exception as e:
            rec = {
                "ok": False,
                "data": None,
                "status": None,
                "utc": utcnow(),
                "started": started,
                "ms": int((time.time() - t0) * 1000),
                "error": f"{type(e).__name__}: {e}",
                "label": label,
                "bytes": 0,
            }
            self.failures.append({"label": label, "error": rec["error"], "utc": iso(rec["utc"])})
            return rec

def parse_rules_status(text: str) -> dict[str, Any]:
    frozen = False
    draft = False
    status_line = ""
    for line in text.splitlines():
        s = line.strip()
        if s.lower().startswith("- status:"):
            status_line = s
            low = s.lower()
            if "not frozen" in low or "draft" in low:
                draft = True
            if "frozen" in low and "not frozen" not in low and "unfrozen" not in low:
                frozen = True
            break
    if draft:
        frozen = False
    return {
        "frozen": frozen,
        "draft": (not frozen),
        "status_line": status_line or "unavailable (no Status line found)",
        "path": RULES_PATH,
    }


def chg(px: float | None, prev: float | None) -> float | None:
    if px is None or prev is None or prev == 0:
        return None
    return px / prev - 1.0


def div_bps(mark: float | None, oracle: float | None) -> float | None:
    if mark is None or oracle is None or oracle <= 0:
        return None
    return (mark / oracle - 1.0) * 10_000


def ingest_perp_meta(rec: dict[str, Any], dex: str | None, rows: list[dict[str, Any]]) -> None:
    if not rec["ok"] or rec["data"] is None:
        return
    data = rec["data"]
    if not isinstance(data, list) or len(data) < 2:
        rec["ok"] = False
        rec["error"] = "unexpected metaAndAssetCtxs shape"
        return
    meta, ctxs = data[0], data[1]
    universe = meta.get("universe") if isinstance(meta, dict) else None
    if not isinstance(universe, list) or not isinstance(ctxs, list):
        rec["ok"] = False
        rec["error"] = "missing universe or ctxs"
        return
    n = min(len(universe), len(ctxs))
    for i in range(n):
        m = universe[i] or {}
        c = ctxs[i] or {}
        raw_name = m.get("name")
        if not raw_name:
            continue
        if m.get("isDelisted"):
            continue
        if dex:
            coin = raw_name if raw_name.startswith(dex + ":") else f"{dex}:{raw_name}"
            venue = "hip3"
        else:
            coin = raw_name
            venue = "perp"
        mark = fnum(c.get("markPx"))
        mid = fnum(c.get("midPx")) if c.get("midPx") is not None else mark
        oracle = fnum(c.get("oraclePx"))
        prev = fnum(c.get("prevDayPx"))
        oi = fnum(c.get("openInterest"))
        oi_ntl = (oi * mark) if (oi is not None and mark is not None) else None
        rows.append(
            {
                "coin": coin,
                "display": coin,
                "raw_name": raw_name,
                "venue": venue,
                "dex": dex or "hl",
                "mid": mid,
                "mark": mark,
                "oracle": oracle,
                "prevDayPx": prev,
                "chg24h": chg(mark if mark is not None else mid, prev),
                "funding": fnum(c.get("funding")),
                "openInterest": oi,
                "oiNotional": oi_ntl,
                "dayNtlVlm": fnum(c.get("dayNtlVlm")),
                "divBps": div_bps(mark, oracle),
                "maxLeverage": m.get("maxLeverage"),
                "onlyIsolated": m.get("onlyIsolated"),
                "src_utc": iso(rec["utc"]),
                "src_ms": rec["ms"],
                "source": "metaAndAssetCtxs" + (f" dex={dex}" if dex else ""),
            }
        )


def ingest_spot_meta(rec: dict[str, Any], rows: list[dict[str, Any]]) -> None:
    if not rec["ok"] or rec["data"] is None:
        return
    data = rec["data"]
    if not isinstance(data, list) or len(data) < 2:
        rec["ok"] = False
        rec["error"] = "unexpected spotMetaAndAssetCtxs shape"
        return
    meta, ctxs = data[0], data[1]
    universe = meta.get("universe") if isinstance(meta, dict) else None
    if not isinstance(universe, list) or not isinstance(ctxs, list):
        rec["ok"] = False
        rec["error"] = "missing spot universe or ctxs"
        return
    tokens_by_index = {t.get("index"): t for t in (meta.get("tokens") or []) if isinstance(t, dict)}
    n = min(len(universe), len(ctxs))
    for i in range(n):
        m = universe[i] or {}
        c = ctxs[i] or {}
        name = m.get("name")
        if not name or m.get("isDelisted"):
            continue
        mid = fnum(c.get("midPx"))
        mark = fnum(c.get("markPx"))
        prev = fnum(c.get("prevDayPx"))
        px = mark if mark is not None else mid
        token_names = []
        for ti in (m.get("tokens") or []):
            tok = tokens_by_index.get(ti) or {}
            token_names.append(tok.get("name") or ("idx" + str(ti)))
        pair = "/".join(token_names) if token_names else ""
        if pair and name.startswith("@"):
            display = pair + " (" + name + ")"
        else:
            display = pair or name
        rows.append(
            {
                "coin": name,
                "display": display,
                "raw_name": name,
                "venue": "spot",
                "dex": "spot",
                "mid": mid,
                "mark": mark,
                "oracle": None,
                "prevDayPx": prev,
                "chg24h": chg(px, prev),
                "funding": None,
                "openInterest": None,
                "oiNotional": None,
                "dayNtlVlm": fnum(c.get("dayNtlVlm")),
                "divBps": None,
                "maxLeverage": None,
                "onlyIsolated": None,
                "src_utc": iso(rec["utc"]),
                "src_ms": rec["ms"],
                "source": "spotMetaAndAssetCtxs",
            }
        )


def book_metrics(data: Any) -> dict[str, Any]:
    out: dict[str, Any] = {
        "ok": False,
        "time_ms": None,
        "spread_bps": None,
        "best_bid": None,
        "best_ask": None,
        "mid": None,
        "n_bid": 0,
        "n_ask": 0,
        "reach_bid_bps": None,
        "reach_ask_bps": None,
        "bid_5": 0.0,
        "ask_5": 0.0,
        "bid_10": 0.0,
        "ask_10": 0.0,
        "bid_25": 0.0,
        "ask_25": 0.0,
        "bid_25_floor": False,
        "ask_25_floor": False,
        "bid_ntl_10": 0.0,
        "ask_ntl_10": 0.0,
        "error": None,
    }
    if not isinstance(data, dict):
        out["error"] = "unexpected l2Book shape"
        return out
    levels = data.get("levels")
    t = data.get("time")
    out["time_ms"] = t if isinstance(t, (int, float)) else None
    if not isinstance(levels, list) or len(levels) < 2:
        out["error"] = "missing levels"
        return out
    bids, asks = levels[0] or [], levels[1] or []
    out["n_bid"] = len(bids)
    out["n_ask"] = len(asks)
    if not bids or not asks:
        out["error"] = "empty side"
        out["ok"] = True
        if bids:
            out["best_bid"] = fnum(bids[0].get("px"))
        if asks:
            out["best_ask"] = fnum(asks[0].get("px"))
        return out
    bb = fnum(bids[0].get("px"))
    ba = fnum(asks[0].get("px"))
    out["best_bid"] = bb
    out["best_ask"] = ba
    if bb is None or ba is None or (bb + ba) == 0:
        out["error"] = "bad top of book"
        return out
    mid = (bb + ba) / 2.0
    out["mid"] = mid
    out["spread_bps"] = (ba - bb) / mid * 10_000
    out["ok"] = True

    def reach(side: list) -> float | None:
        if not side:
            return None
        px = fnum(side[-1].get("px"))
        if px is None or mid == 0:
            return None
        return abs(px - mid) / mid * 10_000

    out["reach_bid_bps"] = reach(bids)
    out["reach_ask_bps"] = reach(asks)

    def within(side: list, bps: float) -> tuple[float, float]:
        sz_sum = 0.0
        ntl = 0.0
        for lv in side:
            px = fnum(lv.get("px"))
            sz = fnum(lv.get("sz"))
            if px is None or sz is None:
                continue
            if abs(px - mid) / mid * 10_000 <= bps:
                sz_sum += sz
                ntl += sz * px
        return sz_sum, ntl

    for bps, sk, nk in ((5, "bid_5", "ask_5"), (10, "bid_10", "ask_10"), (25, "bid_25", "ask_25")):
        bs, bn = within(bids, bps)
        asz, an = within(asks, bps)
        out[sk] = bs
        out[nk] = asz
        if bps == 10:
            out["bid_ntl_10"] = bn
            out["ask_ntl_10"] = an
    if out["n_bid"] >= 20 and out["reach_bid_bps"] is not None and out["reach_bid_bps"] < 25:
        out["bid_25_floor"] = True
    if out["n_ask"] >= 20 and out["reach_ask_bps"] is not None and out["reach_ask_bps"] < 25:
        out["ask_25_floor"] = True
    return out


def candle_15m(data: Any) -> dict[str, Any]:
    out = {
        "ok": False,
        "bar_open_utc": None,
        "in_progress": None,
        "chg15m": None,
        "vol_base": None,
        "vol_ntl": None,
        "n_trades": None,
        "o": None,
        "c": None,
        "error": None,
    }
    if not isinstance(data, list) or not data:
        out["error"] = "empty or unexpected candleSnapshot"
        return out
    bars = sorted(data, key=lambda b: b.get("t") or 0)
    bar = bars[-1]
    o = fnum(bar.get("o"))
    c = fnum(bar.get("c"))
    v = fnum(bar.get("v"))
    t = bar.get("t")
    T = bar.get("T")
    out["ok"] = True
    out["o"] = o
    out["c"] = c
    out["chg15m"] = chg(c, o)
    out["vol_base"] = v
    mid = c if c is not None else o
    out["vol_ntl"] = (v * mid) if (v is not None and mid is not None) else None
    out["n_trades"] = bar.get("n")
    if isinstance(t, (int, float)):
        out["bar_open_utc"] = iso(datetime.fromtimestamp(t / 1000, timezone.utc))
    now_ms = int(utcnow().timestamp() * 1000)
    if isinstance(T, (int, float)):
        out["in_progress"] = now_ms < int(T)
    else:
        out["in_progress"] = None
    return out


def pick_shortlist(
    rows: list[dict[str, Any]],
    prev_mids: dict[str, Any] | None,
    prev_age_s: float | None,
) -> list[dict[str, Any]]:
    by_venue: dict[str, list[dict[str, Any]]] = {"perp": [], "hip3": [], "spot": []}
    for r in rows:
        by_venue.setdefault(r["venue"], []).append(r)

    picked: dict[str, dict[str, Any]] = {}
    reasons: dict[str, list[str]] = {}

    def add(r: dict[str, Any], reason: str) -> None:
        c = r["coin"]
        if c not in picked:
            picked[c] = r
            reasons[c] = []
        reasons[c].append(reason)

    def top_vlm(items: list[dict[str, Any]], n: int, tag: str) -> None:
        ranked = sorted(items, key=lambda x: x.get("dayNtlVlm") or 0, reverse=True)
        for r in ranked[:n]:
            if (r.get("dayNtlVlm") or 0) > 0:
                add(r, f"top {tag} 24h volume")

    def top_chg(items: list[dict[str, Any]], n: int, tag: str) -> None:
        eligible = [
            x
            for x in items
            if (x.get("dayNtlVlm") or 0) >= MIN_MOVER_DAY_VLM and x.get("chg24h") is not None
        ]
        ranked = sorted(eligible, key=lambda x: abs(x["chg24h"]), reverse=True)
        for r in ranked[:n]:
            add(r, f"top {tag} |24h change|")

    top_vlm(by_venue.get("perp", []), OFFICIAL_TOP_VLM, "official perp")
    top_chg(by_venue.get("perp", []), OFFICIAL_TOP_CHG, "official perp")
    top_vlm(by_venue.get("hip3", []), HIP3_TOP_VLM, "HIP-3")
    top_chg(by_venue.get("hip3", []), HIP3_TOP_CHG, "HIP-3")
    top_vlm(by_venue.get("spot", []), SPOT_TOP_VLM, "spot")
    top_chg(by_venue.get("spot", []), SPOT_TOP_CHG, "spot")

    if prev_mids and prev_age_s is not None and prev_age_s <= PREV_CHANGE_MAX_AGE_S:
        movers: list[tuple[float, dict[str, Any]]] = []
        for r in rows:
            prev = prev_mids.get(r["coin"])
            if not isinstance(prev, dict):
                continue
            prev_px = fnum(prev.get("mid") if prev.get("mid") is not None else prev.get("mark"))
            px = r["mid"] if r["mid"] is not None else r["mark"]
            g = chg(px, prev_px)
            r["chg_vs_prev"] = g
            if g is None:
                continue
            if (r.get("dayNtlVlm") or 0) < MIN_MOVER_DAY_VLM:
                continue
            movers.append((abs(g), r))
        movers.sort(key=lambda x: x[0], reverse=True)
        for _, r in movers[:PREV_MOVE_TOP]:
            add(r, "top |change since prior scan|")

    if len(picked) > MAX_SHORTLIST:
        items = list(picked.values())
        protected = [r for r in items if any("prior scan" in x for x in reasons[r["coin"]])]
        rest = [r for r in items if r not in protected]
        rest.sort(key=lambda x: x.get("dayNtlVlm") or 0, reverse=True)
        keep = (protected + rest)[:MAX_SHORTLIST]
        picked = {r["coin"]: r for r in keep}
        reasons = {c: reasons[c] for c in picked}

    out = []
    for r in picked.values():
        r = dict(r)
        r["shortlist_reasons"] = reasons[r["coin"]]
        out.append(r)
    out.sort(key=lambda x: x.get("dayNtlVlm") or 0, reverse=True)
    return out


def flag_book_and_ctx(row: dict[str, Any], book: dict[str, Any] | None, now_ms: int) -> list[str]:
    flags: list[str] = []
    if row.get("mid") is None and row.get("mark") is None:
        flags.append("failed/unavailable mid and mark")
    div = row.get("divBps")
    if div is not None and abs(div) >= 50:
        flags.append(f"mark/oracle divergence {fmt_bps(div)}")
    if book is None:
        flags.append("l2Book unavailable")
        return flags
    if not book.get("ok"):
        flags.append("l2Book failed or unreadable")
        return flags
    t = book.get("time_ms")
    if t is None:
        flags.append("l2Book time unavailable")
    elif now_ms - int(t) > STALE_BOOK_MS:
        age_s = (now_ms - int(t)) / 1000
        flags.append(f"stale l2Book ({age_s:.0f}s old)")
    if book.get("error") == "empty side" or book.get("n_bid", 0) == 0 or book.get("n_ask", 0) == 0:
        flags.append("thin/empty book side")
    sp = book.get("spread_bps")
    if sp is not None and sp >= 20:
        flags.append(f"wide spread {fmt_bps(sp)}")
    bid_n = book.get("bid_ntl_10") or 0
    ask_n = book.get("ask_ntl_10") or 0
    if book.get("ok") and sp is not None and (bid_n + ask_n) < 5_000 and book.get("error") != "empty side":
        flags.append(f"thin depth within 10 bps (bid {fmt_usd(bid_n)} / ask {fmt_usd(ask_n)})")
    book_mid = book.get("mid") if book.get("ok") else None
    ctx_mid = row.get("mid") if row.get("mid") is not None else row.get("mark")
    if book_mid is not None and ctx_mid is not None and ctx_mid != 0:
        rel = book_mid / ctx_mid - 1.0
        if abs(rel) >= 0.2:
            flags.append(
                f"l2Book mid {fmt_px(book_mid)} inconsistent with ctx mid {fmt_px(ctx_mid)} "
                f"(rel {fmt_pct(rel)}); book depth not comparable to ctx price"
            )
    return flags


def depth_txt(book: dict[str, Any] | None) -> str:
    if not book or not book.get("ok"):
        err = (book or {}).get("error") or "unavailable"
        return f"unavailable ({err})"

    def band(side: str, bps: int) -> str:
        sz_key = f"{side}_25" if bps == 25 else f"{side}_{bps}"
        sz = book.get(sz_key)
        floor = book.get(f"{side}_25_floor") if bps == 25 else False
        prefix = ">=" if floor else ""
        if bps == 10:
            ntl = book.get(f"{side}_ntl_10")
            return prefix + fmt_usd(ntl)
        if isinstance(sz, (int, float)):
            return prefix + f"{sz:.4g} coin"
        return "unavailable"

    reach_b = fmt_bps(book.get("reach_bid_bps"))
    reach_a = fmt_bps(book.get("reach_ask_bps"))
    return (
        f"spread {fmt_bps(book.get('spread_bps'))}; "
        f"levels bid/ask {book.get('n_bid')}/{book.get('n_ask')} "
        f"(default 20-level page, reach {reach_b}/{reach_a}); "
        f"10 bps notional bid/ask {band('bid', 10)}/{band('ask', 10)}; "
        f"25 bps size bid/ask {band('bid', 25)}/{band('ask', 25)}"
    )


def read_prev_state(path: str | None) -> dict[str, Any]:
    if not path:
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def main() -> int:
    state_in = read_prev_state(sys.argv[1] if len(sys.argv) > 1 else None)
    out_json = sys.argv[2] if len(sys.argv) > 2 else "/tmp/hl-15m-scan-out.json"
    out_md = sys.argv[3] if len(sys.argv) > 3 else ""

    os.makedirs(SCANS_DIR, exist_ok=True)
    t_open = utcnow()
    scan_id = "SCAN-" + iso_compact(t_open)
    md_path = out_md or os.path.join(SCANS_DIR, f"{scan_id}.md")

    rules_read_ok = True
    try:
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            rules_text = f.read()
    except Exception as e:
        rules_read_ok = False
        rules_text = f"unavailable: {e}"
    if rules_read_ok:
        rules = parse_rules_status(rules_text)
    else:
        rules = {
            "frozen": False,
            "draft": True,
            "status_line": "unavailable (RULES.md could not be read)",
            "path": RULES_PATH,
        }

    hl = HlInfo()
    rows: list[dict[str, Any]] = []

    rec_perp = hl.post({"type": "metaAndAssetCtxs"}, "metaAndAssetCtxs")
    rec_spot = hl.post({"type": "spotMetaAndAssetCtxs"}, "spotMetaAndAssetCtxs")
    rec_dexs = hl.post({"type": "perpDexs"}, "perpDexs")

    ingest_perp_meta(rec_perp, None, rows)
    ingest_spot_meta(rec_spot, rows)

    dex_names: list[str] = []
    dex_recs: dict[str, dict[str, Any]] = {}
    if rec_dexs["ok"] and isinstance(rec_dexs["data"], list):
        for item in rec_dexs["data"]:
            if item is None:
                continue
            name = None
            if isinstance(item, str):
                name = item
            elif isinstance(item, dict):
                name = item.get("name")
            elif isinstance(item, list) and item:
                name = item[0] if isinstance(item[0], str) else (
                    item[0].get("name") if isinstance(item[0], dict) else None
                )
            if name:
                dex_names.append(name)
    else:
        dex_names = ["xyz", "flx", "vntl", "hyna", "km", "abcd", "cash", "para", "mkts", "io"]
        hl.failures.append({
            "label": "perpDexs",
            "error": rec_dexs.get("error") or "perpDexs unavailable; used limits-file fallback list",
            "utc": iso(rec_dexs["utc"]),
        })

    def fetch_dex(d: str) -> tuple[str, dict[str, Any]]:
        return d, hl.post({"type": "metaAndAssetCtxs", "dex": d}, f"metaAndAssetCtxs dex={d}")

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(fetch_dex, d) for d in dex_names]
        for fut in as_completed(futs):
            d, rec = fut.result()
            dex_recs[d] = rec
            ingest_perp_meta(rec, d, rows)

    n_perp = sum(1 for r in rows if r["venue"] == "perp")
    n_hip3 = sum(1 for r in rows if r["venue"] == "hip3")
    n_spot = sum(1 for r in rows if r["venue"] == "spot")

    prev_mids = state_in.get("mids") if isinstance(state_in.get("mids"), dict) else {}
    prev_utc = state_in.get("lastScanUtc")
    prev_age_s: float | None = None
    if prev_utc:
        try:
            prev_dt = datetime.strptime(
                str(prev_utc).replace(" UTC", ""), "%Y-%m-%d %H:%M:%S"
            ).replace(tzinfo=timezone.utc)
            prev_age_s = (t_open - prev_dt).total_seconds()
        except Exception:
            prev_age_s = None

    shortlist = pick_shortlist(rows, prev_mids, prev_age_s)

    now_ms = int(utcnow().timestamp() * 1000)
    candle_start = now_ms - 4 * 15 * 60 * 1000

    def fetch_book(coin: str) -> dict[str, Any]:
        return hl.post({"type": "l2Book", "coin": coin}, f"l2Book {coin}")

    def fetch_candle(coin: str) -> dict[str, Any]:
        return hl.post(
            {
                "type": "candleSnapshot",
                "req": {
                    "coin": coin,
                    "interval": "15m",
                    "startTime": candle_start,
                    "endTime": now_ms,
                },
            },
            f"candleSnapshot 15m {coin}",
        )

    books: dict[str, dict[str, Any]] = {}
    candles: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        fb = {ex.submit(fetch_book, r["coin"]): ("book", r["coin"]) for r in shortlist}
        fc = {ex.submit(fetch_candle, r["coin"]): ("candle", r["coin"]) for r in shortlist}
        allf = {**fb, **fc}
        for fut in as_completed(allf):
            kind, coin = allf[fut]
            rec = fut.result()
            if kind == "book":
                books[coin] = rec
            else:
                candles[coin] = rec

    for r in shortlist:
        br = books.get(r["coin"])
        if br and br["ok"]:
            r["book"] = book_metrics(br["data"])
            r["book_src_utc"] = iso(br["utc"])
            r["book_ms"] = br["ms"]
        else:
            r["book"] = None
            r["book_src_utc"] = iso(br["utc"]) if br else None
            r["book_ms"] = br["ms"] if br else None
            r["book_error"] = (br or {}).get("error") or "unavailable"
        cr = candles.get(r["coin"])
        if cr and cr["ok"]:
            r["candle"] = candle_15m(cr["data"])
            r["candle_src_utc"] = iso(cr["utc"])
        else:
            r["candle"] = {
                "ok": False,
                "error": (cr or {}).get("error") or "unavailable",
                "chg15m": None,
                "vol_ntl": None,
            }
            r["candle_src_utc"] = iso(cr["utc"]) if cr else None
        r["flags"] = flag_book_and_ctx(r, r.get("book"), int(utcnow().timestamp() * 1000))
        if r["candle"] and not r["candle"].get("ok"):
            r["flags"].append("15m candle unavailable")

    rec_abs = hl.post({"type": "userAbstraction", "user": ACCOUNT}, "userAbstraction")
    rec_ch = hl.post({"type": "clearinghouseState", "user": ACCOUNT}, "clearinghouseState")
    rec_oo = hl.post({"type": "frontendOpenOrders", "user": ACCOUNT}, "frontendOpenOrders")
    rec_sp = hl.post({"type": "spotClearinghouseState", "user": ACCOUNT}, "spotClearinghouseState")

    account: dict[str, Any] = {
        "ok": rec_ch["ok"],
        "abstraction_ok": rec_abs["ok"],
        "abstraction": None,
        "accountValue": None,
        "totalNtlPos": None,
        "totalMarginUsed": None,
        "withdrawable": None,
        "crossMaintenanceMarginUsed": None,
        "margin_ratio": None,
        "positions": [],
        "n_positions": 0,
        "unprotected": [],
        "orders_ok": rec_oo["ok"],
        "n_orders": None,
        "spot_ok": rec_sp["ok"],
        "spot_usdc": None,
        "spot_balances": [],
        "src_utc": iso(rec_ch["utc"]),
        "errors": [],
    }
    if rec_abs["ok"]:
        account["abstraction"] = rec_abs["data"]
    else:
        account["errors"].append(f"userAbstraction unavailable: {rec_abs.get('error')}")
    if rec_ch["ok"] and isinstance(rec_ch["data"], dict):
        d = rec_ch["data"]
        ms = d.get("marginSummary") or {}
        cms = d.get("crossMarginSummary") or {}
        account["accountValue"] = fnum(ms.get("accountValue"))
        account["totalNtlPos"] = fnum(ms.get("totalNtlPos"))
        account["totalMarginUsed"] = fnum(ms.get("totalMarginUsed"))
        account["withdrawable"] = fnum(d.get("withdrawable"))
        account["crossMaintenanceMarginUsed"] = fnum(d.get("crossMaintenanceMarginUsed"))
        eq = fnum(cms.get("accountValue")) if cms.get("accountValue") is not None else account["accountValue"]
        cmm = account["crossMaintenanceMarginUsed"]
        if eq and eq > 0 and cmm is not None:
            account["margin_ratio"] = cmm / eq
        pos = []
        for ap in d.get("assetPositions") or []:
            p = (ap or {}).get("position") or {}
            szi = fnum(p.get("szi"))
            if not szi:
                continue
            pos.append(
                {
                    "coin": p.get("coin"),
                    "szi": szi,
                    "entryPx": fnum(p.get("entryPx")),
                    "positionValue": fnum(p.get("positionValue")),
                    "unrealizedPnl": fnum(p.get("unrealizedPnl")),
                    "liquidationPx": fnum(p.get("liquidationPx")),
                    "marginUsed": fnum(p.get("marginUsed")),
                    "leverage": p.get("leverage"),
                }
            )
        account["positions"] = pos
        account["n_positions"] = len(pos)
    else:
        account["errors"].append(f"clearinghouseState unavailable: {rec_ch.get('error')}")

    orders = rec_oo["data"] if rec_oo["ok"] else None
    if rec_oo["ok"] and isinstance(orders, list):
        account["n_orders"] = len(orders)
        by_coin: dict[str, list[dict[str, Any]]] = {}
        for o in orders:
            by_coin.setdefault(o.get("coin"), []).append(o)
        for p in account["positions"]:
            coin = p.get("coin")
            szi = p.get("szi") or 0
            protective = False
            for o in by_coin.get(coin, []):
                typ = str(o.get("orderType") or "").lower()
                is_trig = bool(o.get("isTrigger")) or typ in (
                    "stop", "stop limit", "take profit", "take profit market", "stop market",
                )
                red = bool(o.get("reduceOnly") or o.get("isPositionTpsl"))
                side = o.get("side")
                side_ok = (szi > 0 and side == "A") or (szi < 0 and side == "B")
                if is_trig and red and side_ok:
                    protective = True
                    break
            if not protective:
                account["unprotected"].append(coin)
    else:
        account["errors"].append(f"frontendOpenOrders unavailable: {rec_oo.get('error')}")
        if account["positions"]:
            account["unprotected"] = []
            account["protection_unavailable"] = True

    if rec_sp["ok"] and isinstance(rec_sp["data"], dict):
        bals = rec_sp["data"].get("balances") or []
        slim = []
        for b in bals:
            total = fnum(b.get("total"))
            if total and total != 0:
                slim.append({"coin": b.get("coin"), "total": total, "hold": fnum(b.get("hold"))})
            if b.get("coin") == "USDC":
                account["spot_usdc"] = total
        account["spot_balances"] = slim
    else:
        account["errors"].append(f"spotClearinghouseState unavailable: {rec_sp.get('error')}")

    abs_val = account.get("abstraction")
    abs_mode = None
    if isinstance(abs_val, str):
        abs_mode = abs_val
    elif isinstance(abs_val, dict):
        abs_mode = abs_val.get("mode") or abs_val.get("abstraction") or json.dumps(abs_val)
    account["abstraction_mode"] = abs_mode

    comparison_lines = []
    prev_id = state_in.get("lastScanId")
    prev_flags = {
        f.get("coin"): f.get("flags")
        for f in (state_in.get("shortlistFlags") or [])
        if isinstance(f, dict)
    }
    if not prev_id:
        comparison_lines.append("No previous scan on file (first run). 15-minute change vs prior scan: unavailable.")
    else:
        comparison_lines.append(
            f"Previous scan {prev_id} at {prev_utc or 'unknown time'}"
            + (f" ({prev_age_s / 60:.1f} min earlier)." if prev_age_s is not None else ".")
        )
        if prev_age_s is not None and prev_age_s > PREV_CHANGE_MAX_AGE_S:
            comparison_lines.append(
                f"Gap since previous scan is {prev_age_s / 60:.1f} min (> 45 min); "
                "change vs prior mid is not labelled as a 15-minute move."
            )

    alerts: list[dict[str, Any]] = []
    if not rec_perp["ok"]:
        alerts.append({
            "kind": "failed_read",
            "title": "metaAndAssetCtxs failed",
            "detail": rec_perp.get("error") or "failed",
            "utc": iso(rec_perp["utc"]),
        })
    if not rec_spot["ok"]:
        alerts.append({
            "kind": "failed_read",
            "title": "spotMetaAndAssetCtxs failed",
            "detail": rec_spot.get("error") or "failed",
            "utc": iso(rec_spot["utc"]),
        })
    if not rec_dexs["ok"]:
        alerts.append({
            "kind": "failed_read",
            "title": "perpDexs failed",
            "detail": rec_dexs.get("error") or "failed",
            "utc": iso(rec_dexs["utc"]),
        })
    for d, rec in dex_recs.items():
        if not rec["ok"]:
            alerts.append({
                "kind": "failed_read",
                "title": f"metaAndAssetCtxs dex={d} failed",
                "detail": rec.get("error") or "failed",
                "utc": iso(rec["utc"]),
            })

    if not account["ok"]:
        alerts.append({
            "kind": "failed_read",
            "title": "clearinghouseState failed",
            "detail": rec_ch.get("error") or "failed",
            "utc": iso(rec_ch["utc"]),
        })
    if account.get("protection_unavailable") and account["n_positions"] > 0:
        alerts.append({
            "kind": "failed_read",
            "title": "open-order/protection read failed while positions are open",
            "detail": rec_oo.get("error") or "frontendOpenOrders unavailable",
            "utc": iso(rec_oo["utc"]),
        })
    if account["unprotected"]:
        alerts.append({
            "kind": "risk_flag",
            "title": "unprotected position",
            "detail": "Open position(s) with no reduce-only trigger stop found: "
            + ", ".join(str(c) for c in account["unprotected"]),
            "utc": account["src_utc"],
        })
    if account["n_positions"] >= 5:
        alerts.append({
            "kind": "risk_flag",
            "title": "position count at max positions limit (5)",
            "detail": f"{account['n_positions']} open positions (limits v2 max positions: 5)",
            "utc": account["src_utc"],
        })
    elif account["n_positions"] == 4:
        alerts.append({
            "kind": "risk_flag",
            "title": "position count near max positions limit",
            "detail": f"{account['n_positions']} of 5 max positions (limits v2)",
            "utc": account["src_utc"],
        })
    mr = account.get("margin_ratio")
    if mr is not None and mr >= 0.5:
        alerts.append({
            "kind": "risk_flag",
            "title": "margin ratio elevated",
            "detail": f"cross maintenance / equity = {mr:.1%}",
            "utc": account["src_utc"],
        })

    for r in shortlist:
        flags = r.get("flags") or []
        if not flags:
            continue
        severe_fail = any(
            ("stale" in f)
            or ("failed" in f)
            or ("unavailable mid" in f)
            or ("l2Book failed" in f)
            or ("l2Book unavailable" in f)
            for f in flags
        )
        official_liquid = r["venue"] == "perp" and (r.get("dayNtlVlm") or 0) >= 10_000_000
        severe_liq = official_liquid and any(
            ("thin" in f) or ("empty" in f) or ("wide spread" in f) or ("divergence" in f)
            for f in flags
        )
        if severe_fail:
            alerts.append({
                "kind": "failed_read",
                "title": f"{r['coin']} data flag",
                "detail": "; ".join(flags),
                "utc": r.get("book_src_utc") or r.get("src_utc"),
            })
        elif severe_liq:
            alerts.append({
                "kind": "suspicious",
                "title": f"{r['coin']} liquidity/pricing flag",
                "detail": "; ".join(flags),
                "utc": r.get("book_src_utc") or r.get("src_utc"),
            })
        else:
            prev_f = set(prev_flags.get(r["coin"]) or [])
            new_flags = [f for f in flags if f not in prev_f]
            if new_flags and official_liquid:
                alerts.append({
                    "kind": "suspicious",
                    "title": f"{r['coin']} new flag vs prior scan",
                    "detail": "; ".join(new_flags),
                    "utc": r.get("book_src_utc") or r.get("src_utc"),
                })

    if rules["frozen"]:
        alerts.append({
            "kind": "note",
            "title": "RULES.md is frozen; entry matching is still not auto-proposed by this script",
            "detail": "Frozen file present, but confirmed-move matching is not implemented as numeric rules in this scanner. Review the evidence file; do not treat silence as a match.",
            "utc": iso(t_open),
        })

    seen = set()
    uniq = []
    for a_item in alerts:
        k = (a_item["kind"], a_item["title"], a_item["detail"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(a_item)
    alerts = uniq

    flagged_names = [r["coin"] for r in shortlist if r.get("flags")]
    outcome = "quiet"
    if alerts or flagged_names:
        outcome = "observations flagged"
    if any(a_item["kind"] in ("failed_read", "risk_flag") for a_item in alerts):
        outcome = "attention required"
    if not rec_perp["ok"] and n_perp == 0:
        outcome = "attention required"

    def venue_label(v: str) -> str:
        return {"perp": "official perp", "hip3": "HIP-3 perp", "spot": "spot"}.get(v, v)

    lines: list[str] = []
    add = lines.append
    add(f"# {scan_id}")
    add("")
    add(f"- cycle_id: {scan_id} (scan id, not a trade ticket)")
    add(f"- written: {iso(utcnow())}")
    add(f"- cycle open: {iso(t_open)}")
    add(f"- network: {NETWORK} ({BASE})")
    add("- mode: read-only POST /info only; no /exchange calls; no keys")
    add("- risk limits: /workspace/trading-desk/risk-limits.md v2")
    add(f"- rules: {RULES_PATH} -- {'frozen' if rules['frozen'] else 'draft, not frozen'}")
    add(f"- rules status line: {rules['status_line']}")
    add(f"- playbook: {PLAYBOOK_PATH}")
    add(f"- account: {ACCOUNT} (main account, not an API wallet)")
    add(f"- outcome: {outcome}")
    add("- holders / top-10 concentration / new buyers: unavailable (not native Hyperliquid fields; not invented)")
    add("")
    add("## Universe screen")
    add("")
    add(
        f"- official perps: source metaAndAssetCtxs, {NETWORK}, {iso(rec_perp['utc'])}, "
        f"{'ok' if rec_perp['ok'] else 'FAILED: ' + str(rec_perp.get('error'))}, {rec_perp['ms']} ms, {n_perp} listed (delisted excluded)"
    )
    add(
        f"- spot: source spotMetaAndAssetCtxs, {NETWORK}, {iso(rec_spot['utc'])}, "
        f"{'ok' if rec_spot['ok'] else 'FAILED: ' + str(rec_spot.get('error'))}, {rec_spot['ms']} ms, {n_spot} listed"
    )
    add(
        f"- HIP-3 dex list: source perpDexs, {NETWORK}, {iso(rec_dexs['utc'])}, "
        f"{'ok' if rec_dexs['ok'] else 'FAILED: ' + str(rec_dexs.get('error'))}, {rec_dexs['ms']} ms, "
        f"{len(dex_names)} dexes: {', '.join(dex_names) if dex_names else 'none'}"
    )
    for d in dex_names:
        rec = dex_recs.get(d)
        n = sum(1 for r in rows if r["dex"] == d)
        if rec:
            add(
                f"  - dex {d}: source metaAndAssetCtxs dex={d}, {iso(rec['utc'])}, "
                f"{'ok' if rec['ok'] else 'FAILED: ' + str(rec.get('error'))}, {rec['ms']} ms, {n} listed"
            )
    add(f"- universe total used for screen: {len(rows)} (official {n_perp}, HIP-3 {n_hip3}, spot {n_spot})")
    add(
        "- shortlist method (heuristic, not a frozen rule): strongest 24h notional volume and "
        f"|24h change| among names with dayNtlVlm >= {fmt_usd(MIN_MOVER_DAY_VLM)}, plus largest mid change vs the prior scan when that scan is <= 45 minutes old. "
        "Do not deep-read every mid. Numeric thin/wide/divergence lines in the shortlist are evidence-file observations, not frozen kill thresholds."
    )
    add("")

    def top_table(items: list[dict[str, Any]], n: int) -> None:
        ranked = sorted(items, key=lambda x: x.get("dayNtlVlm") or 0, reverse=True)[:n]
        add("| coin | venue | mid | 24h change | 24h volume | OI notional | funding | mark/oracle |")
        add("|---|---|---:|---:|---:|---:|---:|---:|")
        for r in ranked:
            oi_s = fmt_usd(r.get("oiNotional")) if r["venue"] != "spot" else "n/a (spot)"
            fund_s = fmt_funding_hourly(r.get("funding")) if r["venue"] != "spot" else "n/a (spot)"
            div_s = fmt_bps(r.get("divBps")) if r["venue"] != "spot" else "n/a (spot)"
            add(
                f"| {r['coin']} | {venue_label(r['venue'])} | {fmt_px(r['mid'])} | {fmt_pct(r.get('chg24h'))} | "
                f"{fmt_usd(r.get('dayNtlVlm'))} | {oi_s} | {fund_s} | {div_s} |"
            )

    add("### Highest 24h notional volume (top 8 official, top 5 HIP-3, top 5 spot)")
    add("")
    add("Official perps:")
    add("")
    top_table([r for r in rows if r["venue"] == "perp"], 8)
    add("")
    add("HIP-3:")
    add("")
    hip = [r for r in rows if r["venue"] == "hip3"]
    if hip:
        top_table(hip, 5)
    else:
        add("unavailable or empty.")
    add("")
    add("Spot:")
    add("")
    sp_rows = [r for r in rows if r["venue"] == "spot"]
    if sp_rows:
        top_table(sp_rows, 5)
    else:
        add("unavailable or empty.")
    add("")

    add("## Shortlist (deep read)")
    add("")
    if not shortlist:
        add("No names shortlisted (universe empty or all volumes unavailable).")
    for r in shortlist:
        title = r.get("display") or r["coin"]
        add(f"### {title}")
        add("")
        if r.get("display") and r.get("display") != r["coin"]:
            add(f"- api coin: {r['coin']}")
        add(f"- venue: {venue_label(r['venue'])} (dex {r['dex']})")
        add(f"- shortlist reasons: {', '.join(r.get('shortlist_reasons') or [])}")
        add(f"- mid {fmt_px(r.get('mid'))}, mark {fmt_px(r.get('mark'))}, oracle {fmt_px(r.get('oracle'))}")
        add(f"- 24h change (mark or mid vs prevDayPx): {fmt_pct(r.get('chg24h'))}")
        add(f"- 24h notional volume (dayNtlVlm): {fmt_usd(r.get('dayNtlVlm'))}")
        if r["venue"] == "spot":
            add("- open interest: n/a (spot)")
            add("- funding: n/a (spot)")
            add("- mark/oracle divergence: n/a (spot; no oracle in this read)")
        else:
            oi_coin = r.get("openInterest")
            if oi_coin is not None:
                add(
                    f"- open interest: {oi_coin:.4g} coin / {fmt_usd(r.get('oiNotional'))} notional "
                    f"(OI notional = openInterest x markPx)"
                )
            else:
                add("- open interest: unavailable")
            add(f"- funding (hourly decimal from metaAndAssetCtxs): {fmt_funding_hourly(r.get('funding'))}")
            add(f"- mark/oracle divergence: {fmt_bps(r.get('divBps'))}  [(mark/oracle - 1) x 10000]")
        add(f"- context source: {r.get('source')}, {NETWORK}, {r.get('src_utc')} ({r.get('src_ms')} ms)")
        candle = r.get("candle") or {}
        if candle.get("ok"):
            prog = "in-progress 15m bar" if candle.get("in_progress") else "latest 15m bar"
            add(
                f"- 15m candle ({prog}, interval 15m, open {candle.get('bar_open_utc')}): "
                f"o {fmt_px(candle.get('o'))} -> c {fmt_px(candle.get('c'))}, "
                f"change {fmt_pct(candle.get('chg15m'))}, "
                f"approx notional volume {fmt_usd(candle.get('vol_ntl'))} (base v x last px; derived), "
                f"trades {candle.get('n_trades')}; source candleSnapshot, {NETWORK}, {r.get('candle_src_utc')}"
            )
        else:
            add(
                f"- 15m candle: unavailable ({candle.get('error')}); source candleSnapshot, "
                f"{NETWORK}, {r.get('candle_src_utc')}"
            )
        if r.get("chg_vs_prev") is not None and prev_age_s is not None and prev_age_s <= PREV_CHANGE_MAX_AGE_S:
            add(f"- change vs prior scan mid ({prev_id}, {prev_age_s / 60:.1f} min earlier): {fmt_pct(r.get('chg_vs_prev'))}")
        elif prev_id:
            add("- change vs prior scan mid: unavailable or not labelled as 15m (see comparison)")
        else:
            add("- change vs prior scan mid: unavailable (no previous scan)")
        add(f"- liquidity (l2Book, {NETWORK}, {r.get('book_src_utc')}, default page): {depth_txt(r.get('book'))}")
        add("- holders: unavailable")
        add("- top-10 holder concentration: unavailable")
        add("- new buyers: unavailable")
        flags = r.get("flags") or []
        if flags:
            add(f"- flags: {'; '.join(flags)}")
        else:
            add("- flags: none on this read")
        add("")

    add("## Comparison with previous scan")
    add("")
    for ln in comparison_lines:
        add(f"- {ln}")
    if prev_id and shortlist:
        prev_sl = state_in.get("shortlist") or []
        now_sl = [r["coin"] for r in shortlist]
        entered = [c for c in now_sl if c not in prev_sl]
        left = [c for c in prev_sl if c not in now_sl]
        if entered:
            add(f"- newly shortlisted: {', '.join(entered)}")
        if left:
            add(f"- left shortlist: {', '.join(left)}")
        if not entered and not left and prev_sl:
            add("- shortlist membership unchanged.")
    add("")

    add("## Account (light read)")
    add("")
    add(f"- address: {ACCOUNT}")
    add(
        f"- userAbstraction: {abs_mode if abs_mode is not None else 'unavailable'}; source userAbstraction, "
        f"{NETWORK}, {iso(rec_abs['utc'])}, {'ok' if rec_abs['ok'] else 'FAILED: ' + str(rec_abs.get('error'))}"
    )
    mode_s = str(abs_mode).lower() if abs_mode is not None else ""
    if abs_mode and mode_s not in ("default", "disabled"):
        add(
            f"- note: abstraction mode {abs_mode} may share collateral; "
            "perp accountValue alone may be incomplete. Capacity not assumed."
        )
    add(
        f"- clearinghouseState: {NETWORK}, {iso(rec_ch['utc'])}, "
        f"{'ok' if rec_ch['ok'] else 'FAILED: ' + str(rec_ch.get('error'))}, {rec_ch['ms']} ms"
    )
    add(f"- accountValue: {fmt_usd(account.get('accountValue'))}")
    add(f"- totalNtlPos: {fmt_usd(account.get('totalNtlPos'))}")
    add(f"- totalMarginUsed: {fmt_usd(account.get('totalMarginUsed'))}")
    add(f"- withdrawable: {fmt_usd(account.get('withdrawable'))}")
    if account.get("margin_ratio") is not None:
        add(f"- margin ratio (crossMaintenanceMarginUsed / cross or total equity): {fmt_pct(account.get('margin_ratio'), 2)}")
    else:
        add("- margin ratio (crossMaintenanceMarginUsed / cross or total equity): unavailable or n/a")
    add(f"- open perp positions: {account['n_positions']}")
    if account["positions"]:
        for p in account["positions"]:
            lev = p.get("leverage")
            lev_s = json.dumps(lev) if lev is not None else "unavailable"
            add(
                f"  - {p.get('coin')}: szi {p.get('szi')}, entry {fmt_px(p.get('entryPx'))}, "
                f"value {fmt_usd(p.get('positionValue'))}, uPnL {fmt_usd(p.get('unrealizedPnl'))}, "
                f"liqPx {fmt_px(p.get('liquidationPx'))}, leverage {lev_s}"
            )
    add(
        f"- frontendOpenOrders: {NETWORK}, {iso(rec_oo['utc'])}, "
        f"{'ok' if rec_oo['ok'] else 'FAILED: ' + str(rec_oo.get('error'))}, "
        f"{account['n_orders'] if account['n_orders'] is not None else 'unavailable'} open orders"
    )
    if account.get("protection_unavailable"):
        add("- protection check: unavailable (order read failed)")
    elif account["n_positions"] == 0:
        add("- protection check: no open perp positions")
    elif account["unprotected"]:
        add(f"- protection check: UNPROTECTED: {', '.join(str(c) for c in account['unprotected'])}")
    else:
        add("- protection check: each open position has a reduce-only trigger on the protective side")
    add(
        f"- spotClearinghouseState: {NETWORK}, {iso(rec_sp['utc'])}, "
        f"{'ok' if rec_sp['ok'] else 'FAILED: ' + str(rec_sp.get('error'))}; "
        f"USDC {fmt_usd(account.get('spot_usdc'))}"
    )
    if account.get("spot_balances"):
        extra = ", ".join(
            f"{b['coin']} {b['total']}" for b in account["spot_balances"] if b.get("coin") != "USDC"
        )
        if extra:
            add(f"- other non-zero spot balances: {extra}")
    if account["n_positions"] == 0:
        add(
            "- written limits: no open risk; daily-loss and open-risk utilisation not near (no perp positions). "
            "Start-of-day equity for the -10% daily loss stop was not separately snapshotted in this scan."
        )
    add("")
    if account["errors"]:
        add("Account read issues:")
        for e in account["errors"]:
            add(f"- {e}")
        add("")

    add("## Flags and unavailable reads")
    add("")
    if hl.failures:
        add("Failed or degraded /info reads:")
        for f in hl.failures:
            add(f"- {f['label']}: {f['error']} ({f['utc']})")
    else:
        add("- no failed /info calls")
    if flagged_names:
        add("- shortlist flags:")
        for r in shortlist:
            if r.get("flags"):
                add(f"  - {r['coin']}: {'; '.join(r['flags'])}")
    else:
        add("- no shortlist flags")
    add(
        "- killed names: none formally killed; RULES.md is draft and numeric kill thresholds are not frozen. "
        "Flagged names are observations only and do not proceed as tickets."
    )
    add("")

    add("## Cycle close")
    add("")
    add(f"- Desk Lead close: {outcome}.")
    if not rules["frozen"]:
        add("- Strategist: RULES.md still draft, not frozen. Observations only; no entry ticket; no proposal.")
    add("- Execution Trader: idle. This routine does not send.")
    add("- Trade Reviewer: not invoked (no send, close, or incident).")
    add(f"- evidence file: {md_path}")
    add("- next: none")
    add("")

    md = "\n".join(lines) + "\n"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    mids_out = {}
    for r in rows:
        px = r.get("mid") if r.get("mid") is not None else r.get("mark")
        mids_out[r["coin"]] = px

    next_state = {
        "lastScanId": scan_id,
        "lastScanPath": md_path,
        "lastScanUtc": iso(t_open),
        "closedUtc": iso(utcnow()),
        "outcome": outcome,
        "rulesStatus": "frozen" if rules["frozen"] else "draft",
        "shortlist": [r["coin"] for r in shortlist],
        "shortlistFlags": [{"coin": r["coin"], "flags": r.get("flags") or []} for r in shortlist],
        "mids": mids_out,
        "account": {
            "accountValue": account.get("accountValue"),
            "nPositions": account["n_positions"],
            "unprotected": account["unprotected"],
        },
        "universeCounts": {"perp": n_perp, "hip3": n_hip3, "spot": n_spot, "dexes": len(dex_names)},
    }

    result = {
        "scanId": scan_id,
        "path": md_path,
        "outcome": outcome,
        "writtenUtc": iso(utcnow()),
        "openUtc": iso(t_open),
        "rulesFrozen": rules["frozen"],
        "alerts": alerts,
        "needsAttention": bool(alerts),
        "shortlist": [
            {
                "coin": r["coin"],
                "display": r.get("display") or r["coin"],
                "venue": r["venue"],
                "mid": r.get("mid"),
                "chg24h": r.get("chg24h"),
                "chg15m": (r.get("candle") or {}).get("chg15m"),
                "dayNtlVlm": r.get("dayNtlVlm"),
                "flags": r.get("flags") or [],
                "reasons": r.get("shortlist_reasons") or [],
            }
            for r in shortlist
        ],
        "account": {
            "accountValue": account.get("accountValue"),
            "nPositions": account["n_positions"],
            "unprotected": account["unprotected"],
            "spotUsdc": account.get("spot_usdc"),
            "abstraction": abs_mode,
            "errors": account["errors"],
        },
        "universeCounts": next_state["universeCounts"],
        "failures": hl.failures,
        "nextState": next_state,
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)

    print(json.dumps({
        "scanId": scan_id,
        "path": md_path,
        "outcome": outcome,
        "needsAttention": bool(alerts),
        "alertCount": len(alerts),
        "outJson": out_json,
    }, ensure_ascii=False))
    return 0 if rec_perp["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
