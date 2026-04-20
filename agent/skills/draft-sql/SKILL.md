# SKILL.md - draft-sql

## Purpose

Generate a candidate SQL query from resolved analytical context, semantic definitions, few-shot hints, and verified metadata.

This skill drafts SQL. It does not execute it.

## When to use

Use this skill after:
- intent and domain have been resolved
- the relevant metric definition is known or explicitly marked as assumed
- required tables, fields, or views have been validated

## Inputs

Expected input payload:

```json
{
  "resolved_context": {},
  "metric_definition": {},
  "metadata_context": {},
  "few_shot_matches": [],
  "datasource": "ixtech_rental"
}
```

## Outputs

Expected output payload:

```json
{
  "sql": "SELECT ...",
  "used_tables": ["rental_order", "rental_store"],
  "used_views": [],
  "assumptions": [
    "订单量按 create_time 统计",
    "门店按 rental_order.store_id 归属"
  ],
  "metric_basis": "orders.order_count",
  "needs_validation": true
}
```

## Required behavior

1. Prefer approved metric definitions over field-name intuition.
2. Prefer recommended views when they exist and fit the question.
3. Keep SQL explicit and readable.
4. Record assumptions whenever business meaning is not fully settled.
5. Keep the query bounded and analysis-oriented.

## SQL style guidance

- Use explicit joins.
- Use explicit time filters.
- Use explicit aliases when multiple tables are involved.
- Prefer `COUNT(DISTINCT ...)` only when the metric definition actually requires it.
- Avoid unnecessary nested subqueries unless they improve correctness.

## Boundaries

- Do not execute SQL.
- Do not hide key assumptions.
- Do not silently redefine business metrics.
- Do not generate dangerous unrestricted queries without bounds.

## Recommended downstream skills

- `validate-sql`
- `execute-sql`

## Implementation guidance

This skill can later be backed by:
- prompt templates
- SQL rendering helpers
- domain-aware query builders
