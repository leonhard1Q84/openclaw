#!/usr/bin/env python3
"""resolve-context skill placeholder.

Input: JSON from stdin or first CLI argument.
Output: structured resolved context JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict


def resolve_context(payload: Dict[str, Any]) -> Dict[str, Any]:
    question = payload.get("user_question", "")
    return {
        "intent_type": "metric_lookup",
        "domain_candidates": ["orders"],
        "primary_domain": "orders",
        "metric_candidates": ["订单量"] if "订单" in question else [],
        "dimensions": [],
        "filters": [],
        "time_range": None,
        "time_grain": None,
        "comparison": None,
        "ambiguities": [],
        "next_actions": [
            "load semantics",
            "consider few-shot retrieval",
            "consider metadata fetch"
        ]
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(resolve_context(_load_payload()), ensure_ascii=False, indent=2))
