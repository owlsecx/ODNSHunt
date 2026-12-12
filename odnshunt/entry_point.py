from __future__ import annotations

import argparse
import signal
import sys
import time
from typing import Optional

from . import __version__
from .banner import banner
from .colour_design_system import C, c
from .ct_harvest import ct_harvest
from .export import export_json
from .input_helpers import _load_wordlist_file
from .logging_setup import _logger
from .main_menu import main_menu
from .progress import Spinner
from .scan_config import ScanConfig
from .scanner import DNSScanner
from .summary import show_summary
from .ui_helpers import err, ok, warn
from .wordlist import DEFAULT_WORDLIST

# ─────────────────────────────────────────────────────────────────────────────
#  SIGNAL HANDLER
# ─────────────────────────────────────────────────────────────────────────────

_SCANNER_REF: Optional[DNSScanner] = None


def _sigint_handler(sig, frame):
    global _SCANNER_REF
    if _SCANNER_REF:
        warn("Aborting scan…")
        _SCANNER_REF.abort()
    else:
        print(c("\n\n  [✔] Stopped — owlsec.org 🦉\n", C.YELLOW))
        sys.exit(0)


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    signal.signal(signal.SIGINT, _sigint_handler)

    # CLI argument support (optional — interactive menu is primary)
    parser = argparse.ArgumentParser(
        prog="ODNSHunt",
        description="Fast DNS Subdomain Enumerator — owlsec.org",
        add_help=True,
    )
    parser.add_argument("-t", "--target",   help="Target domain (skip interactive prompt)")
    parser.add_argument("-w", "--wordlist", help="Wordlist file path")
    parser.add_argument("--threads",  type=int,   default=20,    help="Thread count")
    parser.add_argument("--timeout",  type=float, default=2.0,   help="DNS timeout")
    parser.add_argument("--server",   default="8.8.8.8",         help="DNS resolver")
    parser.add_argument("--deep",     action="store_true",        help="Deep scan mode")
    parser.add_argument("--ct",       action="store_true",        help="Harvest CT logs")
    parser.add_argument("--recursive",action="store_true",        help="Recursive mode")
    parser.add_argument("--delay",    type=float, default=0.0,   help="Request delay")
    parser.add_argument("--output",   help="Output JSON path")
    parser.add_argument("--no-menu",  action="store_true",
                        help="Non-interactive: run scan and exit")

    parser.add_argument("--version", action="version", version=f"ODNSHunt {__version__}")

    args = parser.parse_args()

    # Non-interactive CLI mode
    if args.no_menu and args.target:
        banner()
        target   = args.target.lower().strip()
        wordlist = DEFAULT_WORDLIST
        if args.wordlist:
            loaded = _load_wordlist_file(args.wordlist)
            if loaded:
                wordlist = loaded

        if args.ct:
            with Spinner("Fetching CT logs…"):
                ct = ct_harvest(target)
            if ct:
                ok(f"CT logs: {len(ct)} subdomains")
                extra = [s for s in ct if s not in set(wordlist)]
                wordlist = wordlist + extra

        cfg     = ScanConfig(target, wordlist,
                             threads=args.threads, timeout=args.timeout,
                             delay=args.delay, deep=args.deep,
                             recursive=args.recursive, dns_server=args.server)
        scanner = DNSScanner(cfg)
        t0      = time.time()
        results = scanner.run()
        elapsed = time.time() - t0
        show_summary(results, target, elapsed,
                     wildcard_ips=scanner.wildcard_ips)
        if args.output:
            export_json(results, target, args.output)
            ok(f"Results saved to {args.output}")
        sys.exit(0)

    # Interactive menu
    try:
        main_menu()
    except KeyboardInterrupt:
        print(c("\n\n  [✔] Stopped — owlsec.org 🦉\n", C.YELLOW))
    except Exception as e:
        err(f"Fatal error: {e}")
        _logger.exception("Unhandled exception")
        sys.exit(1)


if __name__ == "__main__":
    main()
