#!/usr/bin/env python3
"""execute-sql skill placeholder.

Input: SQL payload.
Output: stub execution result JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict


def execute_sql(payload: Dict[str, Any]) -> Dict[str, Any]:
    mode = payload.get("mode", "execute")
    sql = payload.get("sql") or ""
    if not sql:
        return {
            "status": "error",
            "mode": mode,
            "error": {
                "message": "empty sql",
                "type": "input_error",
                "retryable": False
            }
        }
    if mode == "dry_run":
        return {
            "status": "success",
            "mode": "dry_run",
            "rows": [],
            "row_count": 0,
            "columns": [],
            "stats": {"elapsed_ms": 1},
            "error": None,
            "message": "dry run placeholder passed"
        }
    return {
        "status": "success",
        "mode": mode,
        "rows": [],
        "row_count": 0,
        "columns": [],
        "stats": {"elapsed_ms": 1},
        "error": None,
        "message": "execution placeholder only"
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(execute_sql(_load_payload()), ensure_ascii=False, indent=2))
