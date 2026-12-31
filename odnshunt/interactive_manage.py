from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .colour_design_system import C, c
from .config import CONFIG_PATH, load_config, save_config
from .export import _atomic_write, export_csv, export_html, export_json, export_txt
from .input_helpers import _load_wordlist_file
from .session_state import _session
from .ui_helpers import ask, ask_yn, err, nfo, ok, print_header, row, section, warn
from .wordlist import DEFAULT_WORDLIST

# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 5 — WORDLIST MANAGER
# ─────────────────────────────────────────────────────────────────────────────


def module_wordlist_mgr():
    print_header("Wordlist Manager")

    section("Built-in Wordlist")
    row("Entries",  str(len(DEFAULT_WORDLIST)))
    row("Preview",  ", ".join(DEFAULT_WORDLIST[:10]) + "…")

    while True:
        print()
        print(c("  [1]", C.CYAN) + c("  Preview built-in wordlist", C.WHITE))
        print(c("  [2]", C.CYAN) + c("  Load & inspect custom file", C.WHITE))
        print(c("  [3]", C.CYAN) + c("  Merge built-in + custom file", C.WHITE))
        print(c("  [4]", C.CYAN) + c("  Search wordlist for pattern", C.WHITE))
        print(c("  [0]", C.RED)  + c("  Back", C.WHITE))
        ch = ask("Option", "0")

        if ch == "0":
            break

        elif ch == "1":
            n = int(ask("How many entries to preview", "30"))
            print()
            for i, w in enumerate(DEFAULT_WORDLIST[:n]):
                print("  " + c("│", C.YELLOW) + "  " +
                      c(f"{i+1:<4}", C.DIM) + c(w, C.WHITE))
            if len(DEFAULT_WORDLIST) > n:
                nfo(f"… {len(DEFAULT_WORDLIST) - n} more entries")

        elif ch == "2":
            path = ask("Wordlist file path")
            loaded = _load_wordlist_file(path)
            if loaded:
                n = int(ask("Preview how many entries", "30"))
                section(f"Preview — {path}")
                row("Total", str(len(loaded)))
                row("Size",  f"{Path(path).stat().st_size / 1024:.1f} KB")
                print()
                for i, w in enumerate(loaded[:n]):
                    print("  " + c("│", C.YELLOW) + "  " +
                          c(f"{i+1:<4}", C.DIM) + c(w, C.WHITE))

        elif ch == "3":
            path   = ask("Custom wordlist to merge")
            loaded = _load_wordlist_file(path)
            if loaded:
                existing = set(DEFAULT_WORDLIST)
                new_subs = [w for w in loaded if w not in existing]
                merged   = DEFAULT_WORDLIST + new_subs
                ok(f"Merged: {len(DEFAULT_WORDLIST)} built-in + "
                   f"{len(new_subs)} new = {len(merged)} total")
                save_path = ask("Save merged wordlist to", "/tmp/merged_wl.txt")
                _atomic_write(save_path, "\n".join(merged))
                ok(f"Saved to {save_path}")

        elif ch == "4":
            pat = ask("Search pattern (regex)")
            if pat:
                try:
                    rx = re.compile(pat, re.IGNORECASE)
                    hits = [w for w in DEFAULT_WORDLIST if rx.search(w)]
                    section(f"Matches for '{pat}'")
                    row("Count", str(len(hits)))
                    for h in hits:
                        print("  " + c("│", C.YELLOW) + "  " + c(h, C.GREEN))
                except re.error as e:
                    err(f"Invalid regex: {e}")


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 6 — EXPORT
# ─────────────────────────────────────────────────────────────────────────────

def module_export():
    print_header("Export Results")

    if not _session.scanned or not _session.results:
        warn("No scan results available — run a scan first"); return

    results = _session.results
    target  = _session.target

    real = sum(1 for r in results if not r.get("wildcard"))
    wc   = sum(1 for r in results if r.get("wildcard"))
    row("Target",       target)
    row("Total Found",  str(len(results)), val_color=C.GREEN)
    row("Real Hits",    str(real),         val_color=C.GREEN)
    row("Wildcard [WC]",str(wc),           val_color=C.YELLOW if wc else C.DIM)

    section("Export Format")
    print(c("  [1]", C.CYAN) + c("  JSON  ", C.WHITE) + c("─ full structured data", C.DIM))
    print(c("  [2]", C.CYAN) + c("  CSV   ", C.WHITE) + c("─ spreadsheet-friendly", C.DIM))
    print(c("  [3]", C.CYAN) + c("  TXT   ", C.WHITE) + c("─ human-readable report", C.DIM))
    print(c("  [4]", C.CYAN) + c("  HTML  ", C.WHITE) + c("─ interactive web report", C.DIM))
    print(c("  [5]", C.CYAN) + c("  All   ", C.WHITE) + c("─ all four formats", C.DIM))

    ch  = ask("Format [1/2/3/4/5]", "1")
    ts  = datetime.now().strftime("%Y%m%d_%H%M%S")
    tgt = re.sub(r"[^a-z0-9_]", "_", target)
    out = Path(ask("Output directory", str(Path.home() / "odnshunt_results")))
    out.mkdir(parents=True, exist_ok=True)

    extra = {}
    if _session.ns_records:
        extra["ns_records"] = _session.ns_records
    if _session.mx_records:
        extra["mx_records"] = _session.mx_records
    if _session.soa:
        extra["soa"] = _session.soa
    if _session.ct_subs:
        extra["ct_subs_count"] = len(_session.ct_subs)
    if _session.axfr_result:
        extra["axfr"] = _session.axfr_result

    def _save(fmt: str):
        default = str(out / f"odnshunt_{tgt}_{ts}.{fmt}")
        path = ask(f"{fmt.upper()} path", default)
        try:
            if fmt == "json":
                export_json(results, target, path, extra)
            elif fmt == "csv":
                export_csv(results, path)
            elif fmt == "txt":
                export_txt(results, target, path)
            elif fmt == "html":
                export_html(results, target, path)
            ok(f"Saved → {path}")
        except Exception as e:
            err(f"Export failed: {e}")

    fmt_map = {"1": ["json"], "2": ["csv"], "3": ["txt"],
               "4": ["html"], "5": ["json", "csv", "txt", "html"]}
    fmts = fmt_map.get(ch)
    if fmts:
        for f in fmts:
            _save(f)
    else:
        err("Invalid option")


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 7 — SCAN HISTORY
# ─────────────────────────────────────────────────────────────────────────────

def module_history():
    print_header("Scan History")

    if not _session.history:
        warn("No scan history in this session"); return

    section("Previous Scans")
    for i, h in enumerate(_session.history, 1):
        row(f"[{i}] {h['target']}", f"{h['found']} found  •  {h['time'][:19]}",
            val_color=C.GREEN)

    ch = ask("Restore session #  (Enter = skip)")
    if ch.isdigit():
        idx = int(ch) - 1
        if 0 <= idx < len(_session.history):
            entry = _session.history[idx]
            _session.target  = entry["target"]
            _session.results = entry["results"]
            _session.scanned = True
            ok(f"Restored session: {entry['target']} "
               f"({len(entry['results'])} subdomains)")
        else:
            err("Invalid index")


# ─────────────────────────────────────────────────────────────────────────────
#  MODULE 8 — SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

def module_settings():
    print_header("Settings  ─  ~/.odnshunt.conf")

    cfg = load_config()
    d   = cfg["defaults"]

    section("Current Settings")
    for k, v in d.items():
        row(k, v)

    if not ask_yn("Edit settings", False):
        return

    section("Edit (Enter = keep current)")
    d["threads"]    = ask("Threads",       d.get("threads", "20"))
    d["timeout"]    = ask("Timeout",       d.get("timeout", "2.0"))
    d["delay"]      = ask("Delay",         d.get("delay", "0.0"))
    d["dns_server"] = ask("DNS Server",    d.get("dns_server", "8.8.8.8"))
    d["output_dir"] = ask("Output Dir",    d.get("output_dir", str(Path.home())))
    d["verbose"]    = ask("Verbose [true/false]", d.get("verbose", "false"))

    save_config(cfg)
    ok(f"Saved to {CONFIG_PATH}")
