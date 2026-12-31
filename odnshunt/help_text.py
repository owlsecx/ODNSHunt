from __future__ import annotations

from .colour_design_system import C, c, terminal_width

# ─────────────────────────────────────────────────────────────────────────────
#  HELP
# ─────────────────────────────────────────────────────────────────────────────


def show_help():
    w  = terminal_width()
    bw = min(w, 72)
    hr = "═" * (bw - 2)
    print()
    print(c("╔" + hr + "╗", C.CYAN))

    def hl(text: str):
        pad = bw - 2 - len(C.strip(text))
        print(c("║", C.CYAN) + text + " " * max(pad, 0) + c("║", C.CYAN))

    def blank():
        print(c("║", C.CYAN) + " " * (bw - 2) + c("║", C.CYAN))

    hl(c("                   ODNSHunt  v1.0  —  Help", C.BOLD + C.WHITE))
    print(c("╠" + hr + "╣", C.CYAN))
    blank()
    hl(c("  DESCRIPTION", C.YELLOW + C.BOLD))
    hl(c("    Professional multi-threaded DNS enumeration suite for Linux.", C.WHITE))
    hl(c("    Built on stdlib only — no external dependencies required.", C.WHITE))
    blank()
    hl(c("  SCAN MODES", C.YELLOW + C.BOLD))
    hl(c("    [1]  Quick Scan       Default wordlist, A records only", C.WHITE))
    hl(c("    [2]  Deep Scan        NS/MX/SOA + CT logs + AXFR + AAAA", C.WHITE))
    hl(c("    [3]  Custom Scan      Your own wordlist, full config", C.WHITE))
    hl(c("    [4]  Record Lookup    Full DNS intelligence for any host", C.WHITE))
    hl(c("    [5]  Wordlist Mgr     Preview, merge, search wordlists", C.WHITE))
    hl(c("    [6]  Export           JSON / CSV / TXT / HTML reports", C.WHITE))
    hl(c("    [7]  History          Browse & restore past sessions", C.WHITE))
    hl(c("    [8]  IP Intel         Reverse DNS, PTR, IP classification", C.WHITE))
    hl(c("    [9]  Settings         Persist defaults to ~/.odnshunt.conf", C.WHITE))
    blank()
    hl(c("  RECORD TYPES RESOLVED", C.YELLOW + C.BOLD))
    hl(c("    A · AAAA · MX · NS · TXT · CNAME · SOA · PTR", C.WHITE))
    blank()
    hl(c("  WILDCARD DETECTION", C.YELLOW + C.BOLD))
    hl(c("    Random nxdomain probe. Wildcard IPs flagged [WC].", C.WHITE))
    hl(c("    Smart filter: pure matches skipped, partials flagged.", C.WHITE))
    blank()
    hl(c("  CERTIFICATE TRANSPARENCY", C.YELLOW + C.BOLD))
    hl(c("    Queries crt.sh for all issued certs matching domain.", C.WHITE))
    hl(c("    Discovered subdomains merged into scan wordlist.", C.WHITE))
    blank()
    hl(c("  TIPS", C.YELLOW + C.BOLD))
    hl(c("    • Threads 20–50 for speed, lower for stealth.", C.WHITE))
    hl(c("    • Use delay + random delay to evade rate limits.", C.WHITE))
    hl(c("    • Deep Scan = most thorough reconnaissance.", C.WHITE))
    hl(c("    • Export HTML for a shareable visual report.", C.WHITE))
    blank()
    print(c("╚" + hr + "╝", C.CYAN))
    print()
