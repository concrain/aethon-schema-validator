# aethon-schema-validator

JSON Schema validation for aethon event payloads and configuration.

## What breaks without this?

Without centralized schema validation, every service that produces or consumes events
writes its own ad-hoc validation logic. Schema drift between producers and consumers
causes silent data corruption. This package provides a single validation entry point
backed by JSON Schema, ensuring all payloads conform to their declared contract before
crossing a service boundary.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-schema-validator = { path = "../schema-validator", editable = true }
```

## Usage

```python
from aethon_schema_validator import validate, ValidationError

schema = {
    "type": "object",
    "properties": {
        "story_id": {"type": "string", "pattern": "^DEV-\\d+$"},
        "state": {"type": "string"},
    },
    "required": ["story_id", "state"],
}

# Validates or raises ValidationError
validate({"story_id": "DEV-042", "state": "in_progress"}, schema)
```

## Public API

| Symbol | Type | Description |
|--------|------|-------------|
| `validate` | function | Validate a payload against a JSON Schema; raises `ValidationError` on failure |
| `ValidationError` | exception | Raised when a payload does not conform to its schema |

## Error handling

| Scenario | Behavior |
|----------|----------|
| Payload conforms to schema | `validate()` returns `None` |
| Payload violates schema | `validate()` raises `ValidationError` with path and message |
| Invalid schema | `jsonschema.SchemaError` propagates (caller bug) |

## Configuration

| Aspect | Value |
|--------|-------|
| External dependencies | `jsonschema>=4.0` |
| Python version | `==3.13.*` |
| Package version | See `pyproject.toml` |

## Dependency graph

```mermaid
graph TD
    A[aethon-schema-validator] -->|depends on| B[jsonschema]
    C[aethon-chassis] -.->|future re-export| A
    D[service consumers] -->|via chassis or direct| A
    E[aethon-state-machine] -.->|event validation| A
```

## References

- `graphify-out/GRAPH_REPORT.md` for the real dependency graph
