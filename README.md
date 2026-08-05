---
module: infra/sidecar/schema-validator
type: library
owner: god-node
depends: [infra/schemas]
consumers: [infra/sidecar/chassis]
---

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
from aethon_schema_validator import validate, ValidationResult

schema = {
    "type": "object",
    "properties": {
        "story_id": {"type": "string", "pattern": "^DEV-\\d+$"},
        "state": {"type": "string"},
    },
    "required": ["story_id", "state"],
}

result: ValidationResult = validate({"story_id": "DEV-042", "state": "in_progress"}, schema)
assert result.valid
```

## Public API

| Symbol | Type | Description |
|--------|------|-------------|
| `validate` | function | Validate a payload against a JSON Schema; returns `ValidationResult` |
| `ValidationResult` | dataclass | Result with `.valid` (bool) and `.errors` (list of error strings) |

## Error handling

| Scenario | Behavior |
|----------|----------|
| Payload conforms to schema | `validate()` returns `ValidationResult(valid=True, errors=[])` |
| Payload violates schema | `validate()` returns `ValidationResult(valid=False, errors=[...])` |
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
    C[aethon-chassis] -->|re-exports| A
    D[service consumers] -->|via chassis or direct| A
    E[aethon-state-machine] -.->|event validation| A
```

## References

- `graphify-out/GRAPH_REPORT.md` for the real dependency graph
