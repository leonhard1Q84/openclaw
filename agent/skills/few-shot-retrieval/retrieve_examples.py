#!/usr/bin/env python3
"""few-shot-retrieval skill placeholder.

Input: JSON payload with question + domain.
Output: matched examples JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict


def retrieve_examples(payload: Dict[str, Any]) -> Dict[str, Any]:
    question = payload.get("user_question", "")
    matches = []
    if "取消率" in question:
        matches.append({
            "example_id": "orders.cancel_rate.by_store",
            "similarity_reason": "keyword placeholder match",
            "question": "上周各门店的取消率是多少？",
            "reference_sql": "SELECT ...",
            "notes": ["replace with indexed retrieval later"]
        })
    return {
        "matches": matches,
        "warnings": [] if matches else ["no strong few-shot match found"]
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(retrieve_examples(_load_payload()), ensure_ascii=False, indent=2))
