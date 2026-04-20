#!/usr/bin/env python3
"""draft-sql skill placeholder.

Input: resolved analytical context + metadata.
Output: drafted SQL JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict


def draft_sql(payload: Dict[str, Any]) -> Dict[str, Any]:
    resolved = payload.get("resolved_context", {})
    metric_candidates = resolved.get("metric_candidates", [])
    metric = metric_candidates[0] if metric_candidates else None
    if metric == "营收":
        return {
            "sql": None,
            "used_tables": [],
            "used_views": [],
            "assumptions": [],
            "metric_basis": None,
            "needs_validation": False,
            "warning": "finance metric not confirmed"
        }
    return {
        "sql": "SELECT COUNT(DISTINCT order_id) AS order_count FROM rental_order",
        "used_tables": ["rental_order"],
        "used_views": [],
        "assumptions": ["placeholder SQL draft"],
        "metric_basis": "orders.order_count",
        "needs_validation": True
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(draft_sql(_load_payload()), ensure_ascii=False, indent=2))
