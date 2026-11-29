# Verification record — Answer Citation Validator

## Environment (real)

- OS: Windows (Git Bash shell)
- Python: 3.13.14 (isolated delivery virtualenv created for this order; venv path omitted)
- pytest: 9.2.0
- jieba: 0.42.1 (real tokenizer used for overlap; first run built `jieba.cache`)
- No database / no services required — evidence + log writer are inputs/stubs per the brief.

## Commands and raw outputs

```
$ python -m pytest -q
...............                                                              [100%]
15 passed in 1.44s
```

```
$ python -m pytest -v  (AC-mapped, ids shown)
tests/test_numbers.py::test_extract[服务期限 10 日-expected0] PASSED       [  6%]
tests/test_numbers.py::test_extract[自 2026-03-01 起-expected1] PASSED     [ 13%]
tests/test_numbers.py::test_extract[金额 1,000,000 元-expected2] PASSED    [ 20%]
tests/test_numbers.py::test_extract[比例 12.5%-expected3] PASSED           [ 26%]
tests/test_numbers.py::test_all_verbatim_true_and_false PASSED             [ 33%]
tests/test_validator.py::test_ac1_invalid_reference_deleted PASSED         [ 40%]
tests/test_validator.py::test_ac2_fabricated_number_deleted PASSED         [ 46%]
tests/test_validator.py::test_ac2_verbatim_numbers_pass[...10 日...2026-03-01 [1]] PASSED [ 53%]
tests/test_validator.py::test_ac2_verbatim_numbers_pass[...1,000,000 元 [1]] PASSED [ 60%]
tests/test_validator.py::test_ac2_number_only_in_uncited_slice_still_deleted PASSED [ 66%]
tests/test_validator.py::test_ac3_visibility_deleted PASSED                [ 73%]
tests/test_validator.py::test_ac3_low_overlap_deleted PASSED               [ 80%]
tests/test_validator.py::test_ac3_overlap_boundaries PASSED                [ 86%]
tests/test_validator.py::test_all_points_deleted_returns_refusal PASSED    [ 93%]
tests/test_validator.py::test_report_written_to_log_completely PASSED      [100%]
============================= 15 passed in 1.20s ==============================
```

## AC traceability

| AC (verbatim) | Mechanism | Test id |
|---|---|---|
| 1. 引用了不存在的 [n] 的要点被删除 | check(1) reference range, `invalid_reference` | `test_ac1_invalid_reference_deleted` (valid [2] twin passes same path) |
| 2. 含原文没有的数字的要点被删除 | check(4) verbatim number/date/amount, `number_fabricated` | `test_ac2_fabricated_number_deleted`, `test_ac2_verbatim_numbers_pass[*]`, `test_ac2_number_only_in_uncited_slice_still_deleted`, `test_extract[*]`, `test_all_verbatim_true_and_false` |
| 3. 全部要点不合格时返回拒答 | `refused = (passed_count == 0)` | `test_all_points_deleted_returns_refusal` (one survivor → false, both ways) |
| 4. 校验报告字段完整写入问答日志 | `ValidationReport.to_log_row()` + `log_writer` | `test_report_written_to_log_completely` (field-by-field, no truncation) |
| (brief) visibility + overlap checks | check(2) `not_visible`, check(3) `low_overlap` | `test_ac3_visibility_deleted`, `test_ac3_low_overlap_deleted`, `test_ac3_overlap_boundaries` |

## Bugs found by independent glm-5.3-flash review and fixed before submit

1. **Boundary test was a no-op**: `test_ac3_overlap_boundaries` compared `isinstance(x,int)` and a tautology — it proved nothing about the 0.2 threshold. Replaced with a controlled point (5 jieba tokens, 1 shared → overlap exactly 0.2) and both-ways assertions: passes at 0.19/0.20, deletes with `low_overlap` at 0.21.
2. **Citation markers diluted overlap (real bug exposed by #1)**: check (3) scored `pt.text` including `[n]`, so the index token inflated the denominator and dropped genuine points as `low_overlap`. Fixed by scoring the citation-stripped body (same as check 4). `test_ac2_number_only_in_uncited_slice_still_deleted` fixture updated so it reaches check (4) as intended. Re-run: 15 passed.

## Two real bugs found and fixed during verification (SOP 5b anti-false-green)

1. **Multi-citation over-strict**: check(4) originally required every number to appear in EVERY cited slice; corrected to AT LEAST ONE cited slice (per-cited-slice means "only cited slices count", not "all of them").
2. **Citation marker digits misread as numbers**: `[2]` index was extracted as a factual number, so a valid citation was deleted as `number_fabricated`. Fixed by stripping `[n]` via `_CITE_RE.sub("")` before number extraction. Both fixes are locked by `test_ac1_invalid_reference_deleted` (valid twin) and `test_ac2_number_only_in_uncited_slice_still_deleted`.
