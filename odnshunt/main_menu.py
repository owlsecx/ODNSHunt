from __future__ import annotations

import sys
import time

from .banner import banner
from .colour_design_system import C, c, terminal_width
from .config import load_config
from .help_text import show_help
from .interactive_lookup import (
    module_email_security, module_ip_intel, module_record_lookup, module_takeover_scan,
)
from .interactive_manage import module_export, module_history, module_settings, module_wordlist_mgr
from .interactive_scans import module_custom_scan, module_deep_scan, module_quick_scan
from .session_state import _session
from .ui_helpers import ask, clear, err, pause

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN MENU
# ─────────────────────────────────────────────────────────────────────────────


def main_menu():
    cfg = load_config()

    while True:
        clear()
        banner()

        # Session status bar
        if _session.scanned:
            real = sum(1 for r in _session.results if not r.get("wildcard"))
            wc   = sum(1 for r in _session.results if r.get("wildcard"))
            print("  " + c("Target : ", C.DIM + C.WHITE) +
                  c(_session.target, C.CYAN + C.BOLD) +
                  c("   Found : ", C.DIM + C.WHITE) +
                  c(str(real), C.GREEN + C.BOLD) +
                  c(" real", C.DIM) +
                  (c(f"  {wc} [WC]", C.YELLOW) if wc else "") +
                  c("   History : ", C.DIM + C.WHITE) +
                  c(str(len(_session.history)), C.DIM))
        else:
            print("  " + c("No active scan session", C.DIM))
        print()

        items = [
            ("1", "Quick Scan       ", "Default wordlist · A records",             C.GREEN),
            ("2", "Deep Scan        ", "NS/MX/SOA + CT logs + AXFR + IPv6",        C.MAGENTA),
            ("3", "Custom Scan      ", "Bring your own wordlist · full config",     C.MAGENTA),
            ("4", "Record Lookup    ", "Full DNS intelligence for any hostname",    C.CYAN),
            ("5", "Wordlist Mgr     ", "Preview · merge · search wordlist files",   C.CYAN),
            ("6", "Export Results   ", "JSON / CSV / TXT / HTML report",            C.YELLOW),
            ("7", "Scan History     ", "Browse & restore previous sessions",        C.GOLD),
            ("8", "IP Intelligence  ", "Reverse DNS · PTR · IP classification",     C.TEAL),
            ("A", "Email-Sec Audit  ", "SPF / DMARC / DKIM TXT scoring (NEW)",      C.ORANGE),
            ("T", "Takeover Check   ", "CNAME takeover fingerprints (NEW)",         C.RED),
            ("9", "Settings         ", "Configure defaults → ~/.odnshunt.conf",     C.DIM + C.WHITE),
        ]

        for num, name, desc, clr in items:
            print("  " + c(f"[{num}]", clr) + "  " +
                  c(name, C.WHITE) + c("─ " + desc, C.DIM))

        print()
        print(c("  [H]", C.YELLOW)  + "  " + c("Help            ", C.WHITE) +
              c("─ Full reference & tips", C.DIM))
        print(c("  [0]", C.RED)     + "  " + c("Exit", C.WHITE))
        print()
        print(c("─" * min(terminal_width(), 72), C.CYAN))

        try:
            choice = input(c("\n  [»] ", C.YELLOW) + c("Select option: ", C.WHITE)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            choice = "0"

        if choice == "0":
            print(c("\n  [✔] Goodbye! — owlsec.org  🦉\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "1":
            clear(); banner(); module_quick_scan();   pause()
        elif choice == "2":
            clear(); banner(); module_deep_scan();    pause()
        elif choice == "3":
            clear(); banner(); module_custom_scan();  pause()
        elif choice == "4":
            clear(); banner(); module_record_lookup();pause()
        elif choice == "5":
            clear(); banner(); module_wordlist_mgr(); pause()
        elif choice == "6":
            clear(); banner(); module_export();       pause()
        elif choice == "7":
            clear(); banner(); module_history();      pause()
        elif choice == "8":
            clear(); banner(); module_ip_intel();     pause()
        elif choice == "9":
            clear(); banner(); module_settings();     pause()
        elif choice == "A":
            clear(); banner(); module_email_security(); pause()
        elif choice == "T":
            clear(); banner(); module_takeover_scan(); pause()
        else:
            err("Invalid option — type H for help")
            time.sleep(1)
