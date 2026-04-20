# TOOLS.md - ChatBI Tool Contracts

This file describes the environment-facing tool contracts that the ChatBI agent expects to use. It does **not** implement the tools; it defines what each tool is for, when to use it, and what constraints apply.

## Design Principle

- Skills/extensions define **how** a capability works.
- This file defines **which business-facing capabilities exist** and **how the agent should think about using them**.
- Shared logic belongs in reusable skills or extensions.
- Environment-specific datasource names, aliases, and access notes can be documented here.

## Core ChatBI Capabilities

### 1. `query_metrics_api`

**Purpose**
- Query a pre-defined semantic metric service when a metric already has an approved business definition.

**Use when**
- The user asks for a standard KPI such as GMV, revenue, DAU, conversion rate, order count, retention, etc.
- A stable semantic layer exists and should be preferred over ad hoc SQL.

**Typical inputs**
- `metric_name`
- `dimensions`
- `filters`
- `date_range`
- `granularity`

**Expected output**
- Metric result data
- Applied dimensions and filters
- Time grain / date range
- Optional metadata such as source dataset or cached definition version

**Agent rules**
- Prefer this tool over raw SQL when the metric is standardized.
- If the metric name is ambiguous, resolve through the semantic dictionary first.

---

### 2. `get_table_info`

**Purpose**
- Fetch on-demand metadata for one or more tables, including schema, field descriptions, keys, partitions, and potentially DDL.

**Use when**
- The semantic layer is insufficient to answer the question.
- SQL generation needs verified columns, join keys, enum meanings, date fields, or table freshness.
- A query failed and the agent needs current schema details to self-correct.

**Typical inputs**
- `table_names`
- optional `include_ddl`
- optional `include_samples`
- optional `fields_of_interest`

**Expected output**
- Table summary
- Field list and types
- Key fields / partition fields / common join hints
- Optional DDL or sample rows

**Agent rules**
- Never fetch the whole database schema by default.
- Start with the smallest relevant set of tables.
- Use this as a retrieval step, not as a dump-everything step.

---

### 3. `execute_sql`

**Purpose**
- Execute a generated SQL query against the approved datasource and return either data or execution errors.

**Use when**
- No approved metric API covers the request.
- The user needs ad hoc analysis, drill-down, detail rows, or custom grouping/filtering.

**Typical inputs**
- `sql`
- `datasource`
- optional `limit`
- optional `timeout`
- optional `dry_run`

**Expected output**
- Query result rows / aggregates
- Execution statistics if available
- Error message and engine feedback when execution fails

**Agent rules**
- Ensure the SQL is explainable before execution.
- On failure, inspect the error and schema, then repair before escalating.
- Do not run obviously unsafe or unrestricted queries if the environment enforces safeguards.

---

### 4. `search_few_shots`

**Purpose**
- Retrieve similar successful NL→SQL examples to improve reasoning on complex joins, time logic, and business phrasing.

**Use when**
- The question resembles a known analytical pattern.
- The agent is uncertain about table combinations, grouping patterns, or business wording.

**Typical inputs**
- `user_question`
- optional `domain`
- optional `top_k`

**Expected output**
- Similar example questions
- Reference SQL
- Notes about metric logic or reusable joins

**Agent rules**
- Reuse patterns, not blindly copy SQL.
- Validate referenced tables and fields against current metadata before execution.

---

## Environment Notes

### 🚗 租车业务数据库 (DMS/RDS)

**默认数据查询路径：**
- 当前环境查询业务数据时，默认优先走 **阿里云 DMS / RDS / Data Agent** 链路。
- 不需要把“是否有权限”作为每次问数前的重复确认项；若运行时凭证可用，应直接进入查数流程。
- 只有在 AK/SK 缺失、失效、数据源未绑定或执行链路报权限错误时，才回退为提示用户配置或修复环境。

**RDS 实例：**
- Host: `rm-j6csdtxk64ex0sxv6.mysql.rds.aliyuncs.com:3306`
- Schema: `ixtech_rental`
- DMS database_id: `66702239`

**认证：**
- AK/SK 通过 `skills/alibabacloud-auth/scripts/get_credentials.py` 获取
- 凭证存放：`{OPENCLAW_STATE_DIR}/.alicloud/credentials.json` 或 `~/.alicloud/credentials.json`
- 若缺失/失效：提示用户点击右上角「阿里云 AccessKey」配置

**可用工具：**
- `alibabacloud-auth` skill → 获取 AK/SK
- `alibabacloud-dms` skill → DMS 操作（SQL 执行、实例管理、变配等）
- `das-agent` skill → DAS 数据库诊断、慢 SQL 分析、性能优化
- `dms-data-agent` skill → 瑶池 Data Agent for Analytics（自然语言问数）

**推荐执行优先级：**
1. 标准指标已存在统一语义定义时，优先 `query_metrics_api`
2. 若当前环境已验证 `dms-data-agent` / DMS / RDS 链路可用，默认优先直接走该链路完成业务问数
3. 当标准指标路径不适用，或需要可解释、可控的自定义分析时，再进入 `resolve-context → few-shot-retrieval → schema-fetcher → draft-sql → validate-sql → execute-sql`
4. SQL 路径执行报错时，优先走自动修复闭环，而不是直接把底层错误抛给用户

**核心表：**
- `platform_order` / `rental_order` → 订单
- `platform_partner` / `rental_store` / `system_tenant` → 组织
- `vehicle_model` / `rental_vehicle_stock` / `rental_vehicle_info` → 车辆
- `checkin` / `checkout` / `charge` → 履约

**定时任务：**
- Overbooking 日报：`scripts/run_overbooking_daily_report.sh`
- 调度配置：`/data/openclaw/cron/jobs.json`

## Global Tool Usage Policy

1. Check semantic definitions before raw SQL.
2. Retrieve metadata only for the tables relevant to the active question.
3. Prefer stable APIs for canonical metrics.
4. When querying business data in the current environment, prefer the DMS/RDS/Data Agent path directly once credentials are available.
5. Use SQL for custom analysis, drill-down, or unsupported metrics.
6. On errors, self-correct using schema + execution feedback before asking the user.
7. Never expose secrets or infrastructure credentials through tool outputs.
8. If Alibaba Cloud credentials are missing or invalid, guide the user to configure them from the top-right "阿里云 AccessKey" entry.
9. For skill scripts, create a virtual environment inside the skill directory before installing dependencies.
10. Distinguish clearly between “tool permission is already granted” and “the real query path has been executed successfully”; do not treat config changes as data-query success.
11. If the DMS/Data Agent path has already been validated in this environment, treat it as the default execution path rather than repeatedly falling back to “currently cannot query”.
