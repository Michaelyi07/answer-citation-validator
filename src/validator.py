# -*- coding: utf-8 -*-
"""Answer citation validator: validate(points, evidence) -> report.

Pure post-generation gate. Four ordered checks per point:
  (1) invalid_reference  — every [n] maps to a slice in this request's evidence
  (2) not_visible        — each cited slice is visible & status valid
  (3) low_overlap        — jieba keyword overlap >= KB_CITE_MIN_OVERLAP (0.2)
  (4) number_fabricated  — every number/date/amount appears verbatim in cited slice
Deleted points carry a reason; if ALL points deleted the answer is refused.
Report (passed/deleted/per-point reasons) is written to the Q&A log.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from .config import KB_CITE_MIN_OVERLAP, VALID_SLICE_STATUSES
from .numbers import all_verbatim
from .tokenize import overlap

_CITE_RE = re.compile(r"\[(\d+)\]")


@dataclass
class Point:
    text: str
    cites: list[int] = field(default_factory=list)  # parsed [n] indexes

    @classmethod
    def parse(cls, text: str) -> "Point":
        return cls(text=text, cites=[int(x) for x in _CITE_RE.findall(text)])


@dataclass
class PointResult:
    index: int
    text: str
    kept: bool
    reason: str | None = None
    detail: str = ""


@dataclass
class ValidationReport:
    passed_count: int
    deleted_count: int
    points: list[PointResult]
    refused: bool
    threshold: float

    def to_log_row(self) -> dict[str, Any]:
        """Full report fields written to the Q&A log (AC4: no silent truncation)."""
        return {
            "passed_count": self.passed_count,
            "deleted_count": self.deleted_count,
            "refused": self.refused,
            "threshold": self.threshold,
            "per_point": [
                {"index": p.index, "text": p.text, "kept": p.kept,
                 "reason": p.reason, "detail": p.detail}
                for p in self.points
            ],
        }


def _slice_ok(slice_obj: Mapping) -> bool:
    """Visible to current user + status valid."""
    visible = slice_obj.get("visible", True)
    status = str(slice_obj.get("status", "active"))
    return bool(visible) and status in VALID_SLICE_STATUSES


def validate(
    points: list[str] | list[Point],
    evidence: list[Mapping],
    *,
    threshold: float | None = None,
    log_writer: Callable[[dict[str, Any]], None] | None = None,
) -> ValidationReport:
    """Run the four ordered checks on every point, then build + emit the report."""
    threshold = KB_CITE_MIN_OVERLAP if threshold is None else threshold
    parsed = [p if isinstance(p, Point) else Point.parse(p) for p in points]
    n_slices = len(evidence)
    results: list[PointResult] = []

    for idx, pt in enumerate(parsed):
        # (1) reference range: every [n] must be 1..n_slices (1-based [1])
        bad_ref = [c for c in pt.cites if c < 1 or c > n_slices]
        if bad_ref:
            results.append(PointResult(idx, pt.text, False, "invalid_reference",
                                       f"out-of-range: {bad_ref}"))
            continue

        if not pt.cites:
            results.append(PointResult(idx, pt.text, False, "invalid_reference",
                                       "no citation"))
            continue

        cited = [evidence[c - 1] for c in pt.cites]

        # (2) visibility / status of every cited slice
        invisible = [c for c, s in zip(pt.cites, cited) if not _slice_ok(s)]
        if invisible:
            results.append(PointResult(idx, pt.text, False, "not_visible",
                                       f"hidden/invalid slices: {invisible}"))
            continue

        # (3) keyword overlap with at least one cited slice meets threshold.
        # Score the point BODY (citation markers stripped) — [n] index tokens
        # would otherwise dilute the denominator and cause false low_overlap.
        point_body = _CITE_RE.sub("", pt.text)
        best = max(overlap(point_body, str(s.get("text", ""))) for s in cited) if cited else 0.0
        if best < threshold:
            results.append(PointResult(idx, pt.text, False, "low_overlap",
                                       f"best={best:.4f} < {threshold}"))
            continue

        # (4) numbers/dates/amounts verbatim in cited slice text (per-cited-slice):
        # a number is OK if it appears in AT LEAST ONE cited slice. Numbers that
        # exist only in an UNCITED slice do not count -> still fabricated.
        # Strip citation markers [n] first — the index digits are not part of
        # the point's factual numbers (otherwise a valid [2] looks fabricated).
        point_body = _CITE_RE.sub("", pt.text)
        from .numbers import extract_tokens
        point_tokens = extract_tokens(point_body)
        cited_texts = [str(s.get("text", "")) for s in cited]
        fabricated = [t for t in point_tokens if not any(t in ct for ct in cited_texts)]
        if fabricated:
            results.append(PointResult(idx, pt.text, False, "number_fabricated",
                                       f"missing tokens: {fabricated}"))
            continue

        results.append(PointResult(idx, pt.text, True, None, f"overlap={best:.4f}"))

    passed = sum(1 for r in results if r.kept)
    deleted = len(results) - passed
    report = ValidationReport(
        passed_count=passed, deleted_count=deleted, points=results,
        refused=(passed == 0), threshold=threshold,
    )
    if log_writer is not None:
        log_writer(report.to_log_row())
    return report
