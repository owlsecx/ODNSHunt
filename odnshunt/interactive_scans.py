from __future__ import annotations

import time
from typing import List

from .colour_design_system import C, c
from .ct_harvest import ct_harvest
from .dns_resolver import resolve_mx, resolve_ns, resolve_soa, resolve_txt, try_zone_transfer
from .input_helpers import _ask_dns_server, _ask_target, _ask_threads, _ask_timeout, _load_wordlist_file
from .progress import Spinner
from .scan_config import ScanConfig
from .scanner import DNSScanner
from .session_state import _session
from .summary import show_summary
from .ui_helpers import ask, ask_yn, err, nfo, ok, print_header, row, section, warn
from .wordlist import DEFAULT_WORDLIST

# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 1 — QUICK SCAN
# ─────────────────────────────────────────────────────────────────────────────


def module_quick_scan():
    print_header("Quick Scan  ─  Default Wordlist")

    section("Configuration")
    target = _ask_target()
    if not target:
        err("No domain specified"); return

    threads = _ask_threads()
    timeout = _ask_timeout()
    server  = _ask_dns_server()

    section("Scan")
    cfg = ScanConfig(target, DEFAULT_WORDLIST,
                     threads=threads, timeout=timeout,
                     dns_server=server)
    scanner = DNSScanner(cfg)

    t0      = time.time()
    results = scanner.run()
    elapsed = time.time() - t0

    show_summary(results, target, elapsed,
                 wildcard_ips=scanner.wildcard_ips)
    _session.archive()
    _session.target    = target
    _session.results   = results
    _session.scanned   = True
    _session.wildcard_ips = scanner.wildcard_ips


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 2 — DEEP SCAN
# ─────────────────────────────────────────────────────────────────────────────

def module_deep_scan():
    print_header("Deep Scan  ─  All Records + Wildcard + CT Logs")

    section("Configuration")
    target = _ask_target()
    if not target: err("No domain specified"); return

    threads    = _ask_threads()
    timeout    = _ask_timeout()
    server     = _ask_dns_server()
    recursive  = ask_yn("Recursive sub-subdomain discovery", False)
    delay_s    = ask("Request delay seconds", "0")
    try:   delay = float(delay_s)
    except: delay = 0.0
    rand_delay = ask_yn("Randomize delay", False) if delay > 0 else False

    # Pre-scan intelligence
    section("Pre-scan Intelligence")
    ns_list = []
    with Spinner("Querying NS records…"):
        ns_list = resolve_ns(target, server, timeout)
    if ns_list:
        row("NS Records", ", ".join(ns_list), val_color=C.CYAN)
    else:
        warn("No NS records found")

    mx_list = []
    with Spinner("Querying MX records…"):
        mx_list = resolve_mx(target, server, timeout)
    if mx_list:
        row("MX Records", " / ".join(mx_list[:3]), val_color=C.CYAN)

    txt_list = []
    with Spinner("Querying TXT records…"):
        txt_list = resolve_txt(target, server, timeout)
    if txt_list:
        row("TXT Records", str(len(txt_list)) + " found", val_color=C.DIM)

    soa = None
    with Spinner("Querying SOA…"):
        soa = resolve_soa(target, server, timeout)
    if soa:
        row("SOA", soa[:60], val_color=C.DIM)

    # CT Logs
    ct_subs: List[str] = []
    if ask_yn("Harvest Certificate Transparency logs (crt.sh)", True):
        with Spinner("Fetching CT logs…"):
            ct_subs = ct_harvest(target, timeout=10.0)
        if ct_subs:
            ok(f"CT logs found {len(ct_subs)} unique subdomains")
        else:
            nfo("CT logs returned no results")

    # Zone transfer
    axfr: List[str] = []
    if ns_list and ask_yn("Attempt zone transfer (AXFR)", False):
        with Spinner("Attempting AXFR…"):
            axfr = try_zone_transfer(target, ns_list, timeout)
        if axfr:
            for a in axfr:
                warn(a)
        else:
            ok("Zone transfer not allowed (expected)")

    # Merge CT subs into wordlist
    wordlist = DEFAULT_WORDLIST[:]
    if ct_subs:
        extra = [s for s in ct_subs if s not in set(wordlist)]
        wordlist = wordlist + extra
        nfo(f"Merged CT subs: wordlist expanded to {len(wordlist)} entries")

    section("Scan")
    cfg = ScanConfig(
        target, wordlist,
        threads=threads, timeout=timeout,
        delay=delay, rand_delay=rand_delay,
        recursive=recursive, deep=True,
        dns_server=server,
    )
    scanner = DNSScanner(cfg)

    t0      = time.time()
    results = scanner.run()
    elapsed = time.time() - t0

    # Show AAAA detail
    aaaa_hits = [(r["hostname"], r["records"].get("AAAA", []))
                 for r in results if r.get("records", {}).get("AAAA")]
    if aaaa_hits:
        section("IPv6 (AAAA) Hits")
        for hn, ips6 in aaaa_hits:
            print("  " + c("│", C.YELLOW) + "  " +
                  c(hn, C.WHITE) + "  " + c(", ".join(ips6), C.CYAN))

    show_summary(results, target, elapsed,
                 wildcard_ips=scanner.wildcard_ips,
                 ct_subs=len(ct_subs), axfr=axfr)

    _session.archive()
    _session.target       = target
    _session.results      = results
    _session.scanned      = True
    _session.wildcard_ips = scanner.wildcard_ips
    _session.ns_records   = ns_list
    _session.mx_records   = mx_list
    _session.soa          = soa
    _session.ct_subs      = ct_subs
    _session.axfr_result  = axfr


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 3 — CUSTOM SCAN
# ─────────────────────────────────────────────────────────────────────────────

def module_custom_scan():
    print_header("Custom Scan  ─  Your Wordlist File")

    section("Configuration")
    target = _ask_target()
    if not target: err("No domain specified"); return

    wl_path  = ask("Wordlist file path (Enter = built-in)")
    wordlist = DEFAULT_WORDLIST
    if wl_path:
        loaded = _load_wordlist_file(wl_path)
        if loaded:
            wordlist = loaded
        else:
            warn("Falling back to built-in wordlist")
    nfo(f"Wordlist: {len(wordlist)} entries")

    threads    = _ask_threads()
    timeout    = _ask_timeout()
    server     = _ask_dns_server()
    deep       = ask_yn("Resolve AAAA and CNAME (deep mode)", True)
    recursive  = ask_yn("Recursive sub-subdomain discovery", False)
    delay_s    = ask("Request delay seconds", "0")
    try:   delay = float(delay_s)
    except: delay = 0.0

    section("Scan")
    cfg = ScanConfig(target, wordlist,
                     threads=threads, timeout=timeout,
                     delay=delay, deep=deep, recursive=recursive,
                     dns_server=server)
    scanner = DNSScanner(cfg)

    t0      = time.time()
    results = scanner.run()
    elapsed = time.time() - t0

    show_summary(results, target, elapsed,
                 wildcard_ips=scanner.wildcard_ips)

    _session.archive()
    _session.target       = target
    _session.results      = results
    _session.scanned      = True
    _session.wildcard_ips = scanner.wildcard_ips
