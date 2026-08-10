"""JSON workflow validation: schema, DAG structure, and node checks."""

from __future__ import annotations

import json
from typing import Any

import jsonschema
import networkx as nx

from agent.constants import VALID_NODE_TYPES, WORKFLOW_JSON_SCHEMA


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

    def __repr__(self) -> str:
        status = "valid" if self.valid else "invalid"
        return f"ValidationResult({status}, errors={self.errors!r}, warnings={self.warnings!r})"


class WorkflowValidator:
    """Validate orbyt-flow workflow JSON for syntax, DAG integrity, and semantics."""

    def validate_syntax(self, workflow: dict[str, Any]) -> ValidationResult:
        """Validate workflow JSON against the expected JSON Schema."""

        errors: list[str] = []
        validator = jsonschema.Draft202012Validator(WORKFLOW_JSON_SCHEMA)

        for error in sorted(validator.iter_errors(workflow), key=str):
            path = ".".join(str(part) for part in error.path)
            location = path or "workflow"
            errors.append(f"{location}: {error.message}")

        return ValidationResult(valid=not errors, errors=errors)

    def validate_node_types(self, workflow: dict[str, Any]) -> ValidationResult:
        """Ensure all node types are supported by orbyt-flow."""

        errors: list[str] = []
        for node in workflow.get("nodes", []):
            node_id = node.get("id", "<unknown>")
            node_type = node.get("type")
            if node_type not in VALID_NODE_TYPES:
                errors.append(
                    f"nodes.{node_id}.type: unsupported node type '{node_type}'"
                )

        return ValidationResult(valid=not errors, errors=errors)

    def validate_connections(self, workflow: dict[str, Any]) -> ValidationResult:
        """Ensure all connection endpoints reference existing nodes."""

        node_ids = {node["id"] for node in workflow.get("nodes", []) if "id" in node}
        errors: list[str] = []

        for index, connection in enumerate(workflow.get("connections", [])):
            source = connection.get("from")
            target = connection.get("to")
            if source not in node_ids:
                errors.append(f"connections[{index}].from: unknown node '{source}'")
            if target not in node_ids:
                errors.append(f"connections[{index}].to: unknown node '{target}'")

        return ValidationResult(valid=not errors, errors=errors)

    def validate_dag(self, workflow: dict[str, Any]) -> ValidationResult:
        """Detect cycles in the workflow DAG."""

        graph = nx.DiGraph()
        node_ids = [node["id"] for node in workflow.get("nodes", []) if "id" in node]
        graph.add_nodes_from(node_ids)

        for connection in workflow.get("connections", []):
            graph.add_edge(connection.get("from"), connection.get("to"))

        errors: list[str] = []
        if not nx.is_directed_acyclic_graph(graph):
            try:
                cycle = nx.find_cycle(graph, orientation="original")
                cycle_nodes = [edge[0] for edge in cycle] + [cycle[0][0]]
                cycle_path = " -> ".join(cycle_nodes)
                errors.append(f"connections: cycle detected ({cycle_path})")
            except nx.NetworkXNoCycle:
                errors.append("connections: cycle detected")

        return ValidationResult(valid=not errors, errors=errors)

    def validate(self, workflow: dict[str, Any]) -> ValidationResult:
        """Run schema, node type, connection, and DAG validation."""

        checks = [
            self.validate_syntax(workflow),
            self.validate_node_types(workflow),
            self.validate_connections(workflow),
            self.validate_dag(workflow),
        ]

        errors: list[str] = []
        warnings: list[str] = []

        for result in checks:
            errors.extend(result.errors)
            warnings.extend(result.warnings)

        return ValidationResult(valid=not errors, errors=errors, warnings=warnings)


_validator = WorkflowValidator()


def _coerce_workflow(workflow: dict[str, Any] | str | bytes) -> dict[str, Any]:
    """Accept a workflow dict or JSON string/bytes."""

    if isinstance(workflow, (str, bytes)):
        try:
            parsed = json.loads(workflow)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid workflow JSON: {exc}") from exc
        if not isinstance(parsed, dict):
            raise ValueError("Workflow JSON must be an object")
        return parsed

    return workflow


def validate(workflow: dict[str, Any] | str | bytes) -> ValidationResult:
    """Module-level helper used by the orchestrator."""

    return _validator.validate(_coerce_workflow(workflow))
