from __future__ import annotations

from .colour_design_system import C, c, terminal_width

# ─────────────────────────────────────────────────────────────────────────────
#  BANNER
# ─────────────────────────────────────────────────────────────────────────────


def banner():
    w = terminal_width()
    print(c("""
  ██████╗ ██████╗ ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███╗   ██╗████████╗
 ██╔═══██╗██╔══██╗████╗  ██║██╔════╝██║  ██║██║   ██║████╗  ██║╚══██╔══╝
 ██║   ██║██║  ██║██╔██╗ ██║███████╗███████║██║   ██║██╔██╗ ██║   ██║   
 ██║   ██║██║  ██║██║╚██╗██║╚════██║██╔══██║██║   ██║██║╚██╗██║   ██║   
 ╚██████╔╝██████╔╝██║ ╚████║███████║██║  ██║╚██████╔╝██║ ╚████║   ██║   
  ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝
""", C.CYAN, C.BOLD))

    ver_line = "  Fast DNS Subdomain Enumerator  •  v1.0"
    dev_line = f"  Developer: {c('khaled.s.haddad', C.CYAN, C.BOLD)}   Website: {c('owlsec.org', C.CYAN, C.BOLD)}"
    feat = ("  Brute-force · Wildcard · CT Logs · AXFR · Email-Sec TXT · Takeover")
    print(c(ver_line, C.MAGENTA, C.BOLD))
    print(c(feat, C.WHITE))
    print()
    print(dev_line)
    print(c("─" * min(w, 72), C.CYAN))
    print()
