"""Shared constants for workflow generation and validation."""

VALID_NODE_TYPES = frozenset(
    {
        "http_request",
        "if",
        "switch",
        "for_each",
        "set_variable",
        "llm_call",
        "send_telegram",
        "send_email",
        "run_js",
        "run_script",
        "script",
        "wait",
        "log",
        "sub_workflow",
        "stop",
    }
)

VALID_TRIGGER_TYPES = frozenset({"manual", "schedule", "webhook"})

RAG_RELEVANCE_THRESHOLD = 0.7
MAX_VALIDATION_ATTEMPTS = 5

WORKFLOW_JSON_SCHEMA: dict = {
    "type": "object",
    "required": ["id", "name", "trigger", "nodes", "connections"],
    "additionalProperties": True,
    "properties": {
        "id": {"type": "string", "minLength": 1},
        "name": {"type": "string", "minLength": 1},
        "trigger": {
            "type": "object",
            "required": ["type"],
            "properties": {
                "type": {"type": "string", "enum": sorted(VALID_TRIGGER_TYPES)},
                "cron": {"type": "string"},
                "tz": {"type": "string"},
                "path": {"type": "string"},
            },
        },
        "nodes": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["id", "type", "config"],
                "properties": {
                    "id": {"type": "string", "minLength": 1},
                    "type": {"type": "string", "minLength": 1},
                    "name": {"type": "string"},
                    "config": {"type": "object"},
                },
            },
        },
        "connections": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["from", "to"],
                "properties": {
                    "from": {"type": "string", "minLength": 1},
                    "to": {"type": "string", "minLength": 1},
                },
            },
        },
    },
}
