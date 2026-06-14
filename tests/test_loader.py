"""Tests for aethon_schema_validator.loader."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from aethon_schema_validator.loader import (
    clear_cache,
    load_schema,
    load_schema_by_name,
)
from aethon_schema_validator.models import SchemaNotFoundError, SchemaParseError


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    """Reset the loader cache before each test."""
    clear_cache()


@pytest.fixture()
def schemas_dir(tmp_path: Path) -> Path:
    """Create a temporary schemas directory with one schema."""
    schema_path = tmp_path / "test-event" / "v1" / "schema.json"
    schema_path.parent.mkdir(parents=True)
    schema_path.write_text(
        json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "$id": "aethon/test-event/v1",
                "type": "object",
                "required": ["name"],
                "properties": {"name": {"type": "string"}},
            }
        )
    )
    return tmp_path


class TestLoadSchema:
    """load_schema() tests."""

    def test_loads_valid_schema(self, schemas_dir: Path) -> None:
        """Loads and parses a valid JSON Schema file."""
        path = schemas_dir / "test-event" / "v1" / "schema.json"
        schema = load_schema(path)
        assert schema["$id"] == "aethon/test-event/v1"
        assert schema["type"] == "object"

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        """SchemaNotFoundError for a non-existent path."""
        with pytest.raises(SchemaNotFoundError):
            load_schema(tmp_path / "does-not-exist.json")

    def test_invalid_json_raises(self, tmp_path: Path) -> None:
        """SchemaParseError for a file with broken JSON."""
        bad = tmp_path / "bad.json"
        bad.write_text("{not valid json}")
        with pytest.raises(SchemaParseError):
            load_schema(bad)

    def test_caching(self, schemas_dir: Path) -> None:
        """Second call returns the same object (cache hit)."""
        path = schemas_dir / "test-event" / "v1" / "schema.json"
        first = load_schema(path)
        second = load_schema(path)
        assert first is second

    def test_clear_cache_forces_reload(self, schemas_dir: Path) -> None:
        """After clear_cache(), the schema is re-read from disk."""
        path = schemas_dir / "test-event" / "v1" / "schema.json"
        first = load_schema(path)
        clear_cache()
        second = load_schema(path)
        # Same content but different object after cache clear
        assert first == second
        assert first is not second


class TestLoadSchemaByName:
    """load_schema_by_name() tests."""

    def test_resolves_by_name_and_version(self, schemas_dir: Path) -> None:
        """Builds <dir>/<name>/<version>/schema.json correctly."""
        schema = load_schema_by_name("test-event", "v1", schemas_dir=schemas_dir)
        assert schema["$id"] == "aethon/test-event/v1"

    def test_default_version_is_v1(self, schemas_dir: Path) -> None:
        """Omitting version defaults to 'v1'."""
        schema = load_schema_by_name("test-event", schemas_dir=schemas_dir)
        assert schema["$id"] == "aethon/test-event/v1"

    def test_missing_name_raises(self, schemas_dir: Path) -> None:
        """SchemaNotFoundError when the name subdirectory is absent."""
        with pytest.raises(SchemaNotFoundError):
            load_schema_by_name("no-such-schema", schemas_dir=schemas_dir)

    def test_env_var_fallback(
        self, schemas_dir: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Falls back to AETHON_SCHEMAS_DIR when schemas_dir is None."""
        monkeypatch.setenv("AETHON_SCHEMAS_DIR", str(schemas_dir))
        schema = load_schema_by_name("test-event")
        assert schema["$id"] == "aethon/test-event/v1"

    def test_no_dir_no_env_raises(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """SchemaNotFoundError when neither arg nor env var is set."""
        monkeypatch.delenv("AETHON_SCHEMAS_DIR", raising=False)
        with pytest.raises(SchemaNotFoundError):
            load_schema_by_name("test-event")


class TestLoadSchemaFixture:
    """Tests using the on-disk fixture schema."""

    def test_loads_fixture_schema(self, fixtures_dir: Path) -> None:
        """Loads the fixture schema from tests/fixtures/."""
        schema = load_schema(fixtures_dir / "test-event" / "v1" / "schema.json")
        assert schema["$id"] == "aethon/test-event/v1"
        assert schema["type"] == "object"
        assert "name" in schema["properties"]

    def test_load_by_name_from_fixtures(self, fixtures_dir: Path) -> None:
        """load_schema_by_name resolves fixture schema correctly."""
        schema = load_schema_by_name("test-event", schemas_dir=fixtures_dir)
        assert schema["$id"] == "aethon/test-event/v1"
        assert "age" in schema["required"]


class TestClearCache:
    """clear_cache() tests."""

    def test_clear_is_idempotent(self) -> None:
        """Calling clear_cache() on an empty cache is safe."""
        clear_cache()
        clear_cache()  # no error
