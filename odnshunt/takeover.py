from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .dns_resolver import resolve_cname

# ─────────────────────────────────────────────────────────────────────────────
#  SUBDOMAIN TAKEOVER FINGERPRINTS  (NEW v1.1)
# ─────────────────────────────────────────────────────────────────────────────

TAKEOVER_FINGERPRINTS: List[Tuple[str, str, str]] = [
    ("s3.amazonaws.com", "AWS S3", "Dangling bucket? check NXDOMAIN/NoSuchBucket"),
    ("cloudfront.net", "AWS CloudFront", "Orphaned distribution risk"),
    ("azurewebsites.net", "Azure App Service", "Dangling Azure site risk"),
    ("cloudapp.azure.com", "Azure CloudApp", "Dangling Azure cloudapp risk"),
    ("trafficmanager.net", "Azure Traffic Manager", "Dangling TM profile risk"),
    ("blob.core.windows.net", "Azure Blob", "Dangling storage account risk"),
    ("github.io", "GitHub Pages", "Claimable Pages site if repo missing"),
    ("herokuapp.com", "Heroku", "No such app takeover vector"),
    ("herokudns.com", "Heroku DNS", "No such app takeover vector"),
    ("pantheon.io", "Pantheon", "Unclaimed Pantheon site risk"),
    ("shopify.com", "Shopify", "Unclaimed Shopify store risk"),
    ("myshopify.com", "Shopify", "Unclaimed Shopify store risk"),
    ("wordpress.com", "WordPress.com", "Unclaimed WP site risk"),
    ("tumblr.com", "Tumblr", "Unclaimed Tumblr blog risk"),
    ("helpjuice.com", "Helpjuice", "Unclaimed helpdesk risk"),
    ("helpscoutdocs.com", "Help Scout", "Unclaimed docs risk"),
    ("ghost.io", "Ghost", "Unclaimed Ghost blog risk"),
    ("surge.sh", "Surge.sh", "Unclaimed Surge site risk"),
    ("bitbucket.io", "Bitbucket", "Unclaimed Bitbucket Pages risk"),
    ("gitlab.io", "GitLab Pages", "Unclaimed GitLab Pages risk"),
    ("netlify.app", "Netlify", "Unclaimed Netlify site risk"),
    ("netlify.com", "Netlify", "Unclaimed Netlify site risk"),
    ("vercel.app", "Vercel", "Unclaimed Vercel deployment risk"),
    ("now.sh", "Vercel", "Unclaimed Vercel deployment risk"),
    ("readme.io", "ReadMe", "Unclaimed docs portal risk"),
    ("zendesk.com", "Zendesk", "Unclaimed Zendesk help center risk"),
    ("statuspage.io", "Atlassian Statuspage", "Unclaimed status page risk"),
]


def detect_takeover_risk(cname: Optional[str]) -> Optional[Dict[str, str]]:
    if not cname:
        return None
    low = cname.lower().rstrip(".")
    for needle, provider, note in TAKEOVER_FINGERPRINTS:
        if needle in low:
            return {"cname": cname, "provider": provider, "note": note}
    return None


def scan_takeover_candidates(results: List[Dict], server: str = "8.8.8.8",
                             timeout: float = 2.0) -> List[Dict]:
    """Flag results whose CNAME matches known takeover fingerprints."""
    hits = []
    for r in results:
        host = r.get("hostname") or r.get("subdomain", "")
        cname = None
        recs = r.get("records") or {}
        if recs.get("CNAME"):
            cname = recs["CNAME"][0] if isinstance(recs["CNAME"], list) else recs["CNAME"]
        if not cname and host and "." in host:
            cname = resolve_cname(host, server, timeout)
        risk = detect_takeover_risk(cname)
        if risk:
            hits.append({"hostname": host, **risk, "ips": r.get("ips", [])})
    return hits
