"""Smoke tests — package imports and version string."""


def test_import() -> None:
    """Package is importable."""
    import aethon_schema_validator  # noqa: F401


def test_version() -> None:
    """Version is a non-empty string."""
    from aethon_schema_validator import __version__

    assert isinstance(__version__, str)
    assert __version__ == "0.1.0"
