---
module: infra/sidecar/schema-validator
type: library
owner: god-node
depends: []
consumers: [infra/sidecar/chassis, infra/gitlab-pipeline]
related: [rules:rule:test-coverage-gates, knowledge:arch:service-contract]
last-verified: 2026-12-21T19:42:01Z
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

This package is part of the aethon sidecar family. Clone it beside the other packages with the one-command bootstrap in the [aethon-chassis README](https://github.com/concrain/aethon-chassis#workspace-layout), then add it to your `pixi.toml` as a path dependency:

```toml
[pypi-dependencies]
aethon-schema-validator = { path = "../schema-validator", editable = true }
```

Or take it through the chassis, which re-exports every sidecar from one install:

```toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Source: https://github.com/concrain/aethon-schema-validator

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
| `validate` | function | Validate a payload against a JSON Schema dict; returns `ValidationResult` |
| `validate_file` | function | Validate a payload against a schema loaded from a file path |
| `validate_by_name` | function | Validate a payload against a schema resolved by name/version from `AETHON_SCHEMAS_DIR` |
| `load_schema` | function | Load and cache a JSON Schema from a file path |
| `load_schema_by_name` | function | Resolve `<schemas_dir>/<name>/<version>/schema.json` and load it |
| `clear_cache` | function | Discard all cached schemas (useful in tests) |
| `ValidationResult` | dataclass | Result with `.valid` (bool), `.errors` (list of error strings), `.schema_id` (str or None) |
| `SchemaNotFoundError` | exception | Raised when a schema file or schemas directory cannot be located |
| `SchemaParseError` | exception | Raised when a schema file contains invalid JSON |

## Error handling

| Scenario | Behavior |
|----------|----------|
| Payload conforms to schema | `validate()` returns `ValidationResult(valid=True, errors=[])` |
| Payload violates schema | `validate()` returns `ValidationResult(valid=False, errors=[...])` |
| Schema file not found | `SchemaNotFoundError` raised from `load_schema` / `validate_file` / `validate_by_name` |
| Schema file contains invalid JSON | `SchemaParseError` raised from `load_schema` |
| `AETHON_SCHEMAS_DIR` not set (and no explicit dir) | `SchemaNotFoundError` raised from `validate_by_name` / `load_schema_by_name` |
| Invalid schema (malformed JSON Schema) | `jsonschema.SchemaError` propagates (caller bug) |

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
    D[gitlab-pipeline projector] -->|validate_by_name, direct import| A
    E[other chassis consumers] -->|via chassis| C
```

## References

- `graphify-out/GRAPH_REPORT.md` for the real dependency graph


Last verified: 2026-08-24

## License

MIT. See [LICENSE](LICENSE).
