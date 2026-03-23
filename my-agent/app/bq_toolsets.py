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

"""Shared BigQuery toolset instances used by sub-agents."""

import google.auth
from google.adk.tools.bigquery import BigQueryCredentialsConfig, BigQueryToolset
from google.adk.tools.bigquery.config import BigQueryToolConfig, WriteMode

credentials, _ = google.auth.default()

_credentials_config = BigQueryCredentialsConfig(credentials=credentials)

_bq_tool_config = BigQueryToolConfig(
    write_mode=WriteMode.BLOCKED,       # read-only — no DDL/DML from agents
    max_query_result_rows=500,
)

# ── Schema exploration tools only ─────────────────────────────────────────────
schema_toolset = BigQueryToolset(
    credentials_config=_credentials_config,
    bigquery_tool_config=_bq_tool_config,
    tool_filter=[
        "list_dataset_ids",
        "get_dataset_info",
        "list_table_ids",
        "get_table_info",
    ],
)

# ── SQL execution tool only ───────────────────────────────────────────────────
execute_toolset = BigQueryToolset(
    credentials_config=_credentials_config,
    bigquery_tool_config=_bq_tool_config,
    tool_filter=["execute_sql"],
)
