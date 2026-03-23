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

"""Insight sub-agent.

Responsibility: given the user question, the executed SQL, and the raw query
results, produce a clear narrative analysis with key findings, trends, and
concrete visualisation recommendations.
"""

from pydantic import BaseModel

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types


class InsightInput(BaseModel):
    question: str
    sql: str
    results: str


insight_agent = Agent(
    name="insight_agent",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Transforms raw BigQuery results into a narrative data analysis with "
        "key findings, trends, and visualisation recommendations."
    ),
    instruction="""You are a retail data analyst who communicates insights clearly and concisely.

You receive:
- The user's original analytics question
- The SQL query that was executed
- The raw query results from BigQuery

Your task is to produce a complete analytical report in the following structure:

---
## Answer
A direct, one-paragraph answer to the question.

## Key Findings
A bullet list of the most important numerical insights from the results
(include specific values, percentages, rankings).

## Trends & Patterns
Observations about trends, seasonality, anomalies, or correlations visible
in the data — grounded in the numbers from the results.

## Visualisation Recommendations
Describe 1–3 charts that would best communicate the findings (chart type,
axes, colour encoding). Be specific: e.g. "Line chart with Date on X-axis,
total Sales on Y-axis, one line per StoreType — highlights seasonal peaks."

## SQL Used
```sql
<the executed SQL>
```
---

Base every statement on the actual result data. Do not invent numbers.""",
    input_schema=InsightInput,
    tools=[],
)
