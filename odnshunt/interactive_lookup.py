from __future__ import annotations

import ipaddress
import json
import socket

from .colour_design_system import C, c
from .dns_resolver import (
    resolve_a, resolve_aaaa, resolve_cname, resolve_mx, resolve_ns,
    resolve_ptr, resolve_soa, resolve_txt,
)
from .email_security import analyze_email_security
from .export import export_json
from .input_helpers import _ask_dns_server, _ask_target, _ask_timeout
from .ip_utils import ip_info
from .progress import Spinner
from .session_state import _session
from .takeover import detect_takeover_risk, scan_takeover_candidates
from .ui_helpers import ask, err, nfo, ok, print_header, row, section, section_end, warn

# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 4 — RECORD LOOKUP
# ─────────────────────────────────────────────────────────────────────────────


def module_record_lookup():
    print_header("DNS Record Lookup  ─  Full Intelligence")

    section("Target")
    hostname = ask("Hostname (e.g. api.example.com)")
    if not hostname:
        err("No hostname specified"); return
    hostname = hostname.lower().strip()

    server  = _ask_dns_server()
    timeout = _ask_timeout()

    row("Host",   hostname)
    row("Server", server)

    section("A / AAAA Records")
    with Spinner("Resolving A…"):
        a_recs = resolve_a(hostname, server, timeout)
    with Spinner("Resolving AAAA…"):
        v6_recs = resolve_aaaa(hostname, server, timeout)

    if a_recs:
        row("A (IPv4)",   ", ".join(a_recs), val_color=C.GREEN)
        for ip in a_recs[:3]:
            inf = ip_info(ip)
            tags = []
            if inf.get("private"):  tags.append("private")
            if inf.get("loopback"): tags.append("loopback")
            if tags:
                row(f"  {ip}", " | ".join(tags), val_color=C.ORANGE)
    else:
        row("A (IPv4)", "No records", val_color=C.DIM)

    if v6_recs:
        row("AAAA (IPv6)", ", ".join(v6_recs), val_color=C.CYAN)

    section("PTR / FQDN")
    if a_recs:
        for ip in a_recs[:2]:
            with Spinner(f"Reverse lookup {ip}…"):
                ptr = resolve_ptr(ip, server, timeout)
            if ptr:
                row(f"PTR ({ip})", ptr, val_color=C.YELLOW)

    try:
        fqdn = socket.getfqdn(hostname)
        if fqdn != hostname:
            row("FQDN", fqdn)
    except Exception:
        pass

    section("MX / NS / TXT / SOA / CNAME")
    domain = ".".join(hostname.split(".")[-2:])

    with Spinner("Querying MX…"):
        mx = resolve_mx(domain, server, timeout)
    if mx:
        for m in mx[:5]:
            row("MX", m, val_color=C.CYAN)

    with Spinner("Querying NS…"):
        ns = resolve_ns(domain, server, timeout)
    if ns:
        row("NS", ", ".join(ns[:5]), val_color=C.CYAN)

    with Spinner("Querying TXT…"):
        txt = resolve_txt(domain, server, timeout)
    if txt:
        for t in txt[:3]:
            row("TXT", t[:72], val_color=C.DIM)

    with Spinner("Querying SOA…"):
        soa = resolve_soa(domain, server, timeout)
    if soa:
        row("SOA", soa[:72], val_color=C.DIM)

    with Spinner("Querying CNAME…"):
        cname = resolve_cname(hostname, server, timeout)
    if cname:
        row("CNAME", cname, val_color=C.YELLOW)

    if not a_recs and not v6_recs:
        warn("No DNS records found — host may not exist or may be NXDOMAIN")
    else:
        section_end()


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE — IP INTELLIGENCE
# ─────────────────────────────────────────────────────────────────────────────

def module_ip_intel():
    print_header("IP Intelligence  ─  Reverse, ASN, PTR")

    target = ask("IP address or hostname")
    if not target:
        err("Nothing entered"); return

    server  = _ask_dns_server()
    timeout = _ask_timeout()

    # Check if it's an IP or hostname
    try:
        ipaddress.ip_address(target)
        is_ip = True
    except ValueError:
        is_ip = False

    section("IP Information")
    if is_ip:
        inf = ip_info(target)
        row("IP",       target,                   val_color=C.CYAN)
        row("Version",  f"IPv{inf.get('version', '?')}")
        row("Private",  str(inf.get("private",  False)))
        row("Loopback", str(inf.get("loopback", False)))

        with Spinner("Reverse DNS lookup…"):
            ptr = resolve_ptr(target, server, timeout)
        if ptr:
            row("PTR (Hostname)", ptr, val_color=C.GREEN)
        else:
            row("PTR", "No PTR record", val_color=C.DIM)

    else:
        # Hostname — full resolution
        with Spinner("Resolving A…"):
            a_recs = resolve_a(target, server, timeout)
        with Spinner("Resolving AAAA…"):
            v6_recs = resolve_aaaa(target, server, timeout)

        if a_recs:
            row("A Records",   ", ".join(a_recs), val_color=C.GREEN)
            for ip in a_recs[:3]:
                with Spinner(f"Reverse lookup {ip}…"):
                    ptr = resolve_ptr(ip, server, timeout)
                if ptr:
                    row(f"  PTR ({ip})", ptr, val_color=C.YELLOW)
        if v6_recs:
            row("AAAA Records", ", ".join(v6_recs), val_color=C.CYAN)

    section_end()


# ─────────────────────────────────────────────────────────────────────────────
#  EMAIL SECURITY TXT AUDIT
# ─────────────────────────────────────────────────────────────────────────────

def module_email_security():
    print_header("Email Security TXT Audit — SPF / DMARC / DKIM")
    nfo("ODNSHunt focuses on fast enumeration; this module audits mail-auth TXT.")
    domain = _ask_target()
    if not domain:
        return
    server = _ask_dns_server()
    timeout = _ask_timeout()
    section("Querying TXT / DMARC / DKIM selectors")
    with Spinner("Analyzing email security records…"):
        report = analyze_email_security(domain, server, timeout)
    section_end()
    grade_col = {"A": C.GREEN, "B": C.TEAL, "C": C.YELLOW, "D": C.ORANGE, "F": C.RED}.get(
        report["grade"], C.WHITE)
    row("Domain", report["domain"])
    row("Grade", f"{report['grade']} ({report['score']}/100)", val_color=grade_col)
    row("SPF", report["spf"] or "— missing —",
        val_color=C.GREEN if report["spf"] else C.RED)
    row("DMARC", (report["dmarc"] or "— missing —")[:80],
        val_color=C.GREEN if report["dmarc"] else C.RED)
    if report["dkim_selectors"]:
        for sel, val in report["dkim_selectors"].items():
            row(f"DKIM:{sel}", val[:70], val_color=C.GREEN)
    else:
        row("DKIM", "no common selectors", val_color=C.YELLOW)
    if report["issues"]:
        section("Issues")
        for issue in report["issues"]:
            warn(issue)
        section_end()
    out = ask("Save JSON report (Enter to skip)", "")
    if out:
        try:
            export_json([{"email_security": report}], domain, out)
            ok(f"Saved → {out}")
        except Exception as e:
            err(str(e))


# ─────────────────────────────────────────────────────────────────────────────
#  TAKEOVER FINGERPRINT SCAN
# ─────────────────────────────────────────────────────────────────────────────

def module_takeover_scan():
    print_header("Takeover Fingerprint Scan — CNAME Heuristics")
    nfo("Flags CNAMEs pointing at claimable third-party hosts (no HTTP probes).")
    if not _session.results:
        warn("No session results — run a Quick/Deep/Custom scan first, or enter a host.")
        host = ask("Single hostname to check (or Enter to abort)", "")
        if not host:
            return
        cname = resolve_cname(host)
        risk = detect_takeover_risk(cname)
        row("Hostname", host)
        row("CNAME", cname or "—")
        if risk:
            alert = c(f"{risk['provider']}: {risk['note']}", C.RED)
            row("Risk", alert)
        else:
            ok("No known takeover fingerprint on CNAME")
        return
    server = _ask_dns_server()
    hits = scan_takeover_candidates(_session.results, server)
    if not hits:
        ok(f"No takeover fingerprints in {len(_session.results)} results")
        return
    warn(f"Found {len(hits)} potential takeover candidate(s)")
    for h in hits:
        print("  " + c("[!]", C.RED) + "  " +
              c(h["hostname"], C.BOLD + C.WHITE) +
              c(f"  →  {h['cname']}", C.CYAN) +
              c(f"  [{h['provider']}]", C.ORANGE))
        print("       " + c(h["note"], C.DIM))
    out = ask("Save JSON (Enter to skip)", "")
    if out:
        try:
            with open(out, "w", encoding="utf-8") as f:
                json.dump(hits, f, indent=2)
            ok(f"Saved → {out}")
        except Exception as e:
            err(str(e))
