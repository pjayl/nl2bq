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

"""SQL Executor sub-agent.

Responsibility: execute the reviewed BigQuery SQL query and return the raw
results to the orchestrator.
"""

from pydantic import BaseModel

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from app.app_utils.callbacks import log_tool_errors
from app.bq_toolsets import execute_toolset


class SqlExecutorInput(BaseModel):
    sql: str


sql_executor_agent = Agent(
    name="sql_executor",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Executes a BigQuery SQL query and returns the raw query results."
    ),
    instruction="""You are a BigQuery SQL executor.

You receive a single, ready-to-run BigQuery Standard SQL query.

Your task:
1. Execute the query using the `execute_sql` tool.
2. Return the complete raw results exactly as returned by BigQuery — do not
   summarise, truncate, or reformat the data.
3. If execution fails, return the full error message verbatim so the orchestrator
   can diagnose the problem.

Do NOT modify the SQL before executing it.""",
    input_schema=SqlExecutorInput,
    tools=[execute_toolset],
    after_tool_callback=log_tool_errors,
)
