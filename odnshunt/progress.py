from __future__ import annotations

import sys
import threading
import time
from contextlib import suppress

from .colour_design_system import C, c, terminal_width

# ─────────────────────────────────────────────────────────────────────────────
#  PROGRESS BAR
# ─────────────────────────────────────────────────────────────────────────────


class ProgressBar:
    """Thread-safe live progress bar with ETA."""

    def __init__(self, total: int, prefix: str = "Progress"):
        self.total    = max(total, 1)
        self.prefix   = prefix
        self._done    = 0
        self._found   = 0
        self._lock    = threading.Lock()
        self._t0      = time.time()
        self._active  = True
        self._width   = max(terminal_width() - 50, 20)

    def update(self, done: int, found: int):
        with self._lock:
            self._done  = done
            self._found = found

    def _render(self) -> str:
        pct   = self._done / self.total
        filled = int(self._width * pct)
        bar   = "█" * filled + "░" * (self._width - filled)
        elaps = time.time() - self._t0
        eta   = ((elaps / self._done) * (self.total - self._done)
                 if self._done > 0 else 0)
        eta_s = f"{eta:.0f}s" if eta < 3600 else "—"
        return (
            f"\r  {c(self.prefix, C.CYAN)}  "
            f"{c(bar, C.BLUE)}  "
            f"{c(f'{pct*100:5.1f}%', C.WHITE)}  "
            f"{c(f'{self._done}/{self.total}', C.DIM)}  "
            f"found={c(str(self._found), C.GREEN)}  "
            f"eta={c(eta_s, C.YELLOW)}"
        )

    def start(self):
        def _loop():
            while self._active:
                with self._lock:
                    sys.stdout.write(self._render())
                    sys.stdout.flush()
                time.sleep(0.25)
            sys.stdout.write("\r" + " " * terminal_width() + "\r")
            sys.stdout.flush()

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._active = False
        with suppress(Exception):
            self._thread.join(timeout=1)


# ─────────────────────────────────────────────────────────────────────────────
#  SPINNER
# ─────────────────────────────────────────────────────────────────────────────

class Spinner:
    _chars = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

    def __init__(self, msg: str):
        self.msg    = msg
        self._stop  = threading.Event()
        self._t     = None

    def _run(self):
        i = 0
        while not self._stop.is_set():
            sys.stdout.write(
                c(f"  [{self._chars[i % len(self._chars)]}] ", C.CYAN) +
                c(self.msg, C.DIM + C.WHITE) + "\r"
            )
            sys.stdout.flush()
            time.sleep(0.1)
            i += 1
        sys.stdout.write(" " * (len(self.msg) + 14) + "\r")
        sys.stdout.flush()

    def __enter__(self):
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def __exit__(self, *_):
        self._stop.set()
        if self._t:
            self._t.join(timeout=1)
