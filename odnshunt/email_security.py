from __future__ import annotations

from typing import Any, Dict

from .dns_resolver import resolve_txt

# ─────────────────────────────────────────────────────────────────────────────
#  EMAIL SECURITY TXT ANALYZER  (NEW v1.1) — SPF / DMARC / DKIM hints
# ─────────────────────────────────────────────────────────────────────────────


def analyze_email_security(domain: str, server: str = "8.8.8.8",
                           timeout: float = 2.0) -> Dict[str, Any]:
    """
    Analyze SPF / DMARC / DKIM selector TXT records for a domain.
    Only queries DNS for the caller-supplied domain.
    """
    report: Dict[str, Any] = {
        "domain": domain,
        "spf": None, "dmarc": None, "dkim_selectors": {},
        "issues": [], "score": 0, "grade": "F",
    }
    txts = resolve_txt(domain, server, timeout)
    spf = next((t for t in txts if t.lower().startswith("v=spf1")), None)
    report["spf"] = spf
    if not spf:
        report["issues"].append("No SPF record (TXT v=spf1) — spoofing risk")
    else:
        report["score"] += 30
        if " -all" in spf or spf.rstrip().endswith("-all"):
            report["score"] += 15
        elif " ~all" in spf:
            report["score"] += 8
            report["issues"].append("SPF uses ~all (softfail) — prefer -all")
        elif " ?all" in spf or " +all" in spf:
            report["issues"].append("SPF ?all/+all is weak / dangerous")
        if spf.count("include:") > 10:
            report["issues"].append("SPF has many include: mechanisms (lookup limit risk)")

    dmarc_txts = resolve_txt(f"_dmarc.{domain}", server, timeout)
    dmarc = next((t for t in dmarc_txts
                  if "v=DMARC1" in t.upper() or t.upper().startswith("V=DMARC1")), None)
    report["dmarc"] = dmarc
    if not dmarc:
        report["issues"].append("No DMARC record at _dmarc.<domain>")
    else:
        report["score"] += 30
        pol = ""
        for part in dmarc.replace(" ", "").split(";"):
            if part.lower().startswith("p="):
                pol = part.split("=", 1)[1].lower()
        if pol in ("reject", "quarantine"):
            report["score"] += 15
        elif pol == "none":
            report["issues"].append("DMARC policy p=none — monitoring only")
        if "rua=" not in dmarc.lower():
            report["issues"].append("DMARC missing rua= aggregate reporting URI")

    for sel in ("default", "google", "selector1", "selector2", "k1", "mail", "dkim"):
        try:
            vals = resolve_txt(f"{sel}._domainkey.{domain}", server, timeout)
        except Exception:
            vals = []
        hit = next((t for t in vals if "v=DKIM1" in t.upper() or "p=" in t), None)
        if hit:
            report["dkim_selectors"][sel] = hit[:160]
    if report["dkim_selectors"]:
        report["score"] += 10
    else:
        report["issues"].append(
            "No common DKIM selectors found (may still exist under custom names)"
        )

    report["score"] = min(100, report["score"])
    s = report["score"]
    report["grade"] = (
        "A" if s >= 85 else "B" if s >= 70 else "C" if s >= 50 else "D" if s >= 30 else "F"
    )
    return report
