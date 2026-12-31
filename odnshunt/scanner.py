from __future__ import annotations

import queue
import random
import sys
import threading
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Set

from .colour_design_system import C, c
from .dns_resolver import check_wildcard, resolve_a, resolve_aaaa, resolve_cname
from .progress import ProgressBar, Spinner
from .scan_config import ScanConfig
from .ui_helpers import dbg, nfo, ok, warn


class DNSScanner:
    """
    Multi-threaded DNS subdomain scanner engine.

    Thread-safe, supports progress tracking, recursive discovery,
    wildcard filtering, and configurable DNS servers.
    """

    def __init__(self, cfg: ScanConfig):
        self.cfg            = cfg
        self.results:       List[Dict]          = []
        self._lock          = threading.Lock()
        self._q             = queue.Queue()
        self._seen:         Set[str]            = set()
        self.wildcard_ips:  Optional[List[str]] = None
        self._processed     = 0
        self._total_queued  = 0
        self.errors         = 0
        self._abort         = threading.Event()

    # ── internal ────────────────────────────────────────────────────────────

    def _throttle(self):
        d = self.cfg.delay
        if d <= 0:
            return
        time.sleep(random.uniform(d * 0.5, d * 2.0)
                   if self.cfg.rand_delay else d)

    def _enqueue(self, sub: str):
        with self._lock:
            if sub not in self._seen:
                self._seen.add(sub)
                self._q.put(sub)
                self._total_queued += 1

    def _worker(self, pb: Optional[ProgressBar]):
        while not self._abort.is_set():
            try:
                sub = self._q.get(timeout=3)
            except queue.Empty:
                break

            self._throttle()
            hostname = f"{sub}.{self.cfg.target}"

            try:
                ips = resolve_a(
                    hostname,
                    server=self.cfg.dns_server,
                    timeout=self.cfg.timeout,
                )
            except Exception as e:
                dbg(f"resolve error {hostname}: {e}")
                ips = []
                with self._lock:
                    self.errors += 1

            with self._lock:
                self._processed += 1
                proc = self._processed
                found = len(self.results)

            if pb:
                pb.update(proc, found)

            self._q.task_done()

            if not ips:
                continue

            # Wildcard filter
            wc_flag = False
            if self.wildcard_ips and self.cfg.wildcard_smart:
                if set(ips) == set(self.wildcard_ips):
                    # pure wildcard match — skip
                    continue
                elif set(ips) & set(self.wildcard_ips):
                    wc_flag = True   # partial overlap → flag but keep

            # Deep records
            records: Dict = {"A": ips}
            if self.cfg.deep:
                records["AAAA"]  = resolve_aaaa(hostname,
                                                self.cfg.dns_server,
                                                self.cfg.timeout)
                records["CNAME"] = ([c] if (c := resolve_cname(
                                     hostname, self.cfg.dns_server,
                                     self.cfg.timeout)) else [])

            ip_str = ", ".join(ips)
            tag    = c(" [WC]", C.YELLOW) if wc_flag else ""
            clr    = C.YELLOW if wc_flag else C.GREEN

            with self._lock:
                self.results.append({
                    "subdomain": sub,
                    "hostname":  hostname,
                    "records":   records,
                    "ips":       ips,
                    "wildcard":  wc_flag,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                })

                if not pb:
                    # live print only when no progress bar
                    print("  " + c("[✔]", clr) + "  " +
                          c(f"{hostname}", C.BOLD + C.WHITE) +
                          c(f"  →  {ip_str}", C.CYAN) + tag)

                if self.cfg.recursive:
                    for prefix in [f"api.{sub}", f"dev.{sub}",
                                   f"www.{sub}", f"m.{sub}"]:
                        self._enqueue(prefix)

    # ── public ──────────────────────────────────────────────────────────────

    def run(self, show_progress: bool = True) -> List[Dict]:
        """Run the scan and return results."""
        # Wildcard probe
        with Spinner("Probing wildcard DNS…"):
            self.wildcard_ips = check_wildcard(
                self.cfg.target, self.cfg.dns_server, self.cfg.timeout)

        if self.wildcard_ips:
            warn(f"Wildcard DNS active — IPs: {self.wildcard_ips}")
            warn("Results overlapping wildcard IPs flagged [WC]")
        else:
            ok("No wildcard DNS detected")

        # Enqueue wordlist
        for sub in self.cfg.wordlist:
            self._enqueue(sub)

        total = self._total_queued
        nfo(f"Starting {self.cfg.threads} threads for {total} subdomains…")

        pb = None
        if show_progress and sys.stdout.isatty():
            pb = ProgressBar(total, prefix="Scanning")
            pb.start()

        workers = []
        for _ in range(self.cfg.threads):
            t = threading.Thread(target=self._worker, args=(pb,), daemon=True)
            t.start()
            workers.append(t)

        for t in workers:
            t.join()

        if pb:
            pb.stop()

        # Final live output if progress bar was used
        if pb:
            for r in sorted(self.results, key=lambda x: x["subdomain"]):
                ip_str = ", ".join(r["ips"])
                clr    = C.YELLOW if r.get("wildcard") else C.GREEN
                tag    = c(" [WC]", C.YELLOW) if r.get("wildcard") else ""
                print("  " + c("[✔]", clr) + "  " +
                      c(r["hostname"], C.BOLD + C.WHITE) +
                      c(f"  →  {ip_str}", C.CYAN) + tag)

        return self.results

    def abort(self):
        self._abort.set()
