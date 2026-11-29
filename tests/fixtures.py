# -*- coding: utf-8 -*-
"""Fictional evidence slices + point fixtures (no client/real data)."""
from __future__ import annotations

# evidence list: [n] is 1-based -> evidence[n-1]
EVIDENCE = [
    {"id": "s1", "text": "服务期限为 10 日，自 2026-03-01 起。含税金额 1,000,000 元。折扣另议。",
     "visible": True, "status": "active"},
    {"id": "s2", "text": "会员权益包括场地预约与资源对接，服务费按季度结算。",
     "visible": True, "status": "active"},
    {"id": "s3", "text": "违约金比例为 5%，上限 100000 元。",
     "visible": True, "status": "active"},
    {"id": "s4", "text": "内部归档切片：折扣 30%，仅限内部。",
     "visible": False, "status": "active"},
    {"id": "s5", "text": "作废版本：服务期限为 99 日。",
     "visible": True, "status": "archived"},
]

GOOD_POINT = "服务期限为 10 日，自 2026-03-01 起 [1]"
BAD_REF_POINT = "服务期限为 10 日 [7]"          # invalid_reference
BAD_NUMBER_POINT = "服务期限为 15 日 [1]"        # number_fabricated (15 not in slice 1)
GOOD_NUMBER_POINT = "含税金额 1,000,000 元 [1]"  # verbatim amount
LOW_OVERLAP_POINT = " completely unrelated stuff [2]"  # jieba overlap ~0
INVISIBLE_POINT = "折扣 30 [4]"                  # not_visible
ARCHIVED_POINT = "服务期限 99 [5]"               # status archived -> not_visible
UNCITED_NUMBER_POINT = "折扣 30 [1]"            # 30 only in uncited slice 4 -> fabricated

# Boundary fixture: point has 5 jieba tokens (甲乙丙丁戊), cited slice shares
# exactly 1 token (甲) -> overlap = 1/5 = 0.2. No numbers/dates to trip check 4.
BOUNDARY_EVIDENCE = [
    {"id": "b1", "text": "甲 X", "visible": True, "status": "active"},
]
BOUNDARY_POINT = "甲 乙 丙 丁 戊 [1]"

THRESHOLD = 0.2
