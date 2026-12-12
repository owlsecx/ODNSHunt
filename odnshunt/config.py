from __future__ import annotations

import configparser
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG FILE
# ─────────────────────────────────────────────────────────────────────────────

CONFIG_PATH = Path.home() / ".odnshunt.conf"

DEFAULT_CONFIG = {
    "threads":     "20",
    "timeout":     "2.0",
    "delay":       "0.0",
    "dns_server":  "8.8.8.8",
    "dns_port":    "53",
    "retries":     "2",
    "output_dir":  str(Path.home() / "odnshunt_results"),
    "verbose":     "false",
}


def load_config() -> configparser.ConfigParser:
    cfg = configparser.ConfigParser()
    cfg["defaults"] = DEFAULT_CONFIG
    if CONFIG_PATH.exists():
        cfg.read(CONFIG_PATH)
    return cfg


def save_config(cfg: configparser.ConfigParser):
    with open(CONFIG_PATH, "w") as f:
        cfg.write(f)
