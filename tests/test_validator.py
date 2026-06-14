"""Tests for aethon_schema_validator.validator."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from aethon_schema_validator.loader import clear_cache
from aethon_schema_validator.models import SchemaNotFoundError
from aethon_schema_validator.validator import (
    validate,
    validate_by_name,
    validate_file,
)

SIMPLE_SCHEMA: dict = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "test/simple/v1",
    "type": "object",
    "required": ["name", "age"],
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer", "minimum": 0},
    },
    "additionalProperties": False,
}


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    """Reset the loader cache before each test."""
    clear_cache()


@pytest.fixture()
def schema_file(tmp_path: Path) -> Path:
    """Write SIMPLE_SCHEMA to a temp file and return the path."""
    f = tmp_path / "schema.json"
    f.write_text(json.dumps(SIMPLE_SCHEMA))
    return f


@pytest.fixture()
def schemas_dir(tmp_path: Path) -> Path:
    """Create a named schema tree and return the root."""
    p = tmp_path / "simple" / "v1" / "schema.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps(SIMPLE_SCHEMA))
    return tmp_path


class TestValidate:
    """validate() tests."""

    def test_valid_data(self) -> None:
        """Returns valid=True for conforming data."""
        result = validate({"name": "Alice", "age": 30}, SIMPLE_SCHEMA)
        assert result.valid is True
        assert result.errors == []
        assert result.schema_id == "test/simple/v1"

    def test_missing_required_field(self) -> None:
        """Reports missing required fields."""
        result = validate({"name": "Alice"}, SIMPLE_SCHEMA)
        assert result.valid is False
        assert len(result.errors) == 1
        assert "'age' is a required property" in result.errors[0]

    def test_wrong_type(self) -> None:
        """Reports type mismatches."""
        result = validate({"name": "Alice", "age": "thirty"}, SIMPLE_SCHEMA)
        assert result.valid is False
        assert any("type" in e for e in result.errors)

    def test_multiple_errors(self) -> None:
        """Collects all errors, not just the first."""
        result = validate({}, SIMPLE_SCHEMA)
        assert result.valid is False
        assert len(result.errors) >= 2  # name and age both missing

    def test_additional_properties(self) -> None:
        """Reports unexpected properties when additionalProperties=False."""
        result = validate(
            {"name": "Alice", "age": 30, "extra": True}, SIMPLE_SCHEMA
        )
        assert result.valid is False
        assert any("additional" in e.lower() for e in result.errors)

    def test_schema_without_id(self) -> None:
        """schema_id is None when schema has no $id."""
        no_id = {"type": "object", "properties": {"x": {"type": "integer"}}}
        result = validate({"x": 1}, no_id)
        assert result.valid is True
        assert result.schema_id is None

    def test_error_path_formatting(self) -> None:
        """Nested errors include the JSON path."""
        nested_schema = {
            "type": "object",
            "properties": {
                "config": {
                    "type": "object",
                    "properties": {"port": {"type": "integer"}},
                }
            },
        }
        result = validate({"config": {"port": "abc"}}, nested_schema)
        assert result.valid is False
        assert any("$.config.port" in e for e in result.errors)


class TestValidateFile:
    """validate_file() tests."""

    def test_valid_data(self, schema_file: Path) -> None:
        """Loads schema from file and validates."""
        result = validate_file({"name": "Bob", "age": 25}, schema_file)
        assert result.valid is True

    def test_invalid_data(self, schema_file: Path) -> None:
        """Reports errors when data does not conform."""
        result = validate_file({"name": 123, "age": 25}, schema_file)
        assert result.valid is False

    def test_missing_schema_file(self, tmp_path: Path) -> None:
        """Raises SchemaNotFoundError for a non-existent file."""
        with pytest.raises(SchemaNotFoundError):
            validate_file({"x": 1}, tmp_path / "nope.json")


class TestValidateByName:
    """validate_by_name() tests."""

    def test_valid_data(self, schemas_dir: Path) -> None:
        """Resolves schema by name and validates."""
        result = validate_by_name(
            {"name": "Eve", "age": 42}, "simple", schemas_dir=schemas_dir
        )
        assert result.valid is True

    def test_invalid_data(self, schemas_dir: Path) -> None:
        """Reports errors via named schema resolution."""
        result = validate_by_name({}, "simple", schemas_dir=schemas_dir)
        assert result.valid is False

    def test_missing_schema_name(self, schemas_dir: Path) -> None:
        """Raises SchemaNotFoundError for unknown name."""
        with pytest.raises(SchemaNotFoundError):
            validate_by_name({"x": 1}, "unknown", schemas_dir=schemas_dir)

    def test_env_var_fallback(
        self, schemas_dir: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Resolves schemas_dir from AETHON_SCHEMAS_DIR env var."""
        monkeypatch.setenv("AETHON_SCHEMAS_DIR", str(schemas_dir))
        result = validate_by_name({"name": "Zoe", "age": 10}, "simple")
        assert result.valid is True


class TestValidateFixtureSchema:
    """Tests using the on-disk fixture schema."""

    def test_valid_payload_against_fixture(self, fixtures_dir: Path) -> None:
        """Valid data passes fixture schema validation."""
        result = validate_file(
            {"name": "Alice", "age": 30}, fixtures_dir / "test-event" / "v1" / "schema.json"
        )
        assert result.valid is True
        assert result.schema_id == "aethon/test-event/v1"

    def test_invalid_payload_against_fixture(self, fixtures_dir: Path) -> None:
        """Invalid data fails fixture schema validation with errors."""
        result = validate_file(
            {"name": "", "age": -1}, fixtures_dir / "test-event" / "v1" / "schema.json"
        )
        assert result.valid is False
        assert len(result.errors) >= 1

    def test_missing_field_against_fixture(self, fixtures_dir: Path) -> None:
        """Missing required field detected."""
        result = validate_file(
            {"name": "Bob"}, fixtures_dir / "test-event" / "v1" / "schema.json"
        )
        assert result.valid is False
        assert any("age" in e for e in result.errors)

    def test_extra_field_against_fixture(self, fixtures_dir: Path) -> None:
        """Additional properties rejected by fixture schema."""
        result = validate_file(
            {"name": "Eve", "age": 25, "extra": True},
            fixtures_dir / "test-event" / "v1" / "schema.json",
        )
        assert result.valid is False

    def test_type_mismatch_against_fixture(self, fixtures_dir: Path) -> None:
        """Type mismatch detected by fixture schema."""
        result = validate_file(
            {"name": "Alice", "age": "thirty"},
            fixtures_dir / "test-event" / "v1" / "schema.json",
        )
        assert result.valid is False
        assert any("type" in e for e in result.errors)
