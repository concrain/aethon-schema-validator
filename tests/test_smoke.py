"""Smoke tests — package imports, version string, and public API surface."""

import aethon_schema_validator


def test_import() -> None:
    """Package is importable."""
    assert hasattr(aethon_schema_validator, "__version__")


def test_version() -> None:
    """Version is a non-empty string."""
    assert isinstance(aethon_schema_validator.__version__, str)
    assert aethon_schema_validator.__version__ == "0.1.0"


def test_all_public_symbols_exported() -> None:
    """All 9 public symbols are in __all__ and importable."""
    expected = {
        "validate",
        "validate_file",
        "validate_by_name",
        "load_schema",
        "load_schema_by_name",
        "clear_cache",
        "ValidationResult",
        "SchemaNotFoundError",
        "SchemaParseError",
    }
    assert set(aethon_schema_validator.__all__) == expected
    for name in expected:
        assert hasattr(aethon_schema_validator, name), f"{name} not importable"
