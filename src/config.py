# -*- coding: utf-8 -*-
"""Config — env only (order convention). Fictional defaults, all overridable."""
from __future__ import annotations

import os

# jieba keyword-overlap threshold; point tokens are the denominator.
KB_CITE_MIN_OVERLAP = float(os.environ.get("KB_CITE_MIN_OVERLAP", "0.2"))

# Slice is usable only when its status and visibility flags satisfy these.
VALID_SLICE_STATUSES = frozenset(
    s.strip() for s in os.environ.get("VALID_SLICE_STATUSES", "active").split(",") if s.strip()
)
