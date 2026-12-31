from __future__ import annotations

import os
from typing import Any

from .colour_design_system import C, c, terminal_width
from .logging_setup import _logger

# ─────────────────────────────────────────────────────────────────────────────
#  UI HELPERS
# ─────────────────────────────────────────────────────────────────────────────


def clear(): os.system("clear")


def pause(msg="  [↩] Press Enter to continue…"):
    input(c(f"\n{msg}", C.YELLOW))


def print_header(title: str):
    w = terminal_width()
    bar = "─" * min(w, 72)
    print()
    print(c(bar, C.CYAN))
    print(c(f"  ◈  {title}", C.BOLD + C.CYAN))
    print(c(bar, C.CYAN))


def section(title: str):
    print()
    print(c(f"  ┌─ {title}", C.YELLOW + C.BOLD))


def section_end():
    print(c("  └" + "─" * 30, C.YELLOW + C.DIM))


def row(key: str, val: Any, width: int = 24, val_color: str = ""):
    vc  = val_color or C.WHITE
    pad = max(width - len(str(key)), 1)
    print("  " + c("│", C.YELLOW) + "  " +
          c(f"{key}:" + " " * pad, C.CYAN) +
          c(str(val), vc))


def ok(msg):    print("  " + c("[✔]", C.GREEN)   + "  " + c(msg, C.WHITE))
def err(msg):   print("  " + c("[✘]", C.RED)     + "  " + c(msg, C.RED))
def warn(msg):  print("  " + c("[!]", C.ORANGE)  + "  " + c(msg, C.YELLOW))
def nfo(msg):   print("  " + c("[*]", C.CYAN)    + "  " + c(msg, C.DIM + C.WHITE))
def dbg(msg):   _logger.debug(msg)
def hi(msg):    print("  " + c("[»]", C.MAGENTA) + "  " + c(msg, C.WHITE))


def ask(prompt: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    try:
        val = input(c("  [»] ", C.YELLOW) + c(f"{prompt}{hint}: ", C.WHITE)).strip()
        return val if val else default
    except (EOFError, KeyboardInterrupt):
        return default


def ask_yn(prompt: str, default: bool = False) -> bool:
    hint = "[Y/n]" if default else "[y/N]"
    val  = ask(f"{prompt} {hint}").lower()
    if val in ("y", "yes"):
        return True
    if val in ("n", "no"):
        return False
    return default


def divider(char: str = "─", color_code: str = C.DIM):
    w = terminal_width()
    print(c(char * min(w, 72), color_code))
