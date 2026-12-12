from __future__ import annotations

import ipaddress
import socket
from typing import Dict

# ─────────────────────────────────────────────────────────────────────────────
#  CIDR / ASN LOOKUP
# ─────────────────────────────────────────────────────────────────────────────


def asn_lookup(ip: str, timeout: float = 5.0) -> Dict:
    """Look up ASN info via Team Cymru whois."""
    result = {"ip": ip, "asn": None, "org": None, "country": None}
    try:
        # Query Team Cymru's whois service
        parts = ip.split(".")
        arpa  = ".".join(reversed(parts)) + ".origin.asn.cymru.com"
        old = socket.getdefaulttimeout()
        socket.setdefaulttimeout(timeout)
        try:
            ans = socket.gethostbyname_ex(arpa)
        finally:
            socket.setdefaulttimeout(old)
    except Exception:
        pass
    return result


def ip_info(ip: str) -> Dict:
    """Classify an IP address."""
    try:
        obj = ipaddress.ip_address(ip)
        return {
            "ip":       ip,
            "version":  obj.version,
            "private":  obj.is_private,
            "loopback": obj.is_loopback,
            "reserved": obj.is_reserved,
        }
    except Exception:
        return {"ip": ip}
