from __future__ import annotations

import os
import re
import sys
from typing import Any

# ─────────────────────────────────────────────────────────────────────────────
#  TERMINAL COLORS & STYLES
# ─────────────────────────────────────────────────────────────────────────────


class C:
    RED      = "\033[91m"
    GREEN    = "\033[92m"
    YELLOW   = "\033[93m"
    BLUE     = "\033[94m"
    MAGENTA  = "\033[95m"
    CYAN     = "\033[96m"
    WHITE    = "\033[97m"
    BOLD     = "\033[1m"
    DIM      = "\033[2m"
    ITALIC   = "\033[3m"
    UNDER    = "\033[4m"
    BLINK    = "\033[5m"
    RESET    = "\033[0m"
    ORANGE   = "\033[38;5;208m"
    PINK     = "\033[38;5;213m"
    TEAL     = "\033[38;5;87m"
    GOLD     = "\033[38;5;220m"
    BG_RED   = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_BLUE  = "\033[44m"

    @staticmethod
    def strip(text: str) -> str:
        """Remove ANSI codes from text."""
        ansi = re.compile(r"\033\[[0-9;]*m")
        return ansi.sub("", text)

    @staticmethod
    def supported() -> bool:
        """Detect if terminal supports colors."""
        if os.environ.get("NO_COLOR"):
            return False
        if sys.stdout.isatty():
            return True
        return False


_USE_COLOR = C.supported()


def c(text: Any, *codes: str) -> str:
    """Apply color codes to text."""
    if not _USE_COLOR:
        return str(text)
    return "".join(codes) + str(text) + C.RESET


def terminal_width() -> int:
    try:
        return os.get_terminal_size().columns
    except Exception:
        return 80
