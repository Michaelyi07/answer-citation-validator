# -*- coding: utf-8 -*-
"""jieba tokenization helpers for keyword overlap.

jieba is the tokenizer required by the brief. If unavailable, a documented
character-bigram fallback keeps the module importable offline; README names
the swap point. The verification run uses real jieba.
"""
from __future__ import annotations

import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

try:
    import jieba
    _HAS_JIEBA = True
except Exception:  # pragma: no cover - fallback only when jieba truly missing
    jieba = None
    _HAS_JIEBA = False

_PUNCT = re.compile(r"^[\s\W_]+$", re.UNICODE)


def tokens(text: str) -> set[str]:
    """Token set: jieba cut, drop whitespace/punctuation-only tokens."""
    if not text:
        return set()
    if _HAS_JIEBA:
        raw = jieba.cut(text)
    else:  # deterministic offline fallback (documented in README)
        raw = re.findall(r"[A-Za-z0-9]+|[\u4e00-\u9fff]", text)
    return {t.strip() for t in raw if t and t.strip() and not _PUNCT.match(t)}


def overlap(point_text: str, cited_text: str) -> float:
    """|point_tokens ∩ slice_tokens| / |point_tokens|; 0.0 when point empty."""
    pt = tokens(point_text)
    if not pt:
        return 0.0
    return len(pt & tokens(cited_text)) / len(pt)
