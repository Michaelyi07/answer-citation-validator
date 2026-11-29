# -*- coding: utf-8 -*-
"""AC-mapped tests for the citation validator."""
from __future__ import annotations

import pytest

from src.tokenize import overlap
from src.validator import validate
from tests.fixtures import (
    ARCHIVED_POINT, BAD_NUMBER_POINT, BAD_REF_POINT, EVIDENCE, GOOD_NUMBER_POINT,
    GOOD_POINT, INVISIBLE_POINT, LOW_OVERLAP_POINT, THRESHOLD, UNCITED_NUMBER_POINT,
)


def reasons(report):
    return [(p.index, p.reason) for p in report.points if not p.kept]


# AC1: a point citing a nonexistent [n] is deleted; valid [2] twin passes.
def test_ac1_invalid_reference_deleted():
    r = validate([BAD_REF_POINT], EVIDENCE, threshold=THRESHOLD)
    assert r.deleted_count == 1 and reasons(r) == [(0, "invalid_reference")]
    twin = validate(["会员权益包括场地预约 [2]"], EVIDENCE, threshold=THRESHOLD)
    assert twin.passed_count == 1


# AC2: number absent from source is deleted; verbatim numbers pass; date/amount variants.
def test_ac2_fabricated_number_deleted():
    r = validate([BAD_NUMBER_POINT], EVIDENCE, threshold=THRESHOLD)
    assert reasons(r) == [(0, "number_fabricated")]
    assert "15 日" not in EVIDENCE[0]["text"]


@pytest.mark.parametrize("txt", [GOOD_POINT, GOOD_NUMBER_POINT])
def test_ac2_verbatim_numbers_pass(txt):
    r = validate([txt], EVIDENCE, threshold=THRESHOLD)
    assert r.passed_count == 1, f"{txt} -> {reasons(r)}"


def test_ac2_number_only_in_uncited_slice_still_deleted():
    r = validate([UNCITED_NUMBER_POINT], EVIDENCE, threshold=THRESHOLD)
    assert reasons(r) == [(0, "number_fabricated")], "number in uncited slice must not count"


# AC3: visibility + overlap have their own fixtures, boundaries 0.19/0.21.
def test_ac3_visibility_deleted():
    r = validate([INVISIBLE_POINT], EVIDENCE, threshold=THRESHOLD)
    assert reasons(r) == [(0, "not_visible")]
    r2 = validate([ARCHIVED_POINT], EVIDENCE, threshold=THRESHOLD)
    assert reasons(r2) == [(0, "not_visible")]


def test_ac3_low_overlap_deleted():
    r = validate([LOW_OVERLAP_POINT], EVIDENCE, threshold=THRESHOLD)
    assert reasons(r) == [(0, "low_overlap")]


def test_ac3_overlap_boundaries():
    """Threshold is REAL: overlap exactly 0.2 passes at 0.19, deletes at 0.21.

    Point has 5 jieba tokens, cited slice shares exactly 1 -> 0.2. Both-ways
    assertion proves the threshold is enforced, not a constant (SOP 5b)."""
    from tests.fixtures import BOUNDARY_EVIDENCE, BOUNDARY_POINT
    assert abs(overlap("甲 乙 丙 丁 戊", "甲 X") - 0.2) < 1e-9  # formula: 1/5

    below = validate([BOUNDARY_POINT], BOUNDARY_EVIDENCE, threshold=0.19)
    above = validate([BOUNDARY_POINT], BOUNDARY_EVIDENCE, threshold=0.21)
    assert below.passed_count == 1, f"0.2 >= 0.19 must pass, got {reasons(below)}"
    assert above.deleted_count == 1 and reasons(above) == [(0, "low_overlap")], \
        f"0.2 < 0.21 must delete with low_overlap, got {reasons(above)}"


# AC4: all points deleted -> refused; one survivor -> not refused.
def test_all_points_deleted_returns_refusal():
    r = validate([BAD_REF_POINT, BAD_NUMBER_POINT], EVIDENCE, threshold=THRESHOLD)
    assert r.refused is True and r.passed_count == 0
    r2 = validate([BAD_REF_POINT, GOOD_POINT], EVIDENCE, threshold=THRESHOLD)
    assert r2.refused is False and r2.passed_count == 1


# AC5(order): report fields fully written to Q&A log (one row per run).
def test_report_written_to_log_completely():
    captured = []
    r = validate([BAD_REF_POINT, GOOD_POINT], EVIDENCE, threshold=THRESHOLD,
                 log_writer=captured.append)
    assert len(captured) == 1
    row = captured[0]
    for k in ("passed_count", "deleted_count", "refused", "threshold", "per_point"):
        assert k in row
    assert row["passed_count"] == r.passed_count
    assert row["deleted_count"] == r.deleted_count
    assert row["refused"] == r.refused
    assert row["per_point"] == [
        {"index": p.index, "text": p.text, "kept": p.kept, "reason": p.reason, "detail": p.detail}
        for p in r.points
    ]
