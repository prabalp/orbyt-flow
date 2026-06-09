"""JSON workflow validation: schema, DAG structure, and LLM judge."""

from __future__ import annotations

from typing import Any


class ValidationResult:
    """Outcome of workflow validation."""

    def __init__(
        self,
        *,
        valid: bool,
        errors: list[str] | None = None,
        warnings: list[str] | None = None,
    ) -> None:
        self.valid = valid
        self.errors = errors or []
        self.warnings = warnings or []


class WorkflowValidator:
    """Validate orbyt-flow workflow JSON for syntax, DAG integrity, and semantics."""

    def validate_syntax(self, workflow: dict[str, Any]) -> ValidationResult:
        """Validate workflow JSON against the expected JSON Schema."""

        raise NotImplementedError

    def validate_dag(self, workflow: dict[str, Any]) -> ValidationResult:
        """Detect cycles and unreachable nodes in the workflow DAG."""

        raise NotImplementedError

    async def validate_with_llm(
        self,
        workflow: dict[str, Any],
        *,
        user_intent: str,
    ) -> ValidationResult:
        """Use an LLM judge to assess workflow quality against user intent."""

        raise NotImplementedError

    async def validate(
        self,
        workflow: dict[str, Any],
        *,
        user_intent: str,
    ) -> ValidationResult:
        """Run all validation stages and aggregate results."""

        raise NotImplementedError
