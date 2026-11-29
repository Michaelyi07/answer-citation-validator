# Answer Citation Validator

Post-generation citation validator: deletes points with invalid references,
fabricated numbers/dates/amounts, low keyword overlap, or hidden/invalid cited
slices; refuses the whole answer when every point is deleted. Python 3.11+ with
jieba. All data fictional; no client name, no real personal or enterprise data.

## What is inside

| Path | Content |
|---|---|
| `src/validator.py` | `validate(points, evidence) -> ValidationReport`; 4 ordered checks + report + refusal |
| `src/tokenize.py` | jieba tokens; overlap = |point_tokens ∩ slice_tokens| / |point_tokens| |
| `src/numbers.py` | regex for numbers / dates / amounts; verbatim containment check |
| `src/config.py` | env-only: `KB_CITE_MIN_OVERLAP` (default 0.2), `VALID_SLICE_STATUSES` (default active) |
| `tests/fixtures.py` | fictional evidence slices (visible/active/hidden/archived) + point fixtures |
| `tests/test_validator.py` | AC1-AC4 + visibility/overlap/boundaries |
| `tests/test_numbers.py` | number/date extraction unit coverage |
| `VERIFICATION.md` | real commands + raw outputs |

## Validation rules and thresholds

Check order (first failing check decides the deletion reason):

| # | reason | rule | threshold |
|---|---|---|---|
| 1 | `invalid_reference` | every `[n]` must be 1..len(evidence); no citation → delete | — |
| 2 | `not_visible` | every cited slice must be `visible=true` and status in `VALID_SLICE_STATUSES` | default active |
| 3 | `low_overlap` | best jieba overlap with a cited slice must be ≥ `KB_CITE_MIN_OVERLAP` | 0.2 (env-overridable) |
| 4 | `number_fabricated` | every number/date/amount in the point must appear verbatim in at least one cited slice | — |

Overlap formula: `|set(point_tokens) ∩ set(slice_tokens)| / |set(point_tokens)|` (point tokens are the denominator; empty point → 0). Citation markers `[n]` are stripped before number extraction so valid indexes are not mistaken for fabricated numbers. A number appearing only in an UNCITED slice does not count.

If all points are deleted, `refused=true` (whole answer downgraded to refusal). The report carries `passed_count`, `deleted_count`, `refused`, `threshold` and a per-point list (`index`, `text`, `kept`, `reason`, `detail`).

## 集成点（stub 对接点）

| Dependency | Order ref | Stub shape | Swap point |
|---|---|---|---|
| Q&A log storage | 校验报告写入问答日志 | `log_writer` callable passed to `validate()` | inject the real Q&A log writer; `ValidationReport.to_log_row()` is the exact row contract |

## 口径说明

- Visibility is baked into the evidence set by the upstream filter (S3-KB-016, excluded); the validator receives already-filtered evidence and checks set membership of cited ids (fully offline-testable).
- Generation itself (S3-KB-020/022) is excluded; this is a pure post-generation gate.
- No overseas-data SDK; jieba is local. Config from environment only.

## Running

```bash
python -m pytest -q    # 15 passed
```
