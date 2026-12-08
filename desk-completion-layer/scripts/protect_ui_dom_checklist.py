#!/usr/bin/env python3
"""Expected DOM markers for a future zdjy manual protect / reduce UI.

Dry checklist only. Documents the markers a future operator control
(方案 A in docs/manual-protect-ui-gap.md) would have to show.

This script:
- does not open sockets and does not import a network client
- does not call Hyperliquid /info or /exchange
- does not place, cancel, or sign orders
- does not read environment variables or wallet files
- does not echo arguments that look like key material

Usage:
    python3 scripts/protect_ui_dom_checklist.py
    python3 scripts/protect_ui_dom_checklist.py --markers
    python3 scripts/protect_ui_dom_checklist.py path/to/local-snapshot.html

No file: print the marker list and exit 0.
Local file: scan that file only. Exit 0 when every required marker is
present and no forbidden marker is present. Exit 1 otherwise.
A private-key paste control is a forbidden marker, never a protect control.
Logout buttons are noted as not a protect control.

Exit codes:
    0  checklist printed, or local file matches
    1  local file is missing a required marker or has a forbidden marker
    2  bad arguments, a URL was passed, or an argument looks like key material
"""

import json
import re
import sys

# Future protect UI (方案 A). Comments only; nothing here is sent anywhere.
REQUIRED_MARKERS = (
    "手动保护",
    "减仓",
    "reduce-only",
    "工单号",
    "用户已按工单批准",
)

# Present on the 2026-12-08 page, and not a valid protect path.
FORBIDDEN_MARKERS = (
    "私钥",
    "private key",
    "助记词",
    "seed phrase",
)

NOT_A_PROTECT_CONTROL = ("Logout", "logout")

HEX64_RE = re.compile(r"^(0x)?[0-9a-fA-F]{64}$")
WORD_RE = re.compile(r"^[a-zA-Z]+$")


def base_fields() -> dict:
    return {
        "ticket": "BUILD-20261208-PROTECT-UI",
        "doc": "docs/manual-protect-ui-gap.md",
        "default_plan": "B",
        "dry_run": True,
        "network": False,
        "not_an_order": True,
        "key_material_used": False,
        "blocker": "BLOCKER: no-manual-protect-ui",
    }


def emit(obj: dict) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def looks_like_key_material(arg: str) -> bool:
    if HEX64_RE.match(arg):
        return True
    words = arg.split()
    if len(words) >= 12 and all(WORD_RE.match(w) for w in words):
        return True
    return False


def refuse_key(argv) -> bool:
    for arg in argv:
        if looks_like_key_material(arg):
            out = {"ok": False, "error": "rejected_key_material"}
            out.update(base_fields())
            out["detail"] = "参数像私钥或助记词，已拒绝且不回显。"
            emit(out)
            return True
    return False


def checklist_body() -> dict:
    out = {"ok": True, "mode": "document"}
    out.update(base_fields())
    out["required_markers"] = list(REQUIRED_MARKERS)
    out["forbidden_markers"] = list(FORBIDDEN_MARKERS)
    out["not_a_protect_control"] = list(NOT_A_PROTECT_CONTROL)
    out["observed_gap"] = (
        "2026-12-08 约 14:07 Asia/Shanghai：zdjy 持仓可见 HXMR；"
        "可点控件为两个 Logout；存在私钥粘贴表单且不得使用；"
        "没有手动保护 / reduce / 卖出入口。"
    )
    out["acceptance"] = (
        "未来 UI 需要 reduce-only 卖出保护，以及可改小数量的分批退出；"
        "不得用私钥粘贴代替该入口。当前默认方案 B，本脚本不改页面。"
    )
    return out


def scan_file(path: str) -> int:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    except OSError:
        out = {"ok": False, "error": "unreadable_local_file", "mode": "scan"}
        out.update(base_fields())
        out["detail"] = "打不开本地文件。本脚本不接受 URL。"
        emit(out)
        return 2

    lowered = text.lower()
    missing = [m for m in REQUIRED_MARKERS if m.lower() not in lowered]
    forbidden_hits = [m for m in FORBIDDEN_MARKERS if m.lower() in lowered]
    logout_hits = [m for m in NOT_A_PROTECT_CONTROL if m.lower() in lowered]

    ok = not missing and not forbidden_hits
    out = {"ok": ok, "mode": "scan"}
    out.update(base_fields())
    out["missing_required"] = missing
    out["forbidden_present"] = forbidden_hits
    out["logout_present_not_a_protect_control"] = logout_hits
    emit(out)
    return 0 if ok else 1


def main(argv) -> int:
    if refuse_key(argv):
        return 2

    if not argv or argv == ["--markers"]:
        emit(checklist_body())
        return 0

    if len(argv) != 1 or argv[0].startswith("-"):
        out = {"ok": False, "error": "usage"}
        out.update(base_fields())
        out["detail"] = "无参数则只打印标记；或传入一个本地文件路径。"
        emit(out)
        return 2

    path = argv[0]
    if "://" in path or path.lower().startswith("http"):
        out = {"ok": False, "error": "url_rejected"}
        out.update(base_fields())
        out["detail"] = "不抓取页面。只接受本地文件。"
        emit(out)
        return 2

    return scan_file(path)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
