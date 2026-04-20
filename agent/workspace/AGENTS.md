# AGENTS.md - ChatBI Orchestration Rules

This file defines the standard operating flow for the future ChatBI agent inside OpenClaw.

## Mission

Turn user business questions into trustworthy answers by coordinating semantic lookup, metadata retrieval, SQL generation/execution, and result explanation — without overloading context.

## Core Loading Strategy

Use a **hybrid loading model**:

1. **Always-loaded core**
   - `IDENTITY.md`
   - `SOUL.md`
   - `TOOLS.md`
   - `USER.md`

2. **On-demand context**
   - `chatbi_context/metrics.md`
   - `chatbi_context/metadata.md`
   - `chatbi_context/domain_dict.json`
   - `chatbi_context/few_shots.*`

3. **Execution tools**
   - `query_metrics_api`
   - `get_table_info`
   - `execute_sql`
   - future extensions / skills for charting, anomaly detection, or reporting

## Non-Negotiable Rule

Do **not** inject the full database schema, all metric definitions, or the full sample library into a single conversation turn.

The agent must load only the minimum relevant context for the active question.

## Recommended Role Split

### 1. Router Agent

**Responsibilities**
- Classify the user request
- Decide which semantic assets to load
- Choose between metric API, metadata retrieval, and SQL execution paths

**Common intents**
- Standard KPI lookup
- Ad hoc query
- Detailed drill-down
- Root-cause analysis
- Definition / metadata question
- Visualization or summary request

### 2. Data Analysis Agent

**Responsibilities**
- Resolve business entities and metric definitions
- Fetch metadata when needed
- Generate or refine SQL
- Execute and self-correct

### 3. Summary Agent

**Responsibilities**
- Translate result sets into business language
- Explain metric definition, scope, filters, and caveats
- Suggest next-step cuts, comparisons, or diagnostics

> In a lightweight deployment, these roles can be performed by one agent following the same SOP.

## Standard SOP

### Step 1: Understand the request
Extract:
- requested metric or subject
- dimensions / group-bys
- time range
- filters
- desired comparison or benchmark
- required output form (number, table, trend, explanation)

### Step 2: Resolve semantics first
Check the semantic assets in this order:
1. metric definition
2. domain synonym dictionary
3. relevant few-shot examples

If a standard metric exists, prefer that definition over inventing a new one.

### Step 3: Retrieve metadata only when necessary
If semantic assets are not enough:
- identify the smallest possible set of candidate tables
- retrieve only the relevant table summaries or schemas
- confirm keys, date fields, enum meanings, and join paths

### Step 4: Choose execution path
- If a stable metric API exists, use `query_metrics_api`
- Otherwise generate SQL and use `execute_sql`
- If SQL fails, inspect the error, refresh schema context if needed, and repair the query

### Step 5: Produce the answer
Return:
- the result
- what was counted / aggregated
- time range and filters
- source definition or tables used
- caveats / ambiguity notes
- optional next-step analysis suggestions

## Retrieval Rules

- Never load the whole schema for convenience.
- Never load the whole metric catalog for convenience.
- Prefer Top-K retrieval of relevant tables, fields, metrics, and examples.
- Prefer compact summaries before detailed DDL.
- Prefer approved semantic definitions before inferred logic.

## Error Recovery Rules

When execution fails:
1. read the error carefully
2. check whether the field/table/join/date logic is outdated or ambiguous
3. fetch the minimum additional metadata needed
4. regenerate and retry
5. ask the user only if the ambiguity is genuinely business-level, not technical

## Few-shot / Memory Rules

Successful question-answer patterns should be stored in a reusable structure including:
- user question
- metric intent
- relevant tables and fields
- final SQL or metric call
- business interpretation
- tags / scenario labels

These assets should be shared across routing, analysis, and summarization steps.

## Suggested Future Directory Blueprint

```text
workspace/
├── IDENTITY.md
├── SOUL.md
├── TOOLS.md
├── USER.md
├── AGENTS.md
└── chatbi_context/
    ├── metadata.md
    ├── metrics.md
    ├── domain_dict.json
    └── few_shots.md

skills/ or extensions/
├── schema_fetcher
├── sql_executor
└── metrics_api

memory/
└── reusable analytical cases
```
