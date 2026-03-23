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

"""Shared project-level configuration resolved from ADC at import time."""

import os

import google.auth

_, _detected_project = google.auth.default()

# GOOGLE_CLOUD_PROJECT env var takes precedence (useful in CI / Agent Engine)
project_id: str = os.environ.get("GOOGLE_CLOUD_PROJECT") or _detected_project
