#!/usr/bin/env python3
"""schema-fetcher skill placeholder.

Input: JSON payload describing datasource and tables.
Output: stub schema metadata JSON.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, List


def get_table_info(payload: Dict[str, Any]) -> Dict[str, Any]:
    datasource = payload.get("datasource", "ixtech_rental")
    tables: List[str] = payload.get("table_names", [])
    return {
        "datasource": datasource,
        "tables": [
            {
                "table_name": name,
                "summary": "placeholder summary",
                "columns": [],
                "primary_key": [],
                "join_hints": [],
                "enum_hints": []
            }
            for name in tables
        ],
        "warnings": []
    }


def _load_payload() -> Dict[str, Any]:
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    raw = sys.stdin.read().strip()
    return json.loads(raw) if raw else {}


if __name__ == "__main__":
    print(json.dumps(get_table_info(_load_payload()), ensure_ascii=False, indent=2))
