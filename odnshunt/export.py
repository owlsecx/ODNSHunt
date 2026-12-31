from __future__ import annotations

import csv
import io
import json
import os
import tempfile
from contextlib import suppress
from datetime import datetime, timezone
from typing import Dict, List

# ─────────────────────────────────────────────────────────────────────────────
#  EXPORT
# ─────────────────────────────────────────────────────────────────────────────

TOOL_META = {
    "tool":      "ODNSHunt",
    "version":   "1.1",
    "developer": "khaled.s.haddad",
    "website":   "owlsec.org",
}


def _atomic_write(path: str, text: str):
    """Write file atomically to prevent partial writes."""
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".odnshunt_tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except Exception:
        with suppress(Exception):
            os.remove(tmp)
        raise


def export_json(results: List[Dict], target: str, path: str,
                extra_meta: Dict = None):
    payload = {
        **TOOL_META,
        "generated":   datetime.now(timezone.utc).isoformat(),
        "target":      target,
        "total_found": len(results),
        "real_hits":   sum(1 for r in results if not r.get("wildcard")),
        "wc_hits":     sum(1 for r in results if r.get("wildcard")),
        "unique_ips":  list({ip for r in results for ip in r.get("ips", [])}),
    }
    if extra_meta:
        payload.update(extra_meta)
    payload["results"] = results
    _atomic_write(path, json.dumps(payload, indent=2, ensure_ascii=False))


def export_csv(results: List[Dict], path: str):
    buf = io.StringIO()
    w   = csv.writer(buf)
    w.writerow(["Subdomain", "Hostname", "A_Records", "AAAA_Records",
                "CNAME", "Wildcard", "Timestamp"])
    for r in results:
        recs = r.get("records", {})
        w.writerow([
            r.get("subdomain", ""),
            r.get("hostname", ""),
            ";".join(recs.get("A", r.get("ips", []))),
            ";".join(recs.get("AAAA", [])),
            ";".join(recs.get("CNAME", [])),
            "yes" if r.get("wildcard") else "no",
            r.get("timestamp", ""),
        ])
    _atomic_write(path, buf.getvalue())


def export_txt(results: List[Dict], target: str, path: str):
    ts = datetime.now(timezone.utc).isoformat()
    lines = [
        "=" * 60,
        "  ODNSHunt — DNS Enumeration Report",
        f"  Target   : {target}",
        f"  Date     : {ts}",
        f"  Tool     : owlsec.org / khaled.s.haddad  v1.0",
        f"  Found    : {len(results)} subdomains",
        "=" * 60, "",
    ]
    for r in sorted(results, key=lambda x: x.get("subdomain", "")):
        lines += [
            f"  Subdomain : {r.get('subdomain', '')}",
            f"  Hostname  : {r.get('hostname', '')}",
            f"  A Records : {', '.join(r.get('ips', []))}",
        ]
        recs = r.get("records", {})
        if recs.get("AAAA"):
            lines.append(f"  AAAA      : {', '.join(recs['AAAA'])}")
        if recs.get("CNAME"):
            lines.append(f"  CNAME     : {', '.join(recs['CNAME'])}")
        if r.get("wildcard"):
            lines.append("  WARNING   : Wildcard match — verify manually")
        lines.append("  " + "─" * 40)
    _atomic_write(path, "\n".join(lines))


def export_html(results: List[Dict], target: str, path: str):
    """Export a self-contained HTML report."""
    ts    = datetime.now(timezone.utc).isoformat()
    real  = [r for r in results if not r.get("wildcard")]
    wc    = [r for r in results if r.get("wildcard")]
    ips   = {ip for r in results for ip in r.get("ips", [])}

    rows  = ""
    for r in sorted(results, key=lambda x: x.get("subdomain", "")):
        recs = r.get("records", {})
        wc_badge = ('<span style="color:#f59e0b;font-size:11px">⚠ WC</span>'
                    if r.get("wildcard") else "")
        a_ips = ", ".join(r.get("ips", []))
        aaaa  = ", ".join(recs.get("AAAA", []))
        cname = ", ".join(recs.get("CNAME", []))
        rows += (
            f"<tr>"
            f"<td>{r.get('subdomain','')}</td>"
            f"<td>{r.get('hostname','')}</td>"
            f"<td>{a_ips}</td>"
            f"<td>{aaaa}</td>"
            f"<td>{cname}</td>"
            f"<td>{wc_badge}</td>"
            f"</tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>ODNSHunt Report — {target}</title>
<style>
  body {{font-family:monospace;background:#0f172a;color:#e2e8f0;margin:0;padding:20px}}
  h1   {{color:#22d3ee;border-bottom:1px solid #334155;padding-bottom:8px}}
  .meta {{color:#94a3b8;font-size:13px;margin-bottom:20px}}
  .stat {{display:inline-block;background:#1e293b;border:1px solid #334155;
          border-radius:8px;padding:10px 20px;margin:4px;text-align:center}}
  .stat .n {{font-size:28px;font-weight:bold;color:#22d3ee}}
  .stat .l {{font-size:12px;color:#64748b}}
  table {{width:100%;border-collapse:collapse;margin-top:20px}}
  th    {{background:#1e293b;color:#22d3ee;padding:8px;text-align:left;
          border-bottom:2px solid #334155}}
  td    {{padding:7px 8px;border-bottom:1px solid #1e293b;font-size:13px}}
  tr:hover td {{background:#1e293b}}
  .foot {{color:#475569;font-size:12px;margin-top:20px;text-align:center}}
</style>
</head>
<body>
<h1>🦉 ODNSHunt — DNS Enumeration Report</h1>
<div class="meta">
  Target: <b>{target}</b> &nbsp;|&nbsp;
  Generated: {ts} &nbsp;|&nbsp;
  Tool: ODNSHunt v1.0 — owlsec.org
</div>
<div>
  <div class="stat"><div class="n">{len(results)}</div><div class="l">Total Found</div></div>
  <div class="stat"><div class="n">{len(real)}</div><div class="l">Real Hits</div></div>
  <div class="stat"><div class="n">{len(wc)}</div><div class="l">Wildcard [WC]</div></div>
  <div class="stat"><div class="n">{len(ips)}</div><div class="l">Unique IPs</div></div>
</div>
<table>
<thead>
  <tr><th>Subdomain</th><th>Hostname</th><th>A Records</th>
      <th>AAAA</th><th>CNAME</th><th>Flag</th></tr>
</thead>
<tbody>
{rows}
</tbody>
</table>
<div class="foot">ODNSHunt v1.0 — khaled.s.haddad — owlsec.org</div>
</body>
</html>"""
    _atomic_write(path, html)
