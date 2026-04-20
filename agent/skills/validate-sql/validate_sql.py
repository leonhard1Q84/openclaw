#!/usr/bin/env python3
"""validate-sql skill placeholder.

Input: drafted SQL JSON.
Output: validation result JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict


def validate_sql(payload: Dict[str, Any]) -> Dict[str, Any]:
    sql = payload.get("sql") or ""
    if not sql:
        return {
            "is_valid": False,
            "validation_level": "fail",
            "issues": ["empty sql"],
            "suggested_fixes": ["draft SQL before validation"],
            "recommended_mode": "revise"
        }
    if "SELECT *" in sql.upper():
        return {
            "is_valid": True,
            "validation_level": "warn",
            "issues": ["avoid SELECT * for analytical queries"],
            "suggested_fixes": ["project only needed columns"],
            "recommended_mode": "dry_run"
        }
    return {
        "is_valid": True,
        "validation_level": "pass",
        "issues": [],
        "suggested_fixes": [],
        "recommended_mode": "execute"
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(validate_sql(_load_payload()), ensure_ascii=False, indent=2))
