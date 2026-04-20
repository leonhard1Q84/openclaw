# SKILL.md - few-shot-retrieval

## Purpose

Retrieve the most relevant successful NL→SQL or NL→analysis examples for the current request.

This skill improves SQL quality by reusing known patterns for joins, filters, time logic, and business phrasing.

## When to use

Use this skill when:
- the question resembles a common analytical pattern
- the agent is unsure which join path or grouping pattern is correct
- the metric is known but the SQL pattern is non-trivial
- similar historical cases may reduce generation risk

## Inputs

Expected input payload:

```json
{
  "user_question": "上周各门店取消率是多少？",
  "primary_domain": "orders",
  "metric_candidates": ["取消率"],
  "dimensions": ["门店"],
  "top_k": 3
}
```

## Outputs

Expected output payload:

```json
{
  "matches": [
    {
      "example_id": "orders.cancel_rate.by_store",
      "similarity_reason": "same metric and same dimension",
      "question": "上周各门店的取消率是多少？",
      "reference_sql": "...",
      "notes": ["uses rental_order + rental_store", "create_time-based denominator"]
    }
  ],
  "warnings": []
}
```

## Required behavior

1. Rank examples by business similarity, not only lexical similarity.
2. Prioritize examples that match the same domain, metric, dimension, and time grain.
3. Return reusable notes, not only SQL text.
4. Make it explicit when a matched example may use a questionable assumption.

## Boundaries

- Do not copy SQL blindly into final execution.
- Do not override explicit metric definitions from the semantic layer.
- Always re-check matched SQL against current schema before use.

## Recommended downstream skills

- `draft-sql`
- `validate-sql`

## Implementation guidance

This skill can later retrieve from:
- `workspace/chatbi_context/few_shots/`
- vector or keyword indexes
- successful query memory snapshots
