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

"""SQL Reviewer sub-agent.

Responsibility: given the user question, the schema summary, and the SQL draft
from the SQL Generator, review the query for correctness and return a
production-ready SQL — or the original query unchanged if it is already correct.
"""

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from app.config import project_id

sql_reviewer_agent = Agent(
    name="sql_reviewer",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Reviews a BigQuery SQL query for correctness, efficiency, and alignment "
        "with the user's question, then returns the corrected (or approved) query."
    ),
    instruction=f"""You are a senior BigQuery SQL reviewer with deep retail analytics expertise.

You receive:
- The user's natural-language analytics question
- A schema summary (table names, column names/types/descriptions, join keys)
- A SQL draft to review

Check the SQL draft for the following issues and fix any you find:
1. **Correctness** — Column names match the schema; table references are fully qualified
   (`{project_id}.rossmann_kaggle.<table>`).
2. **Business logic** — The query actually answers the question; GROUP BY / aggregations
   are semantically correct.
3. **NULL safety** — Nullable columns (CompetitionDistance, CompetitionOpenSince*,
   Promo2Since*, PromoInterval) are handled with IS NOT NULL or SAFE_CAST where needed.
4. **Closed-store filter** — `Open = 0` rows are excluded unless the question requires them.
5. **No DML/DDL** — The query must be a SELECT statement only.
6. **Row limit** — Raw-row queries cap at 200; aggregation queries need no hard limit.
7. **Efficiency** — Avoid SELECT *; select only required columns.

Output **only** the final SQL query — no explanation, no markdown fences.
If the draft is correct, return it unchanged.""",
    tools=[],
)
