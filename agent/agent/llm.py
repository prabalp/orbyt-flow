"""Gemini API integration via the Google Gen AI SDK."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from google import genai
from google.genai import types

from core.config import get_settings

logger = logging.getLogger(__name__)

WORKFLOW_SYSTEM_PROMPT = """You are an expert orbyt-flow workflow architect.
Return ONLY valid JSON for an orbyt-flow workflow. Do not include markdown fences or commentary.

The JSON must follow this schema:
{
  "id": "uuid string",
  "name": "string",
  "trigger": {"type": "manual|schedule|webhook", "cron": "optional", "tz": "optional", "path": "optional"},
  "nodes": [{"id": "string", "type": "string", "name": "string", "config": {}}],
  "connections": [{"from": "nodeId", "to": "nodeId"}]
}

Valid node types:
http_request, if, switch, for_each, set_variable, llm_call, send_telegram, send_email,
run_js, run_script, script, wait, log, sub_workflow, stop

Rules:
- Use snake_case node ids
- Every connection must reference existing node ids
- The graph must be acyclic
- Prefer small, composable workflows
- Use config fields appropriate to each node type
"""

FIX_WORKFLOW_SYSTEM_PROMPT = """You fix invalid orbyt-flow workflow JSON.
Return ONLY corrected JSON with the same schema. Do not include markdown fences or commentary.
"""

CREDENTIALS_SYSTEM_PROMPT = """You analyze orbyt-flow workflow JSON and identify external credentials required.
Return ONLY JSON array:
[{"service": "slack", "type": "oauth"}, {"service": "openai", "type": "api_key"}]

Use type "oauth" for OAuth services and "api_key" for API key services.
Return [] if no credentials are needed.
"""


def _extract_json(text: str) -> Any:
    """Extract JSON object or array from an LLM response."""

    stripped = text.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        return json.loads(stripped)

    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", stripped)
    if fence_match:
        return json.loads(fence_match.group(1))

    object_match = re.search(r"(\{[\s\S]*\})", stripped)
    if object_match:
        return json.loads(object_match.group(1))

    array_match = re.search(r"(\[[\s\S]*\])", stripped)
    if array_match:
        return json.loads(array_match.group(1))

    raise ValueError("No JSON found in LLM response")


class LLMClient:
    """Wrapper around Google Gemini for agent reasoning and generation."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        settings = get_settings()
        self._api_key = api_key or settings.gemini_api_key
        self._model = model or settings.llm_model
        self._client: genai.Client | None = None

    async def connect(self) -> None:
        """Initialize the Gemini client."""

        if not self._api_key:
            raise RuntimeError(
                "GEMINI_API_KEY (or GOOGLE_API_KEY) is not configured"
            )

        self._client = genai.Client(api_key=self._api_key)

    async def _generate(
        self,
        *,
        system: str,
        user_prompt: str,
        model: str | None = None,
        max_tokens: int = 4096,
    ) -> str:
        if self._client is None:
            await self.connect()

        assert self._client is not None

        response = await self._client.aio.models.generate_content(
            model=model or self._model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system,
                max_output_tokens=max_tokens,
                temperature=0.2,
            ),
        )

        text = response.text
        if not text:
            raise ValueError("Gemini returned an empty response")

        return text.strip()


async def generate_workflow(query: str, context: str) -> dict[str, Any]:
    """Generate an orbyt-flow workflow JSON from a user query and RAG context."""

    client = LLMClient()
    prompt = (
        f"User request:\n{query}\n\n"
        f"Reference context:\n{context or 'No reference context available.'}\n\n"
        "Generate the workflow JSON now."
    )
    raw = await client._generate(system=WORKFLOW_SYSTEM_PROMPT, user_prompt=prompt)
    workflow = _extract_json(raw)
    if not isinstance(workflow, dict):
        raise ValueError("LLM did not return a workflow object")
    return workflow


async def fix_workflow(
    workflow: dict[str, Any],
    errors: list[str],
    query: str,
) -> dict[str, Any]:
    """Ask Gemini to repair an invalid workflow JSON."""

    client = LLMClient()
    prompt = (
        f"Original user request:\n{query}\n\n"
        f"Validation errors:\n" + "\n".join(f"- {error}" for error in errors) + "\n\n"
        f"Invalid workflow JSON:\n{json.dumps(workflow, indent=2)}\n\n"
        "Return corrected workflow JSON."
    )
    raw = await client._generate(system=FIX_WORKFLOW_SYSTEM_PROMPT, user_prompt=prompt)
    fixed = _extract_json(raw)
    if not isinstance(fixed, dict):
        raise ValueError("LLM did not return a workflow object")
    return fixed


async def detect_required_credentials(workflow: dict[str, Any]) -> list[dict[str, str]]:
    """Detect external credentials required by a workflow."""

    client = LLMClient()
    prompt = (
        "Analyze this workflow and list required credentials:\n"
        f"{json.dumps(workflow, indent=2)}"
    )
    raw = await client._generate(system=CREDENTIALS_SYSTEM_PROMPT, user_prompt=prompt)
    credentials = _extract_json(raw)
    if not isinstance(credentials, list):
        raise ValueError("LLM did not return a credentials array")

    normalized: list[dict[str, str]] = []
    for item in credentials:
        if not isinstance(item, dict):
            continue
        service = item.get("service")
        cred_type = item.get("type")
        if isinstance(service, str) and isinstance(cred_type, str):
            normalized.append({"service": service, "type": cred_type})

    return normalized
