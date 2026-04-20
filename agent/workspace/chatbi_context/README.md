# ChatAgent Docs

This repository is a **documentation-first blueprint** for turning the current OpenClaw assistant into a ChatBI / 问数 Bot.

It is **not** the full OpenClaw runtime repository. Instead, it captures the core workspace templates, architectural rules, and implementation targets that will later be migrated into a real OpenClaw project.

## Current Scope

The current repository contains:

- `workspace/IDENTITY.md` — future ChatBI public identity template
- `workspace/SOUL.md` — future ChatBI behavior and analysis rules
- `workspace/TOOLS.md` — future ChatBI tool contracts
- `workspace/USER.md` — user profile template
- `workspace/AGENTS.md` — ChatBI orchestration and SOP template
- `workspace/metadata.md` — compact physical metadata summary built from core DDL
- `workspace/metrics.md` — starter semantic metric definitions
- `workspace/domain_dict.json` — starter synonym and enum dictionary
- `workspace/few_shots.md` — starter NL→SQL example library

## Target Architecture

The intended ChatBI architecture follows a four-layer split:

1. **Macro role layer** (`workspace/*.md`)
   - Small, always-loaded files
   - Identity, behavior, tools, orchestration, user context

2. **Semantic and metadata layer** (`workspace/chatbi_context/`)
   - On-demand retrieval only
   - Metric definitions, metadata summaries, synonym dictionary, few-shot assets

3. **Execution layer** (`skills/` or `extensions/`)
   - Dynamic schema fetching
   - SQL execution
   - Metric API access

4. **Experience accumulation layer** (`memory/` / few-shots)
   - Reusable successful NL→SQL and analysis cases

## Core Design Rule

Do not inject the full schema or full metric library into context.

Use a hybrid loading model:
- **always load the compact global rules**
- **retrieve only the relevant semantic assets and metadata on demand**