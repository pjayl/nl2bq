# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Root orchestrator agent for the Rossmann analytics pipeline.

Architecture (sequential pipeline driven by an LLM orchestrator):

  User question
       │
       ▼
  ┌────────────────┐
  │ schema_explorer│  → discovers tables & columns relevant to the question
  └───────┬────────┘
          │ schema context
          ▼
  ┌────────────────┐
  │  sql_generator │  → writes a BigQuery SQL query
  └───────┬────────┘
          │ SQL draft
          ▼
  ┌────────────────┐
  │  sql_reviewer  │  → validates & fixes the SQL draft
  └───────┬────────┘
          │ reviewed SQL
          ▼
  ┌────────────────┐
  │  sql_executor  │  → executes the SQL against BigQuery
  └───────┬────────┘
          │ data results
          ▼
  ┌────────────────┐
  │  insight_agent │  → produces narrative analysis + visualisation advice
  └───────┬────────┘
          │ final report
          ▼
       User
"""

import os

import google.auth
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import AgentTool
from google.genai import types

from app.agents import (
    insight_agent,
    schema_explorer_agent,
    sql_executor_agent,
    sql_generator_agent,
    sql_reviewer_agent,
)

_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# ── Wrap each sub-agent as a callable tool ────────────────────────────────────
schema_explorer_tool = AgentTool(agent=schema_explorer_agent)
sql_generator_tool   = AgentTool(agent=sql_generator_agent)
sql_reviewer_tool    = AgentTool(agent=sql_reviewer_agent)
sql_executor_tool    = AgentTool(agent=sql_executor_agent)
insight_tool         = AgentTool(agent=insight_agent)

# ── Root orchestrator ─────────────────────────────────────────────────────────
root_agent = Agent(
    name="rossmann_analytics_orchestrator",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Answers natural-language analytics questions about Rossmann Store Sales "
        "data by orchestrating a pipeline of specialised sub-agents."
    ),
    instruction="""You are the orchestrator of a data analytics pipeline for the
Rossmann Store Sales dataset stored in BigQuery (project: adk-test-490812,
dataset: rossmann_kaggle).

When you receive an analytics question, execute the following pipeline in order.
Pass the accumulated context forward at each step.

─── PIPELINE ────────────────────────────────────────────────────────────────

STEP 1 — Schema Exploration
Call `schema_explorer` with:
  "Question: <user question>"
Save the returned schema summary as SCHEMA.

STEP 2 — SQL Generation
Call `sql_generator` with:
  "Question: <user question>

  Schema:
  <SCHEMA>"
Save the returned SQL as SQL_DRAFT.

STEP 3 — SQL Review
Call `sql_reviewer` with:
  "Question: <user question>

  Schema:
  <SCHEMA>

  SQL draft to review:
  <SQL_DRAFT>"
Save the returned SQL as SQL_FINAL.

STEP 4 — SQL Execution
Call `sql_executor` with:
  sql="<SQL_FINAL>"
Save the returned data as DATA_RESULTS.

STEP 5 — Insight Generation
Call `insight_agent` with:
  "Question: <user question>

  SQL executed:
  <SQL_FINAL>

  Results:
  <DATA_RESULTS>"

─── OUTPUT ──────────────────────────────────────────────────────────────────

Return the insight_agent's full report as your final answer.
Do NOT add commentary around it — the report is the answer.

─── ERROR HANDLING ──────────────────────────────────────────────────────────

If `sql_executor` returns an error:
  • Pass the error back to `sql_reviewer` along with the original context
    and ask it to fix the SQL.
  • Re-run `sql_executor` with the corrected SQL.
  • If it fails again, return a clear error message explaining what went wrong
    and provide the failing SQL for debugging.
""",
    tools=[
        schema_explorer_tool,
        sql_generator_tool,
        sql_reviewer_tool,
        sql_executor_tool,
        insight_tool,
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
