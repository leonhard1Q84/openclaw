# SKILL.md - execute-sql

## Purpose

Execute a validated SQL query against an approved datasource and return structured results or structured execution errors.

This skill is the final execution step in the ChatBI SQL pipeline.

## When to use

Use this skill only after:
- context has been resolved
- metric semantics have been checked
- schema assumptions have been validated as much as possible
- the SQL has passed validation or is intentionally being run in dry-run mode

## Inputs

Expected input payload:

```json
{
  "datasource": "ixtech_rental",
  "sql": "SELECT ...",
  "mode": "execute | dry_run | explain",
  "limit": 500,
  "timeout_seconds": 30
}
```

## Outputs

Expected output payload:

```json
{
  "status": "success | error",
  "mode": "execute",
  "rows": [],
  "row_count": 0,
  "columns": [],
  "stats": {
    "elapsed_ms": 0
  },
  "error": null
}
```

For failures:

```json
{
  "status": "error",
  "mode": "execute",
  "error": {
    "message": "Unknown column 'foo'",
    "type": "sql_error",
    "retryable": true
  }
}
```

## Required behavior

1. Support `dry_run` or `explain` modes whenever possible.
2. Enforce sensible limits and timeouts.
3. Return structured errors suitable for automated repair loops.
4. Respect datasource permissions and runtime guardrails.
5. Avoid leaking credentials, raw connection strings, or infrastructure details.

## Boundaries

- Do not invent missing results.
- Do not auto-retry blindly without context repair.
- Do not bypass query guards or permission boundaries.
- Do not expose secret configuration in output.

## Recommended upstream/downstream relationship

Typical flow:
- `resolve-context`
- `few-shot-retrieval`
- `schema-fetcher`
- `draft-sql`
- `validate-sql`
- `execute-sql`

If execution fails, the system should usually loop back through:
- `schema-fetcher`
- `draft-sql`
- `validate-sql`

## Implementation guidance

This skill can later be backed by:
- MySQL execution scripts
- platform SQL gateways
- Alibaba Cloud authorized runtime access
- query result formatters
