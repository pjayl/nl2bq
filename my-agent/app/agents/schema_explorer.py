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

"""Schema Explorer sub-agent.

Responsibility: given a natural-language question, inspect the BigQuery
dataset metadata (dataset list → table list → column details) and return a
structured schema summary that the SQL Generator can rely on.
"""

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from app.app_utils.callbacks import log_tool_errors
from app.bq_toolsets import schema_toolset
from app.config import project_id

schema_explorer_agent = Agent(
    name="schema_explorer",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Explores the BigQuery schema for the Rossmann dataset and returns "
        "a structured summary of tables and columns relevant to the question."
    ),
    instruction=f"""You are a BigQuery schema explorer specialised in the Rossmann Store Sales dataset.

Given a natural-language analytics question your job is to:

1. Call `list_dataset_ids` for project **{project_id}** to confirm available datasets.
2. Target the `rossmann_kaggle` dataset. Call `list_table_ids` to enumerate its tables.
3. Call `get_table_info` for **each** table in the dataset to retrieve full column metadata
   (names, types, descriptions).
4. Identify which tables and columns are relevant to the question.

Return a structured schema summary that includes:
- Full qualified table names (project.dataset.table)
- Column names, data types, and descriptions for relevant columns
- Join key information (the `Store` column links `rossmann_train` ↔ `rossmann_stores`)
- Data quirks: nullable columns, sparse fields (CompetitionOpenSince*, Promo2Since*, PromoInterval)

Output ONLY the schema summary — no SQL, no analysis.""",
    tools=[schema_toolset],
    after_tool_callback=log_tool_errors,
)
