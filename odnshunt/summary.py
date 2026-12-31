from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional

from .colour_design_system import C, c
from .ip_utils import ip_info
from .ui_helpers import row, section, section_end, warn

# ─────────────────────────────────────────────────────────────────────────────
#  SUMMARY DISPLAY
# ─────────────────────────────────────────────────────────────────────────────


def show_summary(results: List[Dict], target: str, elapsed: float,
                 wildcard_ips: Optional[List[str]] = None,
                 ct_subs: int = 0, axfr: List[str] = None):
    real   = [r for r in results if not r.get("wildcard")]
    wc     = [r for r in results if r.get("wildcard")]
    ips    = {ip for r in results for ip in r.get("ips", [])}
    privates = [ip for ip in ips if ip_info(ip).get("private")]

    section("Scan Summary")
    row("Target",          target)
    row("Total Subdomains",str(len(results)),
        val_color=C.GREEN if results else C.DIM)
    row("  Real Hits",     str(len(real)),   val_color=C.GREEN)
    row("  Wildcard [WC]", str(len(wc)),
        val_color=C.YELLOW if wc else C.DIM)
    row("Unique IPs",      str(len(ips)),    val_color=C.CYAN)
    if privates:
        row("  Private IPs",  str(len(privates)), val_color=C.ORANGE)
    row("Elapsed",         f"{elapsed:.2f}s")
    if ct_subs:
        row("CT Log Subs",  str(ct_subs),    val_color=C.TEAL)
    if wildcard_ips:
        row("Wildcard IPs", ", ".join(wildcard_ips), val_color=C.YELLOW)
    if axfr:
        section("Zone Transfer Findings")
        for a in axfr:
            warn(a)
    section_end()

    # Top IPs
    if ips:
        ip_count = Counter(ip for r in results for ip in r.get("ips", []))
        top_ips  = ip_count.most_common(5)
        section("Top IPs by Frequency")
        for ip, cnt in top_ips:
            priv_tag = c(" (private)", C.DIM) if ip_info(ip).get("private") else ""
            row(ip, f"×{cnt}" + priv_tag, val_color=C.CYAN)
        section_end()
