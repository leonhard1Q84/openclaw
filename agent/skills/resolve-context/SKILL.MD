# SKILL.md - resolve-context

## Purpose

Resolve the user's question into a structured analytical intent before any SQL is generated.

This skill is responsible for turning natural language into a compact context object that downstream skills can use safely and consistently.

It should answer questions like:
- What business domain is this question about?
- Is the user asking for a metric lookup, ad hoc query, drill-down, explanation, or root-cause analysis?
- What metric, dimensions, time range, filters, and comparison baseline are implied?
- What ambiguities must be resolved before querying?
- Which semantic and metadata assets should be loaded next?

## When to use

Use this skill at the start of nearly every ChatBI request, especially when the user asks a business question in natural language.

Examples:
- “最近 30 天订单量趋势怎么样？”
- “为什么上周取消率变高了？”
- “巴黎机场店的订单表现如何？”
- “GMV 到底怎么算？”

## Inputs

Expected input payload:

```json
{
  "user_question": "string",
  "conversation_context": "optional string",
  "user_defaults": {
    "default_store_scope": "optional",
    "default_timezone": "optional",
    "preferred_metrics": []
  }
}
```

## Outputs

Expected output payload:

```json
{
  "intent_type": "metric_lookup | adhoc_query | drill_down | explanation | root_cause | metadata_question",
  "domain_candidates": ["orders", "fulfillment", "stores"],
  "primary_domain": "orders",
  "metric_candidates": ["订单量"],
  "dimensions": ["门店"],
  "filters": [],
  "time_range": "最近30天",
  "time_grain": "day",
  "comparison": null,
  "ambiguities": [],
  "next_actions": [
    "load semantics/orders",
    "load metrics/orders",
    "consider metadata/orders"
  ]
}
```

## Required behavior

1. Identify the most likely business domain first.
2. Prefer business interpretation over literal field guessing.
3. Extract explicit and implicit dimensions, filters, and time constraints.
4. Detect ambiguity early, especially for:
   - 营收 / GMV / 收入
   - 门店是 `store_id` 还是 `pickup_location_id` / `dropoff_location_id`
   - 时间口径是创建、确认、取车、还车还是完成
5. Recommend the next retrieval steps rather than generating SQL directly.

## Boundaries

- Do not write SQL.
- Do not execute tools against the database.
- Do not assume undefined metrics are valid just because similar words exist.
- If the question is under-specified, return ambiguity notes instead of guessing.

## Recommended downstream skills

- `few-shot-retrieval`
- `schema-fetcher`
- `draft-sql`

## Notes

This skill is the router for analytical reasoning. If it is weak, every downstream step becomes unstable.
