"""Contract tests — validate every schema.json across the aethon schemas tree.

Discovers schema.json files under infra/schemas/ (9 schemas) and
infra/sidecar/schemas/ (6 schemas). For each schema, validates:
  1. The schema itself is valid JSON and parseable
  2. A known-good payload passes validation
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
    _REPO_ROOT / "infra" / "schemas",
    _REPO_ROOT / "infra" / "api" / "schemas",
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
    "cloud-event/v1": {
        "id": "abc-123",
        "source": "https://gitlab.com/concrain-system/aethon",
        "type": "com.gitlab.push",
        "specversion": "1.0",
        "subject": "DEV-042",
        "status": "received",
        "received_at": "2026-01-01T00:00:00Z",
    },
    "delegation-request/v1": {
        "story_id": "DEV-159",
        "title": "Test story",
        "description": "Test description",
        "acceptance_criteria": "AC-1: something",
        "state": "blocked",
        "escalation_reason": "worker failed",
        "retry_count": "3",
        "last_reason_code": "compile_error",
        "work_completed": "partial impl",
        "problems_outstanding": "build failure",
        "escalation_history": "[]",
        "last_triage_resolution": "",
        "branch_name": "feat/DEV-159-test",
        "mr_iid": "0",
    },
    "delegation-response/v1": {
        "story_id": "DEV-159",
        "resolution": "actionable",
        "action_description": "Fixed the build config",
    },
    "event-record/v1": {
        "event_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "StoryClosed",
        "story_id": "DEV-042",
        "timestamp": "2026-01-01T00:00:00Z",
        "version": 1,
        "payload": {},
    },
    "gitlab-webhook/v1": {
        "object_kind": "push",
        "project": {
            "id": 12345,
            "path_with_namespace": "concrain-system/aethon/board",
        },
    },
    "log-record/v1": {
        "timestamp": "2026-01-01T00:00:00Z",
        "level": "INFO",
        "service": "worker-consumer",
        "trace_id": "abc123",
        "message": "Story processed successfully",
    },
    "observability-module/v1": {
        "AETHON_OBSERVABILITY_DIR": "/Users/dev/aethon/infra/observability",
        "OTEL_EXPORTER_OTLP_ENDPOINT": "http://otel-collector:4317",
    },
    "rabbitmq-message/v1": {
        "schema_version": "1",
        "event_type": "Push Hook",
        "payload": {"object_kind": "push"},
        "enqueued_at": "2026-01-01T00:00:00Z",
        "trace_id": "abc123",
    },
    "worker-verdict/v2": {
        "pass": True,
        "reason_code": "unknown",
        "details": "All ACs satisfied",
        "ac_results": [{"ac_id": "AC-1", "satisfied": True}],
        "evidence": {"branch": "feat/DEV-042"},
    },
    "api-handshake/v1": {
        "timestamp": "2026-01-01T00:00:00Z",
        "service": "worker-consumer",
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
    "worker1-invocation/v1": {
        "story_id": "DEV-140",
        "issue_iid": 42,
        "branch_name": "feature/dev-140-something",
        "issue_title": "Implement feature X",
        "issue_description": "## ACs\n- AC-1: something",
        "service_repo": "concrain-system/aethon/infra/pipeline/worker-consumer",
        "mr_title": "Implement feature X",
        "trace_id": "abc123",
    },
}

# --- Known-bad payloads: violate required fields or types ---

_BAD_PAYLOADS: dict[str, dict[str, Any]] = {
    "cloud-event/v1": {"id": 123, "status": "invalid_status"},
    "delegation-request/v1": {"story_id": "DEV-159"},  # missing 13 required fields
    "delegation-response/v1": {"story_id": "DEV-159"},  # missing resolution, action_description
    "event-record/v1": {"event_type": "InvalidType", "version": -1},
    "gitlab-webhook/v1": {"object_kind": "invalid_kind"},  # missing project
    "log-record/v1": {"level": "INVALID_LEVEL"},  # missing required fields
    "observability-module/v1": {},  # missing required fields
    "rabbitmq-message/v1": {"schema_version": "99"},  # wrong const + missing fields
    "worker-verdict/v2": {"pass": "not-bool"},  # wrong type + missing fields
    "api-handshake/v1": {"outcome": "invalid_outcome"},  # wrong enum + missing fields
    "claude-call/v1": {"role": "invalid_role"},  # wrong enum + missing fields
    "heartbeat-result/v1": {"items_checked": -1},  # below minimum + missing fields
    "monitor-alert/v1": {"http_status": "not_an_int"},  # wrong type + missing fields
    "worker-verdict/v1": {"status": "invalid"},  # wrong enum + missing summary
    "worker1-invocation/v1": {"story_id": "invalid-format"},  # wrong pattern + missing fields
}


_ALL_SCHEMAS = _discover_schemas()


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
        if key not in _GOOD_PAYLOADS:
            pytest.skip(f"No good payload defined for {key}")
        schema = load_schema(schema_path)
        result = validate(_GOOD_PAYLOADS[key], schema)
        assert result.valid is True, (
            f"Good payload should pass for {key}: {result.errors}"
        )

    def test_bad_payload_fails(self, schema_path: Path) -> None:
        """A known-bad payload fails validation with at least one error."""
        key = _schema_id(schema_path)
        if key not in _BAD_PAYLOADS:
            pytest.skip(f"No bad payload defined for {key}")
        schema = load_schema(schema_path)
        result = validate(_BAD_PAYLOADS[key], schema)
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


def test_discovered_schema_count() -> None:
    """Verify we discovered the expected number of schemas (15 total)."""
    assert len(_ALL_SCHEMAS) == 15, (
        f"Expected 15 schemas, found {len(_ALL_SCHEMAS)}: "
        f"{[_schema_id(p) for p in _ALL_SCHEMAS]}"
    )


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
