# aethon-schema-validator

A stateless JSON Schema validation entry point for event payloads and config: validate against a dict, a file, or a versioned schema resolved by name. Results come back as data, not exceptions. Schemas are cached after first load.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![pixi](https://img.shields.io/badge/built%20with-pixi-yellow) ![MIT](https://img.shields.io/badge/license-MIT-green)

## What this solves

A producer and a consumer that each validate "their way" drift apart quietly until a field goes missing in production. Putting one validation call at every service boundary, pointed at one schema directory laid out by name and version, means the contract is checked the same way on both sides and a schema change is a file change.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-schema-validator = { path = "../schema-validator", editable = true }
```

Part of the [aethon sidecar family](https://github.com/concrain/aethon-chassis); the chassis README has a one-command bootstrap that clones every package into the expected layout. Depends on `jsonschema>=4`.

## Quick start

```python
from aethon_schema_validator import validate, validate_by_name

schema = {
    "type": "object",
    "properties": {"order_id": {"type": "string"}, "state": {"type": "string"}},
    "required": ["order_id", "state"],
}
result = validate({"order_id": "A-42", "state": "paid"}, schema)
result.valid          # True
result.errors         # [] or a list of human-readable strings

# Schemas laid out as <dir>/<name>/<version>/schema.json
result = validate_by_name(payload, "order_paid", "v1", schemas_dir="schemas/")
```

`schemas_dir` defaults to the `AETHON_SCHEMAS_DIR` environment variable.

## How it works

```mermaid
flowchart TD
    call["validate_by_name(payload, name, version)"] --> path["schemas_dir / name / version / schema.json"]
    path --> cache{cached?}
    cache -- no --> load[read + parse JSON] --> cache2[store in cache]
    cache -- yes --> v
    cache2 --> v["jsonschema.validate"]
    v -- conforms --> ok["ValidationResult(valid=True)"]
    v -- violations --> bad["ValidationResult(valid=False, errors=[…])"]
```

Validation failures are a *result*, so a consumer can log, dead-letter or count them without a `try/except`. Only infrastructure problems (file missing, JSON unparsable) raise.

## API

| Symbol | Kind | Notes |
|---|---|---|
| `validate(payload, schema)` | function | schema is a dict |
| `validate_file(payload, path)` | function | schema loaded (and cached) from a file |
| `validate_by_name(payload, name, version, schemas_dir=None)` | function | resolves `<dir>/<name>/<version>/schema.json` |
| `load_schema(path)` / `load_schema_by_name(name, version, schemas_dir=None)` | functions | load and cache without validating |
| `clear_cache()` | function | drop cached schemas (tests) |
| `ValidationResult` | dataclass | `valid: bool`, `errors: list[str]`, `schema_id: str \| None` |
| `SchemaNotFoundError` | exception | file or schemas directory not found; also when no `schemas_dir` is given and the env var is unset |
| `SchemaParseError` | exception | schema file is not valid JSON |

A schema that is itself invalid JSON Schema raises `jsonschema.SchemaError`; that is a bug in the schema, not in the payload.

## Development

```bash
pixi install
pixi run test        # pytest, coverage gate
pixi run lint        # ruff
pixi run typecheck   # pyright
```

## License

MIT. See [LICENSE](LICENSE).
