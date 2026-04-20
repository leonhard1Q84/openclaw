# SKILL.md - schema-fetcher

## Purpose

Fetch the minimum necessary database metadata required to support SQL drafting, validation, and repair.

This skill should retrieve schema information on demand rather than loading the entire database structure into context.

## When to use

Use this skill when:
- semantic definitions are not sufficient to determine tables or fields
- SQL generation needs verified column names, types, join keys, or enum hints
- a query failed and current schema details are required for repair
- a recommended view or table must be verified before use

## Inputs

Expected input payload:

```json
{
  "datasource": "ixtech_rental",
  "table_names": ["rental_order", "rental_store"],
  "include_ddl": false,
  "include_samples": false,
  "fields_of_interest": ["status", "store_id", "create_time"]
}
```

## Outputs

Expected output payload:

```json
{
  "datasource": "ixtech_rental",
  "tables": [
    {
      "table_name": "rental_order",
      "summary": "租车订单主表",
      "columns": [],
      "primary_key": ["id"],
      "join_hints": ["store_id -> rental_store.id"],
      "enum_hints": ["status: -1/0/1/2/3/4"]
    }
  ],
  "warnings": []
}
```

## Required behavior

1. Fetch only the tables relevant to the current question.
2. Prefer compact summaries first; include full DDL only when specifically needed.
3. Return join hints and enum hints whenever possible.
4. Highlight missing fields, mismatched assumptions, or likely schema drift.
5. Work as a metadata support layer for both SQL generation and SQL repair.

## Boundaries

- Never dump the entire schema for convenience.
- Do not infer business metric definitions from schema alone.
- Do not execute analytical SQL here.

## Security and access policy

- Database access must go through controlled runtime credentials.
- Do not expose AK/SK, passwords, raw connection strings, or secret material in outputs.
- Return only the metadata needed by the agent.

## Recommended downstream skills

- `draft-sql`
- `validate-sql`
- `execute-sql`

## Implementation guidance

This skill can later be backed by scripts such as:
- `get_table_info.py`
- `describe_view.py`
- `load_enum_hints.py`
