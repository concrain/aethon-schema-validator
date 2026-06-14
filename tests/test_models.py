"""Tests for aethon_schema_validator.models."""

from __future__ import annotations

import pytest

from aethon_schema_validator.models import (
    SchemaNotFoundError,
    SchemaParseError,
    ValidationResult,
)


class TestValidationResult:
    """ValidationResult dataclass behaviour."""

    def test_valid_result_defaults(self) -> None:
        """A valid result has empty errors and no schema_id."""
        result = ValidationResult(valid=True)
        assert result.valid is True
        assert result.errors == []
        assert result.schema_id is None

    def test_invalid_result_with_errors(self) -> None:
        """An invalid result carries error messages."""
        errs = ["field 'x' is required", "type mismatch"]
        result = ValidationResult(valid=False, errors=errs)
        assert result.valid is False
        assert result.errors == errs

    def test_schema_id_preserved(self) -> None:
        """schema_id is stored when provided."""
        result = ValidationResult(valid=True, schema_id="aethon/foo/v1")
        assert result.schema_id == "aethon/foo/v1"

    def test_frozen(self) -> None:
        """ValidationResult is immutable."""
        result = ValidationResult(valid=True)
        with pytest.raises(AttributeError):
            result.valid = False  # type: ignore[misc]

    def test_equality(self) -> None:
        """Two results with the same fields are equal (dataclass default)."""
        a = ValidationResult(valid=True, errors=[], schema_id=None)
        b = ValidationResult(valid=True)
        assert a == b


class TestSchemaNotFoundError:
    """SchemaNotFoundError behaviour."""

    def test_is_file_not_found_error(self) -> None:
        """Subclasses FileNotFoundError for except-clause compatibility."""
        err = SchemaNotFoundError("/tmp/missing.json")
        assert isinstance(err, FileNotFoundError)

    def test_path_attribute(self) -> None:
        """Stores the attempted path."""
        err = SchemaNotFoundError("/tmp/missing.json")
        assert err.path == "/tmp/missing.json"

    def test_message(self) -> None:
        """Human-readable message includes the path."""
        err = SchemaNotFoundError("/tmp/missing.json")
        assert "missing.json" in str(err)


class TestSchemaParseError:
    """SchemaParseError behaviour."""

    def test_is_value_error(self) -> None:
        """Subclasses ValueError."""
        err = SchemaParseError("/tmp/bad.json", "Expecting value")
        assert isinstance(err, ValueError)

    def test_path_attribute(self) -> None:
        """Stores the schema path."""
        err = SchemaParseError("/tmp/bad.json", "Expecting value")
        assert err.path == "/tmp/bad.json"

    def test_message_includes_path_and_cause(self) -> None:
        """Human-readable message includes both path and cause."""
        err = SchemaParseError("/tmp/bad.json", "Expecting value")
        msg = str(err)
        assert "bad.json" in msg
        assert "Expecting value" in msg
