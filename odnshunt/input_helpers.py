from __future__ import annotations

import ipaddress
import re
from pathlib import Path
from typing import List, Optional

from .ui_helpers import ask, err, ok, warn

# ─────────────────────────────────────────────────────────────────────────────
#  COMMON INPUT HELPERS
# ─────────────────────────────────────────────────────────────────────────────


def _ask_target() -> str:
    domain = ask("Target domain (e.g. example.com)")
    domain = re.sub(r"https?://", "", domain).rstrip("/").lower().strip()
    return domain


def _ask_threads(default: int = 20) -> int:
    v = ask("Threads", str(default))
    return int(v) if v.isdigit() and int(v) > 0 else default


def _ask_timeout(default: float = 2.0) -> float:
    v = ask("Timeout (seconds)", str(default))
    try:    return max(0.1, float(v))
    except: return default


def _ask_dns_server(default: str = "8.8.8.8") -> str:
    v = ask("DNS resolver IP", default)
    try:
        ipaddress.ip_address(v)
        return v
    except Exception:
        warn(f"Invalid IP '{v}' — using {default}")
        return default


def _load_wordlist_file(path: str) -> Optional[List[str]]:
    p = Path(path)
    if not p.exists():
        err(f"File not found: {path}")
        return None
    try:
        with open(p, "r", errors="ignore") as f:
            lines = [ln.strip() for ln in f if ln.strip()
                     and not ln.startswith("#")]
        ok(f"Loaded {len(lines)} entries from {p.name}")
        return lines
    except Exception as e:
        err(f"Cannot read wordlist: {e}")
        return None
