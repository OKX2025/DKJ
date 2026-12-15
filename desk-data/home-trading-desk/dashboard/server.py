#!/usr/bin/env python3
"""本地交易台看板：实盘行情 / 研究模式（未开闸）。

只读公共行情与公开钱包余额。不签名、不发送链上交易、不读写私钥。
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

DESK_DIR = Path(os.environ.get("TRADING_DESK_DIR", "/home/box/trading-desk")).resolve()
DASH_DIR = Path(__file__).resolve().parent
STATIC_DIR = DASH_DIR / "static"
WHEEL_LOG = DESK_DIR / "wheel.log"
STATE_PATH = DESK_DIR / "dashboard-state.json"
OPERATOR_TOML = DESK_DIR / "operator.toml"

WALLET_FALLBACK = "AWMiMB9SfSouBX9UAHeFwXjS6vtfWDaPHY18CVH2UL8b"
USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SOL_RPCS = [
    "https://api.mainnet-beta.solana.com",
]
GECKO = "https://api.geckoterminal.com/api/v2"
DEX = "https://api.dexscreener.com"
USER_AGENT = "trading-desk-dashboard/0.1 (+local research; read-only)"

SHANGHAI = timezone(timedelta(hours=8))

SEATS = [
    {"id": "scout", "name": "侦察"},
    {"id": "signal", "name": "信号"},
    {"id": "risk", "name": "风控"},
    {"id": "whale", "name": "主力"},
    {"id": "rug", "name": "跑路监控"},
    {"id": "shill", "name": "舆情"},
    {"id": "sniper", "name": "狙击"},
    {"id": "chief", "name": "首席"},
    {"id": "exit", "name": "离场"},
    {"id": "journal", "name": "台账"},
]

POLL_NEW_SEC = 45
POLL_WALLET_SEC = 60
POLL_FOCUS_SEC = 20
MAX_TRACKED = 40
HTTP_TIMEOUT = 18


def now_shanghai() -> datetime:
    return datetime.now(SHANGHAI)


def iso_shanghai(dt: datetime | None = None) -> str:
    d = dt or now_shanghai()
    return d.isoformat(timespec="seconds")


def append_wheel(line: str) -> None:
    DESK_DIR.mkdir(parents=True, exist_ok=True)
    ts = iso_shanghai()
    with WHEEL_LOG.open("a", encoding="utf-8") as f:
        f.write(f"{ts} {line.rstrip()}\n")


def http_json(url: str, *, method: str = "GET", body: dict | None = None, headers: dict | None = None) -> Any:
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            raw = resp.read()
            if not raw:
                return None
            return json.loads(raw.decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"HTTP {e.code} {url}: {detail}") from e
    except Exception as e:
        raise RuntimeError(f"{type(e).__name__}: {e} ({url})") from e


def rpc_call(method: str, params: list[Any]) -> Any:
    last_err: Exception | None = None
    for endpoint in SOL_RPCS:
        try:
            payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
            data = http_json(endpoint, method="POST", body=payload)
            if isinstance(data, dict) and data.get("error"):
                raise RuntimeError(str(data["error"]))
            return (data or {}).get("result")
        except Exception as e:
            last_err = e
            time.sleep(0.4)
    raise RuntimeError(f"RPC {method} failed: {last_err}")


def parse_operator() -> dict[str, Any]:
    allowlist: list[str] = []
    live_enabled = False
    cap = 200_000_000
    if OPERATOR_TOML.exists():
        text = OPERATOR_TOML.read_text(encoding="utf-8")
        # intentionally naive TOML scrape — file is tiny and public-key only
        m = re.search(r"allowlist\s*=\s*\[(.*?)\]", text, re.S)
        if m:
            allowlist = re.findall(r'"([1-9A-HJ-NP-Za-km-z]{32,44})"', m.group(1))
        m2 = re.search(r"enabled\s*=\s*(true|false)", text)
        if m2:
            live_enabled = m2.group(1) == "true"
        m3 = re.search(r"notional_cap_lamports\s*=\s*(\d+)", text)
        if m3:
            cap = int(m3.group(1))
    wallet = allowlist[0] if allowlist else WALLET_FALLBACK
    return {
        "wallet": wallet,
        "allowlist": allowlist or [wallet],
        "live_enabled": live_enabled,
        "notional_cap_lamports": cap,
        "notional_cap_sol": cap / 1e9,
    }


class DeskState:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.operator = parse_operator()
        self.mode = {
            "label": "实盘行情 / 研究 — 未开闸",
            "live_trading": False,
            "live_flag": bool(self.operator["live_enabled"]),
            "note": "只读公共行情与公开余额；买入需人工批准；当前不会发送链上交易。",
        }
        self.wallet = {
            "address": self.operator["wallet"],
            "sol": None,
            "usdc": None,
            "updated_at": None,
            "error": None,
        }
        self.sources = {
            "geckoterminal_new_pools": {"ok": None, "error": None, "updated_at": None},
            "dexscreener": {"ok": None, "error": None, "updated_at": None},
            "solana_rpc": {"ok": None, "error": None, "updated_at": None},
            "ohlcv": {"ok": None, "error": None, "updated_at": None},
        }
        self.tokens: dict[str, dict[str, Any]] = {}
        self.focus_mint: str | None = None
        self.pipeline_order: list[str] = []
        self.fills: list[dict[str, Any]] = []  # only real ledger fills; empty until proven
        self.started_at = iso_shanghai()
        self.last_cycle_at: str | None = None
        self.cycle_error: str | None = None

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            tokens = [self.tokens[m] for m in self.pipeline_order if m in self.tokens]
            focus = self.tokens.get(self.focus_mint) if self.focus_mint else None
            return {
                "seats": SEATS,
                "mode": self.mode,
                "operator": {
                    "wallet": self.operator["wallet"],
                    "live_enabled": self.operator["live_enabled"],
                    "notional_cap_sol": self.operator["notional_cap_sol"],
                },
                "wallet": self.wallet,
                "sources": self.sources,
                "tokens": tokens,
                "focus": focus,
                "fills": self.fills,
                "started_at": self.started_at,
                "last_cycle_at": self.last_cycle_at,
                "cycle_error": self.cycle_error,
                "server_time": iso_shanghai(),
                "timezone": "Asia/Shanghai (UTC+8)",
            }


STATE = DeskState()
HOLDER_CACHE: dict[str, tuple[float, dict]] = {}
HOLDER_CACHE_TTL = 300.0


def load_real_fills() -> list[dict[str, Any]]:
    """Only return fills with on-chain evidence from desk ledger/journal. Never invent."""
    fills: list[dict[str, Any]] = []
    journal = DESK_DIR / "journal"
    positions = DESK_DIR / "positions"
    # Look for JSONL / markdown receipts that explicitly contain a signature
    for folder in (journal, positions, DESK_DIR / "leads"):
        if not folder.exists():
            continue
        for path in folder.glob("*"):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            # Require an explicit venue/signature style marker — no paper dry_run
            if "dry_run" in text and "venue_tx_ref" in text:
                continue
            for m in re.finditer(
                r'(?:signature|venue_tx_ref|tx)\s*[:=]\s*["\']?([1-9A-HJ-NP-Za-km-z]{64,88})',
                text,
                re.I,
            ):
                sig = m.group(1)
                if "dry" in sig.lower():
                    continue
                fills.append(
                    {
                        "signature": sig,
                        "source_file": str(path),
                        "note": "来自台账文件的签名引用（未二次验证）",
                    }
                )
    # Dedup
    seen = set()
    out = []
    for f in fills:
        if f["signature"] in seen:
            continue
        seen.add(f["signature"])
        out.append(f)
    return out


def set_source(name: str, ok: bool, error: str | None = None) -> None:
    with STATE.lock:
        STATE.sources[name] = {
            "ok": ok,
            "error": error,
            "updated_at": iso_shanghai(),
        }


def refresh_wallet() -> None:
    wallet = STATE.operator["wallet"]
    try:
        bal = rpc_call("getBalance", [wallet])
        lamports = int((bal or {}).get("value", 0))
        sol = lamports / 1e9
        usdc = 0.0
        try:
            accounts = rpc_call(
                "getTokenAccountsByOwner",
                [wallet, {"mint": USDC_MINT}, {"encoding": "jsonParsed"}],
            )
            for a in (accounts or {}).get("value") or []:
                amt = (
                    a.get("account", {})
                    .get("data", {})
                    .get("parsed", {})
                    .get("info", {})
                    .get("tokenAmount", {})
                )
                if amt and amt.get("uiAmount") is not None:
                    usdc += float(amt["uiAmount"])
        except Exception as e:
            # USDC read failure shouldn't wipe SOL
            with STATE.lock:
                STATE.wallet["error"] = f"USDC 查询失败: {e}"
        with STATE.lock:
            STATE.wallet.update(
                {
                    "address": wallet,
                    "sol": sol,
                    "usdc": usdc,
                    "updated_at": iso_shanghai(),
                    "error": None if "USDC" not in (STATE.wallet.get("error") or "") else STATE.wallet.get("error"),
                }
            )
        set_source("solana_rpc", True, None)
    except Exception as e:
        with STATE.lock:
            STATE.wallet["error"] = str(e)
            STATE.wallet["updated_at"] = iso_shanghai()
        set_source("solana_rpc", False, str(e))
        append_wheel(f"WALLET_ERROR {e}")


def fetch_new_pools() -> list[dict[str, Any]]:
    url = f"{GECKO}/networks/solana/new_pools?page=1"
    data = http_json(url)
    out: list[dict[str, Any]] = []
    for item in (data or {}).get("data") or []:
        attrs = item.get("attributes") or {}
        rel = item.get("relationships") or {}
        base_id = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
        quote_id = ((rel.get("quote_token") or {}).get("data") or {}).get("id") or ""
        dex_id = ((rel.get("dex") or {}).get("data") or {}).get("id") or ""
        # base_token id like solana_<mint>
        mint = base_id.split("_", 1)[-1] if base_id else ""
        quote = quote_id.split("_", 1)[-1] if quote_id else ""
        if not mint or len(mint) < 32:
            continue
        # Prefer SOL-quoted memes; keep pump-fun when present
        name = attrs.get("name") or ""
        symbol = name.split("/")[0].strip() if "/" in name else name
        out.append(
            {
                "mint": mint,
                "symbol": symbol[:24] or mint[:6],
                "name": name,
                "pool_address": attrs.get("address"),
                "pool_created_at": attrs.get("pool_created_at"),
                "price_usd": _to_float(attrs.get("base_token_price_usd")),
                "dex": dex_id,
                "quote_mint": quote,
                "source": "geckoterminal:new_pools",
            }
        )
    set_source("geckoterminal_new_pools", True, None)
    return out


def fetch_dex_profiles() -> list[dict[str, Any]]:
    data = http_json(f"{DEX}/token-profiles/latest/v1")
    out: list[dict[str, Any]] = []
    if not isinstance(data, list):
        set_source("dexscreener", False, "unexpected payload")
        return out
    for item in data:
        if item.get("chainId") != "solana":
            continue
        mint = item.get("tokenAddress") or ""
        if not mint:
            continue
        out.append(
            {
                "mint": mint,
                "symbol": (mint[-4:] if mint.endswith("pump") else mint[:6]),
                "name": (item.get("description") or "")[:48] or mint[:8],
                "pool_address": None,
                "pool_created_at": None,
                "price_usd": None,
                "dex": "dexscreener-profile",
                "quote_mint": None,
                "source": "dexscreener:token-profiles",
                "url": item.get("url"),
            }
        )
    set_source("dexscreener", True, None)
    return out


def _to_float(v: Any) -> float | None:
    try:
        if v is None or v == "":
            return None
        return float(v)
    except Exception:
        return None


def enrich_dex(mint: str) -> dict[str, Any]:
    data = http_json(f"{DEX}/latest/dex/tokens/{mint}")
    pairs = data.get("pairs") or [] if isinstance(data, dict) else []
    # Prefer solana + pumpfun/pumpswap/raydium
    pairs = [p for p in pairs if p.get("chainId") == "solana"]
    if not pairs:
        return {"error": "DexScreener 无配对", "pairs": []}
    pairs.sort(key=lambda p: float(((p.get("volume") or {}).get("h24") or 0)), reverse=True)
    p = pairs[0]
    vol = p.get("volume") or {}
    txns = p.get("txns") or {}
    liq = p.get("liquidity") or {}
    vol_m5 = _to_float(vol.get("m5"))
    vol_h1 = _to_float(vol.get("h1"))
    # comparison window: average 5m inside last hour = h1/12
    ratio = None
    volume_pass = False
    volume_blind = False
    if vol_m5 is not None and vol_h1 is not None and vol_h1 > 0:
        avg5 = vol_h1 / 12.0
        if avg5 > 0:
            ratio = vol_m5 / avg5
            volume_pass = ratio >= 3.0
        else:
            volume_blind = True
    else:
        volume_blind = True
    return {
        "dexId": p.get("dexId"),
        "pairAddress": p.get("pairAddress"),
        "url": p.get("url"),
        "priceUsd": _to_float(p.get("priceUsd")),
        "priceNative": p.get("priceNative"),
        "fdv": p.get("fdv"),
        "liquidity_usd": _to_float(liq.get("usd")) if isinstance(liq, dict) else None,
        "volume": {"m5": vol_m5, "h1": vol_h1, "h6": _to_float(vol.get("h6")), "h24": _to_float(vol.get("h24"))},
        "txns_m5": txns.get("m5"),
        "pairCreatedAt": p.get("pairCreatedAt"),
        "baseToken": p.get("baseToken"),
        "volume_3x": {
            "pass": volume_pass,
            "ratio": round(ratio, 3) if ratio is not None else None,
            "method": "dexscreener vol_m5/(vol_h1/12)",
            "blind": volume_blind,
        },
    }


def fetch_ohlcv(pool_address: str | None, mint: str) -> dict[str, Any]:
    """1-minute candles from GeckoTerminal when pool is known."""
    if not pool_address:
        # try resolve pool via gecko search by token
        try:
            q = urllib.parse.quote(mint)
            data = http_json(f"{GECKO}/search/pools?query={q}&network=solana&page=1")
            pools = (data or {}).get("data") or []
            if pools:
                pool_address = (pools[0].get("attributes") or {}).get("address")
        except Exception as e:
            set_source("ohlcv", False, f"pool resolve: {e}")
            return {"candles": [], "error": str(e), "pool_address": None}
    if not pool_address:
        set_source("ohlcv", False, "无池地址")
        return {"candles": [], "error": "无池地址，无法拉 K 线", "pool_address": None}
    try:
        url = f"{GECKO}/networks/solana/pools/{pool_address}/ohlcv/minute?aggregate=1&limit=120"
        data = http_json(url)
        rows = ((data or {}).get("data") or {}).get("attributes", {}).get("ohlcv_list") or []
        candles = []
        for row in rows:
            # [ts, open, high, low, close, volume]
            if not isinstance(row, list) or len(row) < 6:
                continue
            candles.append(
                {
                    "t": int(row[0]),
                    "o": float(row[1]),
                    "h": float(row[2]),
                    "l": float(row[3]),
                    "c": float(row[4]),
                    "v": float(row[5]),
                }
            )
        set_source("ohlcv", True, None)
        return {"candles": candles, "error": None, "pool_address": pool_address, "source": "geckoterminal"}
    except Exception as e:
        set_source("ohlcv", False, str(e))
        return {"candles": [], "error": str(e), "pool_address": pool_address}


def check_holders(mint: str) -> dict[str, Any]:
    now = time.time()
    cached = HOLDER_CACHE.get(mint)
    if cached and now - cached[0] < HOLDER_CACHE_TTL:
        return cached[1]
    try:
        result = rpc_call("getTokenLargestAccounts", [mint])
        values = (result or {}).get("value") or []
        amounts = []
        for v in values:
            ui = v.get("uiAmount")
            if ui is None:
                # amount / 10^decimals unknown — use raw amount as relative weight
                try:
                    amounts.append(float(v.get("amount") or 0))
                except Exception:
                    continue
            else:
                amounts.append(float(ui))
        total = sum(amounts) or 0.0
        top10_share = (sum(amounts[:10]) / total) if total else None
        # Without a known sniper registry we cannot attribute sniper/bundle %.
        out = {
            "status": "OK" if top10_share is not None else "BLIND",
            "top10_share": round(top10_share, 4) if top10_share is not None else None,
            "accounts_returned": len(values),
            "sniper_bundler": {
                "status": "BLIND",
                "pass": False,
                "reason": "无狙击/捆绑钱包登记表，无法判定占比",
                "advisory": True,
            },
            "smart_wallets": {
                "recognized_count": 0,
                "pass": False,
                "reason": "无台账认可的聪明钱登记表",
            },
        }
        HOLDER_CACHE[mint] = (now, out)
        return out
    except Exception as e:
        out = {
            "status": "BLIND",
            "reason": str(e),
            "top10_share": None,
            "sniper_bundler": {
                "status": "BLIND",
                "pass": False,
                "reason": f"持仓查询失败: {e}",
                "advisory": True,
            },
            "smart_wallets": {
                "recognized_count": 0,
                "pass": False,
                "reason": "无台账认可的聪明钱登记表",
            },
        }
        HOLDER_CACHE[mint] = (now, out)
        return out


def check_lp_lock(dex_meta: dict[str, Any], token: dict[str, Any]) -> dict[str, Any]:
    """Honest LP-lock check. Pump bonding-curve liquidity is not a locked LP."""
    dex = (dex_meta.get("dexId") or token.get("dex") or "").lower()
    liq = dex_meta.get("liquidity_usd")
    if "pump" in dex:
        return {
            "status": "FAIL",
            "pass": False,
            "blind": False,
            "reason": "Pump.fun 曲线流动性 ≠ 已锁仓 LP；按规则拒绝（未毕业/未验证锁仓）",
            "dex": dex,
            "liquidity_usd": liq,
        }
    # For other DEXes without a lock oracle, mark BLIND (fail-closed for eligibility)
    return {
        "status": "BLIND",
        "pass": False,
        "blind": True,
        "reason": "无锁仓预言机；无法确认 LP 已锁定",
        "dex": dex,
        "liquidity_usd": liq,
    }


def build_seat_states(checks: dict[str, Any], decision: str) -> list[dict[str, Any]]:
    vol = checks.get("volume_3x") or {}
    lp = checks.get("lp_lock") or {}
    holders = checks.get("holders") or {}
    sniper = holders.get("sniper_bundler") or {}
    smart = holders.get("smart_wallets") or {}

    def status_from(passed: bool | None, blind: bool = False, skipped: bool = False) -> str:
        if skipped:
            return "skip"
        if blind:
            return "blind"
        if passed is True:
            return "pass"
        if passed is False:
            return "fail"
        return "pending"

    seats = [
        {"id": "scout", "name": "侦察", "status": "pass", "detail": "已发现候选"},
        {
            "id": "signal",
            "name": "信号",
            "status": status_from(vol.get("pass"), blind=bool(vol.get("blind"))),
            "detail": f"5m量能倍数={vol.get('ratio')}" if vol.get("ratio") is not None else vol.get("method", ""),
        },
        {
            "id": "risk",
            "name": "风控",
            "status": status_from(lp.get("pass"), blind=bool(lp.get("blind"))),
            "detail": lp.get("reason") or "",
        },
        {
            "id": "whale",
            "name": "主力",
            "status": status_from(smart.get("pass"), blind=holders.get("status") == "BLIND"),
            "detail": smart.get("reason") or f"top10={holders.get('top10_share')}",
        },
        {
            "id": "rug",
            "name": "跑路监控",
            "status": status_from(False if lp.get("pass") is False and not lp.get("blind") else None, blind=True),
            "detail": "监控流动性撤出（研究模式，未挂自动卖单）",
        },
        {
            "id": "shill",
            "name": "舆情",
            "status": "blind",
            "detail": "未接入社媒工具；盲区",
        },
        {
            "id": "sniper",
            "name": "狙击",
            "status": status_from(sniper.get("pass") if sniper.get("status") != "BLIND" else None, blind=sniper.get("status") == "BLIND"),
            "detail": sniper.get("reason") or "",
        },
        {
            "id": "chief",
            "name": "首席",
            "status": "pass" if decision == "ELIGIBLE" else "fail",
            "detail": "四项齐备才放行" if decision != "ELIGIBLE" else "研究放行（仍需人工批准买入）",
        },
        {
            "id": "exit",
            "name": "离场",
            "status": "pending" if decision == "ELIGIBLE" else "skip",
            "detail": "计划：撤池即退 / 移动止盈（未启用自动发送）",
        },
        {
            "id": "journal",
            "name": "台账",
            "status": "pass",
            "detail": "已写入 wheel.log",
        },
    ]
    return seats


def evaluate_token(token: dict[str, Any]) -> dict[str, Any]:
    mint = token["mint"]
    dex_meta: dict[str, Any] = {}
    try:
        dex_meta = enrich_dex(mint)
        if dex_meta.get("error") and not dex_meta.get("volume"):
            append_wheel(f"DEX_MISS mint={mint} {dex_meta.get('error')}")
    except Exception as e:
        dex_meta = {"error": str(e)}
        set_source("dexscreener", False, str(e))

    holders = check_holders(mint)
    lp = check_lp_lock(dex_meta, token)
    vol = dex_meta.get("volume_3x") or {"pass": False, "blind": True, "ratio": None, "method": "unavailable"}

    # Risk path: LP lock must pass (not blind, not fail)
    risk_clear = bool(lp.get("pass")) and not lp.get("blind")
    sniper_ok = bool((holders.get("sniper_bundler") or {}).get("pass"))
    smart_ok = bool((holders.get("smart_wallets") or {}).get("pass"))
    vol_ok = bool(vol.get("pass")) and not vol.get("blind")

    all_four = risk_clear and sniper_ok and smart_ok and vol_ok
    decision = "ELIGIBLE" if all_four else "SKIP"
    reasons = []
    if not vol_ok:
        reasons.append("量能未达3×或盲区")
    if not risk_clear:
        reasons.append("LP锁仓未通过/盲区")
    if not sniper_ok:
        reasons.append("狙击占比未通过/盲区")
    if not smart_ok:
        reasons.append("聪明钱<3")

    base = dex_meta.get("baseToken") or {}
    symbol = base.get("symbol") or token.get("symbol") or mint[:6]
    name = base.get("name") or token.get("name") or symbol

    pool_address = token.get("pool_address") or dex_meta.get("pairAddress")
    ohlcv = fetch_ohlcv(pool_address, mint)

    checks = {
        "volume_3x": vol,
        "lp_lock": lp,
        "holders": holders,
        "all_four": {
            "risk_clear": risk_clear,
            "sniper_ok": sniper_ok,
            "smart_ok": smart_ok,
            "volume_ok": vol_ok,
            "pass": all_four,
        },
    }
    seats = build_seat_states(checks, decision)
    record = {
        "mint": mint,
        "symbol": symbol,
        "name": name,
        "dex": dex_meta.get("dexId") or token.get("dex"),
        "source": token.get("source"),
        "pool_address": ohlcv.get("pool_address") or pool_address,
        "price_usd": dex_meta.get("priceUsd") or token.get("price_usd"),
        "liquidity_usd": dex_meta.get("liquidity_usd"),
        "volume": dex_meta.get("volume"),
        "url": dex_meta.get("url") or token.get("url"),
        "pair_created_at": dex_meta.get("pairCreatedAt") or token.get("pool_created_at"),
        "checks": checks,
        "seats": seats,
        "decision": decision,
        "reasons": reasons,
        "ohlcv": ohlcv,
        "updated_at": iso_shanghai(),
        "buy_note": "买入需要稍后人工按票据批准；本看板不会发送交易。",
    }
    append_wheel(
        f"PIPE mint={mint} symbol={symbol} decision={decision} "
        f"vol={vol.get('ratio')} lp={lp.get('status')} smart={smart_ok} sniper={sniper_ok}"
    )
    for seat in seats:
        append_wheel(f"SEAT mint={mint} seat={seat['name']} status={seat['status']} {seat.get('detail','')}")
    return record


def merge_candidates(pools: list[dict[str, Any]], profiles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_mint: dict[str, dict[str, Any]] = {}
    # Prefer gecko new pools (fresher + pool address)
    for c in pools + profiles:
        m = c["mint"]
        if m not in by_mint:
            by_mint[m] = c
        else:
            # fill missing pool_address
            if not by_mint[m].get("pool_address") and c.get("pool_address"):
                by_mint[m]["pool_address"] = c["pool_address"]
    # Prefer pump-ish
    ordered = sorted(
        by_mint.values(),
        key=lambda c: (
            0 if "pump" in (c.get("dex") or "") or str(c.get("mint", "")).endswith("pump") else 1,
            c.get("pool_created_at") or "",
        ),
        reverse=True,
    )
    return ordered


def run_cycle() -> None:
    try:
        pools: list[dict[str, Any]] = []
        profiles: list[dict[str, Any]] = []
        try:
            pools = fetch_new_pools()
        except Exception as e:
            set_source("geckoterminal_new_pools", False, str(e))
            append_wheel(f"SOURCE_FAIL geckoterminal_new_pools {e}")
        try:
            profiles = fetch_dex_profiles()
        except Exception as e:
            set_source("dexscreener", False, str(e))
            append_wheel(f"SOURCE_FAIL dexscreener {e}")

        candidates = merge_candidates(pools, profiles)
        if not candidates:
            with STATE.lock:
                STATE.cycle_error = "本轮无候选（数据源失败或为空）"
                STATE.last_cycle_at = iso_shanghai()
            append_wheel("CYCLE empty_candidates")
            return

        # Evaluate a few newest each cycle to keep rate limits sane
        to_eval = []
        with STATE.lock:
            known = set(STATE.tokens.keys())
        for c in candidates:
            if c["mint"] not in known:
                to_eval.append(c)
            if len(to_eval) >= 3:
                break
        # Also refresh focus token
        focus = None
        with STATE.lock:
            focus = STATE.focus_mint
        if focus and focus not in {c["mint"] for c in to_eval}:
            base = {"mint": focus, "symbol": focus[:6], "name": focus[:6], "pool_address": None, "dex": "", "source": "focus-refresh"}
            with STATE.lock:
                existing = STATE.tokens.get(focus)
                if existing and existing.get("pool_address"):
                    base["pool_address"] = existing["pool_address"]
                    base["symbol"] = existing.get("symbol") or base["symbol"]
                    base["name"] = existing.get("name") or base["name"]
                    base["dex"] = existing.get("dex") or ""
            to_eval.insert(0, base)

        for c in to_eval:
            try:
                record = evaluate_token(c)
            except Exception as e:
                append_wheel(f"EVAL_ERROR mint={c.get('mint')} {e}")
                continue
            with STATE.lock:
                STATE.tokens[record["mint"]] = record
                if record["mint"] not in STATE.pipeline_order:
                    STATE.pipeline_order.insert(0, record["mint"])
                # trim
                while len(STATE.pipeline_order) > MAX_TRACKED:
                    old = STATE.pipeline_order.pop()
                    STATE.tokens.pop(old, None)
                if STATE.focus_mint is None:
                    STATE.focus_mint = record["mint"]
                elif (STATE.tokens.get(STATE.focus_mint) or {}).get("price_usd") is None and record.get("price_usd") is not None:
                    STATE.focus_mint = record["mint"]
                STATE.last_cycle_at = iso_shanghai()
                STATE.cycle_error = None
        # Persist lightweight state (no secrets)
        try:
            snap = STATE.snapshot()
            slim = {
                "server_time": snap["server_time"],
                "wallet": snap["wallet"],
                "focus": (snap.get("focus") or {}).get("mint"),
                "token_count": len(snap["tokens"]),
                "sources": snap["sources"],
                "mode": snap["mode"],
            }
            STATE_PATH.write_text(json.dumps(slim, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
    except Exception as e:
        with STATE.lock:
            STATE.cycle_error = str(e)
            STATE.last_cycle_at = iso_shanghai()
        append_wheel(f"CYCLE_ERROR {e}")
        traceback.print_exc()


def poller_loop() -> None:
    append_wheel("DASHBOARD_START mode=research_live_quotes live_trading=false")
    refresh_wallet()
    with STATE.lock:
        STATE.fills = load_real_fills()
    # initial cycle
    run_cycle()
    last_wallet = time.time()
    last_cycle = time.time()
    last_focus = time.time()
    while True:
        time.sleep(1)
        now = time.time()
        if now - last_wallet >= POLL_WALLET_SEC:
            refresh_wallet()
            last_wallet = now
        if now - last_cycle >= POLL_NEW_SEC:
            run_cycle()
            last_cycle = now
            last_focus = now
        elif now - last_focus >= POLL_FOCUS_SEC:
            # lighter focus refresh: ohlcv + dex only
            with STATE.lock:
                mint = STATE.focus_mint
                token = dict(STATE.tokens.get(mint) or {}) if mint else None
            if mint and token:
                try:
                    dex_meta = enrich_dex(mint)
                    ohlcv = fetch_ohlcv(token.get("pool_address") or dex_meta.get("pairAddress"), mint)
                    with STATE.lock:
                        cur = STATE.tokens.get(mint)
                        if cur:
                            cur["price_usd"] = dex_meta.get("priceUsd") or cur.get("price_usd")
                            cur["volume"] = dex_meta.get("volume") or cur.get("volume")
                            cur["liquidity_usd"] = dex_meta.get("liquidity_usd")
                            cur["ohlcv"] = ohlcv
                            cur["updated_at"] = iso_shanghai()
                            if ohlcv.get("pool_address"):
                                cur["pool_address"] = ohlcv["pool_address"]
                except Exception as e:
                    append_wheel(f"FOCUS_REFRESH_ERROR mint={mint} {e}")
            last_focus = now


class Handler(BaseHTTPRequestHandler):
    server_version = "TradingDeskDashboard/0.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        # quieter
        if args and str(args[0]).startswith("GET /api/"):
            return
        super().log_message(fmt, *args)

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: Any) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode()
        self._send(code, raw, "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path in ("/", "/index.html"):
            return self._serve_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
        if path.startswith("/static/"):
            rel = path[len("/static/") :]
            return self._serve_file(STATIC_DIR / rel, None)
        if path == "/api/state":
            return self._json(200, STATE.snapshot())
        if path == "/api/log":
            n = 200
            try:
                n = min(1000, max(1, int((qs.get("n") or ["200"])[0])))
            except Exception:
                pass
            lines: list[str] = []
            if WHEEL_LOG.exists():
                with WHEEL_LOG.open("r", encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()[-n:]
            return self._json(200, {"lines": [ln.rstrip("\n") for ln in lines], "path": str(WHEEL_LOG)})
        if path == "/api/focus":
            return self._json(200, {"focus": STATE.focus_mint})
        if path == "/api/health":
            return self._json(
                200,
                {
                    "ok": True,
                    "mode": STATE.mode,
                    "server_time": iso_shanghai(),
                    "live_trading": False,
                },
            )
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode() or "{}")
        except Exception:
            return self._json(400, {"error": "invalid json"})

        if parsed.path == "/api/focus":
            mint = (body.get("mint") or "").strip()
            with STATE.lock:
                if mint not in STATE.tokens:
                    return self._json(404, {"error": "未知 mint；请等流水线收录"})
                STATE.focus_mint = mint
                append_wheel(f"FOCUS mint={mint}")
                return self._json(200, {"focus": mint})

        if parsed.path == "/api/action":
            # Explicitly refuse any send. Record intent only.
            action = (body.get("action") or "").upper()
            mint = (body.get("mint") or "").strip()
            if action in ("BUY", "SELL", "STOP"):
                append_wheel(
                    f"ACTION_BLOCKED action={action} mint={mint} reason=live_gate_closed_no_send"
                )
                return self._json(
                    403,
                    {
                        "ok": False,
                        "blocked": True,
                        "message": "未开闸：不会发送链上交易。买入/卖出需人工批准且 live 仍为 false。",
                    },
                )
            if action == "SKIP":
                append_wheel(f"ACTION skip mint={mint} by=operator_ui")
                with STATE.lock:
                    tok = STATE.tokens.get(mint)
                    if tok:
                        tok["decision"] = "SKIP"
                        tok["reasons"] = list(dict.fromkeys((tok.get("reasons") or []) + ["操作员跳过"]))
                return self._json(200, {"ok": True, "decision": "SKIP"})
            return self._json(400, {"error": "未知动作"})

        self._json(404, {"error": "not found"})

    def _serve_file(self, path: Path, content_type: str | None) -> None:
        path = path.resolve()
        if not str(path).startswith(str(STATIC_DIR.resolve())) and path != (STATIC_DIR / "index.html").resolve():
            # allow only static dir
            if STATIC_DIR.resolve() not in path.parents and path.parent != STATIC_DIR.resolve():
                return self._json(403, {"error": "forbidden"})
        if not path.exists() or not path.is_file():
            return self._json(404, {"error": "file not found"})
        if content_type is None:
            if path.suffix == ".js":
                content_type = "application/javascript; charset=utf-8"
            elif path.suffix == ".css":
                content_type = "text/css; charset=utf-8"
            elif path.suffix == ".svg":
                content_type = "image/svg+xml"
            else:
                content_type = "application/octet-stream"
        data = path.read_bytes()
        self._send(200, data, content_type)


def main() -> None:
    host = os.environ.get("DASHBOARD_HOST", "127.0.0.1")
    port = int(os.environ.get("DASHBOARD_PORT", "8787"))
    DESK_DIR.mkdir(parents=True, exist_ok=True)
    if not WHEEL_LOG.exists():
        WHEEL_LOG.write_text("", encoding="utf-8")

    t = threading.Thread(target=poller_loop, name="desk-poller", daemon=True)
    t.start()

    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"交易台看板已启动: http://{host}:{port}/", flush=True)
    print(f"日志: {WHEEL_LOG}", flush=True)
    print("模式: 实盘行情 / 研究 — 未开闸（不发送交易）", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("shutting down", flush=True)


if __name__ == "__main__":
    main()
