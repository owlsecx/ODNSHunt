from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List, Optional

# ─────────────────────────────────────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────


class Session:
    """Holds all runtime scan data."""

    def __init__(self):
        self.target:      str       = ""
        self.results:     List[Dict] = []
        self.scanned:     bool       = False
        self.wildcard_ips: Optional[List[str]] = None
        self.ns_records:  List[str]  = []
        self.mx_records:  List[str]  = []
        self.soa:         Optional[str] = None
        self.ct_subs:     List[str]  = []
        self.axfr_result: List[str]  = []
        self.history:     List[Dict] = []

    def archive(self):
        """Save current scan to history."""
        if self.scanned and self.target:
            self.history.append({
                "target":  self.target,
                "found":   len(self.results),
                "time":    datetime.now(timezone.utc).isoformat(),
                "results": self.results[:],
            })
            if len(self.history) > 20:
                self.history.pop(0)


_session = Session()
