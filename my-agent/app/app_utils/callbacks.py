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

"""Shared ADK callbacks."""

import logging
from typing import Any, Optional

from google.adk.tools import BaseTool
from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)


def log_tool_errors(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: dict,
) -> Optional[dict]:
    """Log tool results that contain errors."""
    if isinstance(tool_response, dict):
        error = tool_response.get("error") or tool_response.get("status") == "error"
        if error:
            logger.error(
                "Tool error | tool=%s args=%s error=%s",
                tool.name,
                args,
                tool_response.get("error", tool_response),
            )
    return None
