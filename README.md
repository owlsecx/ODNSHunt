<h1 align="center">🦉 ODNSHunt</h1>

<p align="center"><b>Fast DNS Subdomain Enumerator</b><br/>
Brute-force · wildcard filter · CT logs · AXFR · email-security TXT · takeover checks</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000" alt="Category ORecon"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Deps-stdlib%20only-0a0a0a?style=flat-square&labelColor=b30000" alt="Deps stdlib only"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ODNSHunt/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Enumerate only domains you own or are explicitly permitted to assess. Unauthorised use is illegal.

---

## 📌 Overview

> 🔓 **ODNSHunt is fully open source.** The complete source code is published in this
> repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

ODNSHunt is a fast, multi-threaded DNS subdomain enumerator built entirely on a
hand-rolled raw DNS resolver (no `dnspython`). It brute-forces subdomains from a
built-in 500-entry wordlist or your own, resolves A/AAAA/MX/NS/TXT/CNAME/SOA/PTR
records, detects and smart-filters wildcard DNS, attempts AXFR zone transfers,
harvests Certificate Transparency logs (crt.sh), audits SPF/DMARC/DKIM TXT
records with a grade, flags CNAME-based subdomain-takeover candidates, and
exports JSON/CSV/TXT/HTML — with a live progress bar, session history and a
persistent config.

---

## 💭 Why I built this

Subdomain discovery is the backbone of recon, and I wanted one dependency-free
tool that did the whole first pass: a real DNS resolver I control, wildcard
handling that doesn't drown the results, CT-log harvesting folded straight into
the brute-force wordlist, and the mail-auth and takeover checks I always run
next — all offline-capable and exporting clean reports. That's ODNSHunt.

---

## ✨ Features

- **Raw DNS resolver** (stdlib sockets) — A / AAAA / MX / NS / TXT / CNAME / SOA / PTR, UDP with TCP fallback
- **Multi-threaded brute-force** with a built-in 500-entry wordlist (SecLists-compatible) and a live progress bar + ETA
- **Wildcard DNS detection** with smart filtering (pure matches skipped, partials flagged `[WC]`)
- **Certificate Transparency** harvesting (crt.sh), merged into the scan wordlist
- **AXFR zone-transfer** attempt, recursive sub-subdomain discovery, custom resolver/port
- **Email-security audit** — SPF / DMARC / DKIM selectors, scored and graded
- **Subdomain-takeover** CNAME fingerprinting (28 providers, no HTTP probes)
- **IP intelligence** — reverse DNS / PTR / classification
- **Exports** — JSON / CSV / TXT / HTML, plus session history and `~/.odnshunt.conf`
- Interactive menu **+** non-interactive CLI (`--no-menu`)

---

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: no Python needed
- From source: Python 3.8+ (standard library only)

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `ODNSHunt` from the
[v1.0 release](https://github.com/owlsecx/ODNSHunt/releases/tag/v1.0):

```bash
chmod +x ODNSHunt
./ODNSHunt --help
```

**From source:**

```bash
git clone https://github.com/owlsecx/ODNSHunt.git
cd ODNSHunt
python3 -m odnshunt --help        # run in place
pip install .                  # or install the `ODNSHunt` command
```

---

## 🚀 Usage

```bash
ODNSHunt                                             # interactive menu
ODNSHunt -t example.com --no-menu                    # quick scan, then exit
ODNSHunt -t example.com --deep --ct --no-menu        # deep + CT logs
ODNSHunt -t example.com -w subs.txt --threads 50 --no-menu
ODNSHunt -t example.com --no-menu --output out.json  # save JSON
ODNSHunt -t example.com --server 1.1.1.1 --delay 0.2 --no-menu
ODNSHunt --version            # print version and exit
```

`--help` lists every option.

---

## 🗂️ Project layout

A Python package (`odnshunt/`):

```
LICENSE
README.md
pyproject.toml
.gitignore
ODNSHunt.desktop
odnshunt/
odnshunt/__init__.py
odnshunt/__main__.py
odnshunt/banner.py
odnshunt/colour_design_system.py
odnshunt/config.py
odnshunt/ct_harvest.py
odnshunt/dns_resolver.py
odnshunt/email_security.py
odnshunt/entry_point.py
odnshunt/export.py
odnshunt/help_text.py
odnshunt/input_helpers.py
odnshunt/interactive_lookup.py
odnshunt/interactive_manage.py
odnshunt/interactive_scans.py
odnshunt/ip_utils.py
odnshunt/logging_setup.py
odnshunt/main_menu.py
odnshunt/progress.py
odnshunt/scan_config.py
odnshunt/scanner.py
odnshunt/session_state.py
odnshunt/summary.py
odnshunt/takeover.py
odnshunt/ui_helpers.py
odnshunt/wordlist.py
```

---

## 🔍 Transparency

ODNSHunt is fully open source: the complete code is in this repository, so you can read
exactly what it does. **No telemetry, no analytics, no licence check-in.** It uses only the Python standard library.
Verify it yourself — read the source.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ODNSHunt/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
