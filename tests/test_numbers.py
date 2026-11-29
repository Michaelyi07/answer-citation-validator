# -*- coding: utf-8 -*-
"""Number/date extraction unit coverage (check 4 building block)."""
from __future__ import annotations

import pytest

from src.numbers import all_verbatim, extract_tokens


@pytest.mark.parametrize("text,expected", [
    ("服务期限 10 日", ["10"]),
    ("自 2026-03-01 起", ["2026-03-01"]),
    ("金额 1,000,000 元", ["1,000,000"]),
    ("比例 12.5%", ["12.5%"]),
])
def test_extract(text, expected):
    assert expected[0] in extract_tokens(text)


def test_all_verbatim_true_and_false():
    ok, missing = all_verbatim("10 日 2026-03-01", "服务期限为 10 日，自 2026-03-01 起")
    assert ok and missing == []
    ok2, missing2 = all_verbatim("15 日", "服务期限为 10 日")
    assert not ok2 and "15" in missing2
