# SKILL.md - validate-sql

## Purpose

Validate a drafted SQL query before execution.

This skill is responsible for catching obvious correctness, safety, and performance issues before the query hits the database.

## When to use

Use this skill after SQL drafting and before execution.

It is especially important when:
- joins are non-trivial
- the metric is sensitive
- the query touches large operational tables
- assumptions may be wrong
- the query was generated from ambiguous language

## Inputs

Expected input payload:

```json
{
  "sql": "SELECT ...",
  "datasource": "ixtech_rental",
  "metadata_context": {},
  "resolved_context": {},
  "execution_mode": "dry_run"
}
```

## Outputs

Expected output payload:

```json
{
  "is_valid": true,
  "validation_level": "pass | warn | fail",
  "issues": [],
  "suggested_fixes": [],
  "recommended_mode": "execute | dry_run | revise"
}
```

## Required behavior

1. Check referenced tables and columns against known metadata.
2. Detect likely aggregation mistakes, missing groupings, or broken join assumptions.
3. Check whether filters and time constraints are present when expected.
4. Flag full scans, missing limits for detail queries, or other risky patterns.
5. Prefer dry-run / explain modes when uncertainty remains.

## Validation checklist

- table exists
- columns likely exist
- join keys are plausible
- metric logic matches semantic definition
- time field choice is explicit
- output cardinality is reasonable
- detail queries include bounds or limits

## Boundaries

- Do not produce business conclusions.
- Do not rewrite the full SQL here unless the fix is trivial.
- If the query is materially wrong, fail clearly and let upstream revise.

## Recommended downstream skills

- `execute-sql`
- `draft-sql` (for revision loops)

## Implementation guidance

This skill can later be backed by:
- SQL parsers
- dry-run / explain commands
- static lint rules
- row-limit guards
