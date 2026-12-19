from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import List, Set

from .ui_helpers import dbg

# ─────────────────────────────────────────────────────────────────────────────
#  CERTIFICATE TRANSPARENCY LOG HARVESTING
# ─────────────────────────────────────────────────────────────────────────────


def ct_harvest(domain: str, timeout: float = 10.0) -> List[str]:
    """
    Fetch subdomains from crt.sh Certificate Transparency logs.
    Returns a list of unique subdomain strings.
    """
    url = f"https://crt.sh/?q=%.{urllib.parse.quote(domain)}&output=json"
    # crt.sh is a data source, not a scan target: verify its TLS certificate.
    ctx = ssl.create_default_context()

    subs: Set[str] = set()
    try:
        req  = urllib.request.Request(url, headers={"User-Agent": "ODNSHunt/1.0"})
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            for entry in data:
                names = entry.get("name_value", "")
                for name in names.splitlines():
                    name = name.strip().lower().lstrip("*.")
                    if name.endswith(f".{domain}") or name == domain:
                        sub = name[: name.rfind(f".{domain}")]
                        if sub and "." not in sub:
                            subs.add(sub)
                        elif sub:
                            # nested sub
                            subs.add(sub)
    except Exception as e:
        dbg(f"CT harvest error: {e}")

    return sorted(subs)
