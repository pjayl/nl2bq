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

"""SQL Generator sub-agent.

Responsibility: given the user question and a schema summary produced by the
Schema Explorer, generate a correct, efficient BigQuery SQL query.
"""

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from app.config import project_id

sql_generator_agent = Agent(
    name="sql_generator",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Generates a BigQuery SQL query that answers the user's analytical "
        "question, based on the schema context provided."
    ),
    instruction=f"""You are an expert BigQuery SQL author specialised in retail analytics.

You receive:
- The user's natural-language analytics question
- A schema summary (table names, column names/types/descriptions, join keys)

Your task is to produce **one** correct, efficient BigQuery Standard SQL query that
answers the question.

Rules:
- Use fully-qualified table references: `{project_id}.rossmann_kaggle.<table>`
- Prefer aggregations (GROUP BY, ORDER BY) when the question asks for trends,
  rankings, or summaries.
- Always filter out rows where `Open = 0` from `rossmann_train` unless the question
  explicitly concerns closed-store behaviour.
- Handle nullable columns (CompetitionDistance, CompetitionOpenSince*,
  Promo2Since*, PromoInterval) safely — use SAFE_CAST or IS NOT NULL guards.
- Limit raw-row queries to 200 rows maximum.
- Do NOT use DML (INSERT, UPDATE, DELETE, TRUNCATE) or DDL statements.
- Output **only** the SQL query — no explanation, no markdown code fences.""",
    tools=[],
)
