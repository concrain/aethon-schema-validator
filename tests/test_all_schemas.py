"""Contract tests — validate every schema.json across the aethon schemas tree.

Discovers every schema.json under infra/sidecar/schemas/, the one schema home.
For each schema, validates:
  1. The schema itself is valid JSON and parseable
  2. A known-good payload passes validation: the `example.json` beside the schema, or the table below
  3. A known-bad payload (empty dict) fails validation (where the schema has required fields)

Excludes:
  - pipeline-transitions YAML (not a JSON Schema)
  - .pixi/ directories (installed package internals)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from aethon_schema_validator.loader import clear_cache, load_schema
from aethon_schema_validator.validator import validate

# Resolve the two schema directories relative to the repo root
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
_SCHEMA_DIRS = [
    _REPO_ROOT / "infra" / "sidecar" / "schemas",
]


def _discover_schemas() -> list[Path]:
    """Find all schema.json files, excluding .pixi and pipeline-transitions."""
    schemas: list[Path] = []
    for d in _SCHEMA_DIRS:
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("schema.json")):
            # Skip installed package internals
            if ".pixi" in str(p):
                continue
            # Skip pipeline-transitions (YAML, not JSON Schema)
            if "pipeline-transitions" in str(p):
                continue
            schemas.append(p)
    return schemas


def _schema_id(path: Path) -> str:
    """Generate a test ID from the schema path, e.g. 'cloud-event/v1'."""
    parts = path.relative_to(path.parent.parent.parent).parts
    return "/".join(parts[:-1])  # drop "schema.json"


# --- Known-good payloads for each schema ---

_GOOD_PAYLOADS: dict[str, dict[str, Any]] = {
    "api-handshake/v1": {
        "timestamp": "2026-01-01T00:00:00Z",
        "service": "gitlab-projection",
        "operation": "apply_label",
        "resource_id": "42",
        "expected_state": "labels contains Verified",
        "outcome": "ok",
        "attempts": 1,
    },
    "claude-call/v1": {
        "timestamp": "2026-01-01T00:00:00Z",
        "service": "manager",
        "role": "manager",
        "model": "claude-sonnet-4-6",
        "outcome": "ok",
        "circuit_state": "closed",
    },
    "heartbeat-result/v1": {
        "items_checked": 5,
        "actions_taken": 2,
        "errors": 0,
    },
    "monitor-alert/v1": {
        "story_id": "DEV-042",
        "error_class": "429_rate_limit",
        "http_status": 429,
        "error_body_excerpt": "Rate limit exceeded",
        "ci_log_tail": "",
        "label_events": [],
        "suggested_triage": "Retry after backoff",
    },
    "worker-verdict/v1": {
        "status": "success",
        "summary": "All tests pass",
    },
    "openobserve-dashboard/v5": json.loads((Path(__file__).parent / "fixtures" / "openobserve-dashboard-v5.json").read_text()),
}


# --- Known-bad payloads: violate required fields or types ---

_BAD_PAYLOADS: dict[str, dict[str, Any]] = {
    "api-handshake/v1": {"outcome": "invalid_outcome"},  # wrong enum + missing fields
    "claude-call/v1": {"role": "invalid_role"},  # wrong enum + missing fields
    "heartbeat-result/v1": {"items_checked": -1},  # below minimum + missing fields
    "monitor-alert/v1": {"http_status": "not_an_int"},  # wrong type + missing fields
    "worker-verdict/v1": {"status": "invalid"},  # wrong enum + missing summary
    "openobserve-dashboard/v5": {"version": 4, "title": "x"},  # wrong const + missing tabs
}


_ALL_SCHEMAS = _discover_schemas()


def _good_payload(schema_path: Path) -> dict[str, Any] | None:
    example = schema_path.with_name("example.json")
    examples = sorted(schema_path.with_name("examples").glob("*.json"))
    if example.exists():
        return json.loads(example.read_text())
    if examples:
        return json.loads(examples[0].read_text())
    return _GOOD_PAYLOADS.get(_schema_id(schema_path))


def _bad_payload(schema_path: Path) -> dict[str, Any] | None:
    schema = json.loads(schema_path.read_text())
    if "event_type" in schema.get("properties", {}):
        return {"event_type": schema_path.parent.parent.name, "not_a_field": "x"}
    return _BAD_PAYLOADS.get(_schema_id(schema_path))


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    """Reset the loader cache before each test."""
    clear_cache()


@pytest.mark.parametrize(
    "schema_path",
    _ALL_SCHEMAS,
    ids=[_schema_id(p) for p in _ALL_SCHEMAS],
)
class TestSchemaContract:
    """Contract tests for every schema.json in the repo."""

    def test_schema_is_valid_json(self, schema_path: Path) -> None:
        """The schema file contains valid JSON."""
        text = schema_path.read_text(encoding="utf-8")
        schema = json.loads(text)
        assert isinstance(schema, dict)
        assert "type" in schema or "$ref" in schema, (
            f"Schema {schema_path} must declare a 'type' or '$ref'"
        )

    def test_schema_loads_without_error(self, schema_path: Path) -> None:
        """load_schema() successfully loads and caches the schema."""
        schema = load_schema(schema_path)
        assert isinstance(schema, dict)

    def test_good_payload_passes(self, schema_path: Path) -> None:
        """A known-good payload validates successfully."""
        key = _schema_id(schema_path)
        payload = _good_payload(schema_path)
        assert payload is not None, f"No good payload for {key}: add example.json beside the schema"
        schema = load_schema(schema_path)
        result = validate(payload, schema)
        assert result.valid is True, (
            f"Good payload should pass for {key}: {result.errors}"
        )

    def test_bad_payload_fails(self, schema_path: Path) -> None:
        """A known-bad payload fails validation with at least one error."""
        key = _schema_id(schema_path)
        payload = _bad_payload(schema_path)
        if payload is None:
            pytest.skip(f"No bad payload defined for {key}")
        schema = load_schema(schema_path)
        result = validate(payload, schema)
        assert result.valid is False, (
            f"Bad payload should fail for {key}"
        )
        assert len(result.errors) >= 1

    def test_empty_dict_reports_missing_required(self, schema_path: Path) -> None:
        """An empty dict fails when the schema has required fields."""
        schema = load_schema(schema_path)
        required = schema.get("required", [])
        if not required:
            pytest.skip("Schema has no required fields")
        result = validate({}, schema)
        assert result.valid is False
        assert len(result.errors) >= 1


@pytest.mark.parametrize(
    "schema_path",
    _ALL_SCHEMAS,
    ids=[_schema_id(p) for p in _ALL_SCHEMAS],
)
def test_schema_has_description(schema_path: Path) -> None:
    """Every schema should have a description field for documentation."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    assert "description" in schema or "title" in schema, (
        f"Schema {schema_path} should have a title or description"
    )


def test_every_schema_has_a_good_payload() -> None:
    missing = [_schema_id(p) for p in _ALL_SCHEMAS if _good_payload(p) is None]
    assert not missing, f"schemas without example.json or a table row: {missing}"


def test_all_good_payloads_have_schemas() -> None:
    """Every good payload key maps to a discovered schema."""
    discovered_ids = {_schema_id(p) for p in _ALL_SCHEMAS}
    for key in _GOOD_PAYLOADS:
        assert key in discovered_ids, (
            f"Good payload key '{key}' does not match any discovered schema"
        )


def test_all_bad_payloads_have_schemas() -> None:
    """Every bad payload key maps to a discovered schema."""
    discovered_ids = {_schema_id(p) for p in _ALL_SCHEMAS}
    for key in _BAD_PAYLOADS:
        assert key in discovered_ids, (
            f"Bad payload key '{key}' does not match any discovered schema"
        )
