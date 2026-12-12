from __future__ import annotations

from typing import List

# ─────────────────────────────────────────────────────────────────────────────
#  DNS SCANNER ENGINE
# ─────────────────────────────────────────────────────────────────────────────


class ScanConfig:
    """Scan parameters validated at construction time."""

    def __init__(
        self,
        target:      str,
        wordlist:    List[str],
        threads:     int   = 20,
        timeout:     float = 2.0,
        delay:       float = 0.0,
        rand_delay:  bool  = False,
        recursive:   bool  = False,
        deep:        bool  = False,
        verbose:     bool  = False,
        dns_server:  str   = "8.8.8.8",
        dns_port:    int   = 53,
        retries:     int   = 2,
        wildcard_smart: bool = True,
    ):
        self.target         = target.strip().lower().rstrip(".")
        self.wordlist       = [w.strip() for w in wordlist if w.strip()]
        self.threads        = max(1, min(threads, 200))
        self.timeout        = max(0.1, timeout)
        self.delay          = max(0.0, delay)
        self.rand_delay     = rand_delay
        self.recursive      = recursive
        self.deep           = deep
        self.verbose        = verbose
        self.dns_server     = dns_server
        self.dns_port       = dns_port
        self.retries        = retries
        self.wildcard_smart = wildcard_smart
