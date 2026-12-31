from __future__ import annotations

import logging
import sys

# ─────────────────────────────────────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────────────────────────────────────

_logger = logging.getLogger("ODNSHunt")
_logger.setLevel(logging.DEBUG)
_log_handler = logging.StreamHandler(sys.stderr)
_log_handler.setLevel(logging.WARNING)
_logger.addHandler(_log_handler)
