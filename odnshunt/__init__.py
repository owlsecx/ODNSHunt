# ODNSHunt — Fast DNS Subdomain Enumerator
# A multi-threaded DNS subdomain enumerator on a hand-rolled raw DNS
# resolver (no dnspython): wordlist brute-force, A/AAAA/MX/NS/TXT/
# CNAME/SOA/PTR resolution, wildcard detection with smart filtering,
# AXFR zone-transfer attempts, Certificate Transparency harvesting
# (crt.sh), recursive discovery, SPF/DMARC/DKIM email-security audit,
# CNAME subdomain-takeover fingerprinting, IP intelligence, a live
# progress bar, session history and JSON/CSV/TXT/HTML exports.
# Standard library only.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
