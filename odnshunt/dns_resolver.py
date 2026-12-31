from __future__ import annotations

import random
import socket
import struct
import time
from typing import Dict, List, Optional, Tuple

# ─────────────────────────────────────────────────────────────────────────────
#  DNS RAW RESOLVER (no dnspython dependency)
# ─────────────────────────────────────────────────────────────────────────────

# DNS record type constants
DNS_TYPES = {
    "A":     1,
    "NS":    2,
    "CNAME": 5,
    "SOA":   6,
    "MX":    15,
    "TXT":   16,
    "AAAA":  28,
    "SRV":   33,
    "CAA":   257,
    "ANY":   255,
}

DNS_TYPE_NAMES = {v: k for k, v in DNS_TYPES.items()}


class DNSQueryError(Exception):
    pass


def _dns_name_encode(name: str) -> bytes:
    """Encode a domain name into DNS wire format."""
    encoded = b""
    for label in name.rstrip(".").split("."):
        lbl = label.encode("ascii")
        encoded += bytes([len(lbl)]) + lbl
    return encoded + b"\x00"


def _dns_name_decode(data: bytes, offset: int) -> Tuple[str, int]:
    """Decode a DNS name from wire format, handling compression."""
    labels = []
    visited = set()
    while True:
        if offset >= len(data):
            raise DNSQueryError("truncated name")
        length = data[offset]
        if length == 0:
            offset += 1
            break
        # Compression pointer
        if (length & 0xC0) == 0xC0:
            if offset + 1 >= len(data):
                raise DNSQueryError("truncated pointer")
            ptr = ((length & 0x3F) << 8) | data[offset + 1]
            if ptr in visited:
                raise DNSQueryError("pointer loop")
            visited.add(ptr)
            offset += 2
            label, _ = _dns_name_decode(data, ptr)
            labels.append(label)
            break
        offset += 1
        labels.append(data[offset:offset + length].decode("ascii", errors="replace"))
        offset += length
    return ".".join(labels), offset


def _build_dns_query(name: str, qtype: int, qid: int = None) -> bytes:
    """Build a raw DNS query packet."""
    if qid is None:
        qid = random.randint(0, 65535)
    flags  = 0x0100  # Standard query, recursion desired
    header = struct.pack("!HHHHHH", qid, flags, 1, 0, 0, 0)
    question = _dns_name_encode(name) + struct.pack("!HH", qtype, 1)  # IN class
    return header, qid, header + question


def _parse_dns_response(data: bytes, expected_id: int) -> Dict:
    """Parse a raw DNS response packet."""
    if len(data) < 12:
        raise DNSQueryError("response too short")

    qid, flags, qdcount, ancount, nscount, arcount = struct.unpack("!HHHHHH", data[:12])

    if qid != expected_id:
        raise DNSQueryError(f"ID mismatch: got {qid}, expected {expected_id}")

    rcode = flags & 0x000F
    if rcode == 3:
        return {"rcode": rcode, "answers": [], "nxdomain": True}
    if rcode != 0:
        return {"rcode": rcode, "answers": [], "error": f"RCODE={rcode}"}

    offset = 12
    # Skip question section
    for _ in range(qdcount):
        _, offset = _dns_name_decode(data, offset)
        offset += 4  # qtype + qclass

    answers = []
    for _ in range(ancount):
        name, offset = _dns_name_decode(data, offset)
        if offset + 10 > len(data):
            break
        rtype, rclass, ttl, rdlength = struct.unpack("!HHIH", data[offset:offset+10])
        offset += 10
        rdata = data[offset:offset + rdlength]
        offset += rdlength

        record = {
            "name":  name,
            "type":  DNS_TYPE_NAMES.get(rtype, str(rtype)),
            "ttl":   ttl,
            "rdata": rdata,
        }

        # Parse common record types
        try:
            if rtype == DNS_TYPES["A"] and rdlength == 4:
                record["value"] = socket.inet_ntoa(rdata)

            elif rtype == DNS_TYPES["AAAA"] and rdlength == 16:
                record["value"] = socket.inet_ntop(socket.AF_INET6, rdata)

            elif rtype in (DNS_TYPES["NS"], DNS_TYPES["CNAME"]):
                name_val, _ = _dns_name_decode(data, offset - rdlength)
                record["value"] = name_val

            elif rtype == DNS_TYPES["MX"]:
                pref = struct.unpack("!H", rdata[:2])[0]
                exch, _ = _dns_name_decode(data, offset - rdlength + 2)
                record["value"] = f"{pref} {exch}"
                record["priority"] = pref
                record["exchange"] = exch

            elif rtype == DNS_TYPES["TXT"]:
                parts = []
                pos = 0
                while pos < len(rdata):
                    slen = rdata[pos]
                    pos += 1
                    parts.append(rdata[pos:pos+slen].decode("utf-8", errors="replace"))
                    pos += slen
                record["value"] = " ".join(parts)

            elif rtype == DNS_TYPES["SOA"]:
                mname, pos = _dns_name_decode(data, offset - rdlength)
                rname, pos = _dns_name_decode(data, pos)
                if pos + 20 <= len(data):
                    serial, refresh, retry, expire, minimum = struct.unpack(
                        "!IIIII", data[pos:pos+20])
                    record["value"] = (f"mname={mname} rname={rname} "
                                       f"serial={serial}")
                else:
                    record["value"] = f"mname={mname} rname={rname}"

        except Exception as e:
            record["parse_error"] = str(e)

        answers.append(record)

    return {"rcode": 0, "answers": answers, "ancount": ancount}


def dns_query(
    name:    str,
    qtype:   str  = "A",
    server:  str  = "8.8.8.8",
    port:    int  = 53,
    timeout: float = 2.0,
    retries: int   = 2,
    use_tcp: bool  = False,
) -> Dict:
    """
    Send a raw DNS query over UDP (with TCP fallback on truncation).
    Returns parsed response dict or raises DNSQueryError.
    """
    rtype = DNS_TYPES.get(qtype.upper())
    if rtype is None:
        raise DNSQueryError(f"Unknown record type: {qtype}")

    qid = random.randint(0, 65535)
    _, _, packet = _build_dns_query(name, rtype, qid)

    last_exc = None
    for attempt in range(retries + 1):
        try:
            if use_tcp:
                # DNS over TCP: 2-byte length prefix
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(timeout)
                    s.connect((server, port))
                    msg = struct.pack("!H", len(packet)) + packet
                    s.sendall(msg)
                    resp_len = struct.unpack("!H", s.recv(2))[0]
                    data = b""
                    while len(data) < resp_len:
                        chunk = s.recv(resp_len - len(data))
                        if not chunk:
                            break
                        data += chunk
            else:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                    s.settimeout(timeout)
                    s.sendto(packet, (server, port))
                    data, _ = s.recvfrom(4096)

            result = _parse_dns_response(data, qid)

            # If truncated, retry with TCP
            if not use_tcp and (struct.unpack("!H", data[2:4])[0] & 0x0200):
                return dns_query(name, qtype, server, port, timeout,
                                 retries, use_tcp=True)

            return result

        except (socket.timeout, socket.error) as e:
            last_exc = e
            if attempt < retries:
                time.sleep(0.1 * (attempt + 1))

    raise DNSQueryError(f"Query failed after {retries+1} attempts: {last_exc}")


def resolve_a(hostname: str, server: str = "8.8.8.8",
              timeout: float = 2.0) -> List[str]:
    try:
        r = dns_query(hostname, "A", server=server, timeout=timeout)
        return [ans["value"] for ans in r.get("answers", [])
                if ans.get("type") == "A" and "value" in ans]
    except Exception:
        return []


def resolve_aaaa(hostname: str, server: str = "8.8.8.8",
                 timeout: float = 2.0) -> List[str]:
    try:
        r = dns_query(hostname, "AAAA", server=server, timeout=timeout)
        return [ans["value"] for ans in r.get("answers", [])
                if ans.get("type") == "AAAA" and "value" in ans]
    except Exception:
        return []


def resolve_mx(domain: str, server: str = "8.8.8.8",
               timeout: float = 2.0) -> List[str]:
    try:
        r = dns_query(domain, "MX", server=server, timeout=timeout)
        return sorted(
            [ans["value"] for ans in r.get("answers", [])
             if ans.get("type") == "MX" and "value" in ans]
        )
    except Exception:
        return []


def resolve_ns(domain: str, server: str = "8.8.8.8",
               timeout: float = 2.0) -> List[str]:
    try:
        r = dns_query(domain, "NS", server=server, timeout=timeout)
        return [ans["value"] for ans in r.get("answers", [])
                if ans.get("type") == "NS" and "value" in ans]
    except Exception:
        return []


def resolve_txt(domain: str, server: str = "8.8.8.8",
                timeout: float = 2.0) -> List[str]:
    try:
        r = dns_query(domain, "TXT", server=server, timeout=timeout)
        return [ans["value"] for ans in r.get("answers", [])
                if ans.get("type") == "TXT" and "value" in ans]
    except Exception:
        return []


def resolve_cname(hostname: str, server: str = "8.8.8.8",
                  timeout: float = 2.0) -> Optional[str]:
    try:
        r = dns_query(hostname, "CNAME", server=server, timeout=timeout)
        for ans in r.get("answers", []):
            if ans.get("type") == "CNAME" and "value" in ans:
                return ans["value"]
        return None
    except Exception:
        return None


def resolve_soa(domain: str, server: str = "8.8.8.8",
                timeout: float = 2.0) -> Optional[str]:
    try:
        r = dns_query(domain, "SOA", server=server, timeout=timeout)
        for ans in r.get("answers", []):
            if ans.get("type") == "SOA" and "value" in ans:
                return ans["value"]
        return None
    except Exception:
        return None


def resolve_ptr(ip: str, server: str = "8.8.8.8",
                timeout: float = 2.0) -> Optional[str]:
    """Reverse DNS lookup (PTR record) via raw DNS then gethostbyaddr fallback."""
    try:
        # IPv4 PTR
        if ":" not in ip:
            parts = ip.split(".")
            if len(parts) == 4:
                arpa = ".".join(reversed(parts)) + ".in-addr.arpa"
                try:
                    r = dns_query(arpa, "PTR", server=server, timeout=timeout)
                    for ans in r.get("answers", []):
                        if ans.get("type") == "PTR" and ans.get("value"):
                            return ans["value"].rstrip(".")
                except Exception:
                    pass
        old = socket.getdefaulttimeout()
        socket.setdefaulttimeout(timeout)
        try:
            return socket.gethostbyaddr(ip)[0]
        finally:
            socket.setdefaulttimeout(old)
    except Exception:
        return None


def resolve_all(hostname: str, server: str = "8.8.8.8",
                timeout: float = 2.0) -> Dict:
    """Resolve all supported record types for a hostname."""
    a    = resolve_a(hostname, server, timeout)
    aaaa = resolve_aaaa(hostname, server, timeout)
    cname = resolve_cname(hostname, server, timeout)
    ptrs = [resolve_ptr(ip, server, timeout) for ip in a[:2]] if a else []
    return {
        "A":     a,
        "AAAA":  aaaa,
        "CNAME": [cname] if cname else [],
        "PTR":   [p for p in ptrs if p],
    }


def check_wildcard(domain: str, server: str = "8.8.8.8",
                   timeout: float = 2.0) -> Optional[List[str]]:
    """Return wildcard IPs if wildcard DNS is active, else None."""
    probe = f"__nxdomain_{random.randint(100000, 999999)}__.{domain}"
    ips   = resolve_a(probe, server, timeout)
    return ips if ips else None


def try_zone_transfer(domain: str, ns_list: List[str],
                      timeout: float = 5.0) -> List[str]:
    """Attempt AXFR zone transfer against each nameserver."""
    found = []
    for ns in ns_list:
        ns_ips = resolve_a(ns, timeout=timeout)
        for ns_ip in ns_ips:
            try:
                # Build AXFR query
                qid = random.randint(0, 65535)
                _, _, packet = _build_dns_query(domain, DNS_TYPES["NS"], qid)
                # Replace qtype with AXFR (252)
                packet = packet[:12] + _dns_name_encode(domain) + struct.pack("!HH", 252, 1)
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(timeout)
                    s.connect((ns_ip, 53))
                    msg = struct.pack("!H", len(packet)) + packet
                    s.sendall(msg)
                    raw = s.recv(65535)
                    if len(raw) > 100:
                        found.append(f"AXFR possible on {ns} ({ns_ip})")
            except Exception:
                pass
    return found
