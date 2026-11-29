# -*- coding: utf-8 -*-
"""Verbatim number / date / amount verification (order brief verbatim).

要点里出现的数字、日期、金额必须在被引切片原文中逐字出现，否则视为编造。
Regex covers: integers, decimals, dates (YYYY-MM-DD, YYYY/MM/DD, YYYY年M月D日),
thousand-separated amounts, percentages and currency-prefixed figures.
"""
from __future__ import annotations

import re

_TOKEN_RE = re.compile(
    r"(?:\d[\d,]*(?:\.\d+)?\s*%)"          # percentage e.g. 12.5%
    r"|(?:\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)"  # date
    r"|(?:\d[\d,]*(?:\.\d+)?(?:元|万元|亿元)?)"  # amount / number
)


def extract_tokens(text: str) -> list[str]:
    return [m.group(0) for m in _TOKEN_RE.finditer(text or "")]


def all_verbatim(point_text: str, cited_text: str) -> tuple[bool, list[str]]:
    """Every number token in the point must appear verbatim in the cited slice."""
    missing = [t for t in extract_tokens(point_text) if t not in (cited_text or "")]
    return (not missing), missing
