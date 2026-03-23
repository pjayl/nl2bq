# Claude Code Guide

## Reference Documentation

Fetch these resources as needed:
- **ADK Cheatsheet**: https://raw.githubusercontent.com/GoogleCloudPlatform/agent-starter-pack/refs/heads/main/agent_starter_pack/resources/docs/adk-cheatsheet.md — Agent definitions, tools, callbacks, orchestration
- **Evaluation Guide**: https://raw.githubusercontent.com/GoogleCloudPlatform/agent-starter-pack/refs/heads/main/agent_starter_pack/resources/docs/adk-eval-guide.md — Eval config, metrics, gotchas
- **Deployment Guide**: https://raw.githubusercontent.com/GoogleCloudPlatform/agent-starter-pack/refs/heads/main/agent_starter_pack/resources/docs/adk-deploy-guide.md — Infrastructure, CI/CD, testing deployed agents
- **Development Guide**: https://raw.githubusercontent.com/GoogleCloudPlatform/agent-starter-pack/refs/heads/main/docs/guide/development-guide.md — Full development workflow
- **ADK Docs**: https://google.github.io/adk-docs/llms.txt

---

## Project Overview

This is a Google ADK (Agent Development Kit) project — a multi-agent analytics pipeline deployed to Agent Engine. It answers natural-language questions about Rossmann Store Sales data stored in BigQuery (`adk-test-490812.rossmann_kaggle`).

Agent architecture (5 specialised sub-agents orchestrated by a root LLM agent):
- `schema_explorer` — inspects BigQuery metadata (list_dataset_ids, get_table_info, …)
- `sql_generator` — writes BigQuery Standard SQL from the question + schema context
- `sql_reviewer` — validates and fixes the SQL draft before execution
- `sql_executor` — runs the reviewed SQL via execute_sql
- `insight_agent` — produces a narrative report with findings and visualisation advice

Key directories:
- `app/` — agent logic (edit here)
  - `app/agents/` — sub-agent modules (one file per agent)
  - `app/bq_toolsets.py` — shared BigQueryToolset instances (schema + execute)
- `tests/` — unit and integration tests
- `notebooks/` — Jupyter notebooks for experimentation
- `deployment/` — Terraform infrastructure

## Development Phases

### Phase 1: Understand Requirements
Before writing any code, understand the project's requirements, constraints, and success criteria.

### Phase 2: Build and Implement
Implement agent logic in `app/`. Use `make playground` for interactive testing.

### Phase 3: The Evaluation Loop
Start with 1-2 eval cases, run `make eval`, iterate. See the **Evaluation Guide** for metrics, evalset schema, LLM-as-judge config, and gotchas.

### Phase 4: Pre-Deployment Tests
Run `make test`. Fix issues until all tests pass.

### Phase 5: Deploy to Dev
**Requires explicit human approval.** Run `make deploy` only after user confirms.

### Phase 6: Production Deployment
Ask the user: Option A (simple single-project) or Option B (full CI/CD pipeline with `uvx agent-starter-pack setup-cicd`).

## Development Commands

| Command | Purpose |
|---------|---------|
| `make playground` | Interactive local testing |
| `make test` | Run unit and integration tests |
| `make eval` | Run evaluation against evalsets |
| `make eval-all` | Run all evalsets |
| `make lint` | Check code quality |
| `make setup-dev-env` | Set up dev infrastructure (Terraform) |
| `make deploy` | Deploy to dev |

---

## Operational Guidelines

- **Code preservation**: Only modify code directly targeted by the user's request. Preserve all surrounding code, config values (e.g., `model`), comments, and formatting.
- **NEVER change the model** unless explicitly asked.
- **Model 404 errors**: Fix `GOOGLE_CLOUD_LOCATION` (e.g., `global` instead of `us-central1`), not the model name.
- **ADK tool imports**: Import the tool instance, not the module: `from google.adk.tools.load_web_page import load_web_page`
- **BigQueryToolset imports**: `BigQueryCredentialsConfig` and `BigQueryToolset` are in `google.adk.tools.bigquery`; `BigQueryToolConfig` and `WriteMode` are in `google.adk.tools.bigquery.config` (separate sub-module).
- **App name must match directory**: `App(name="app")` must equal the package directory name — mismatch causes "Session not found" errors in the playground runner.
- **Run Python with `uv`**: `uv run python script.py`. Run `make install` first.
- **Stop on repeated errors**: If the same error appears 3+ times, fix the root cause instead of retrying.
- **Terraform conflicts** (Error 409): Use `terraform import` instead of retrying creation.
