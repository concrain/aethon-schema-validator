"""Schema loader — reads JSON Schema files from disk with caching.

Provides two entry points:

- :func:`load_schema` loads a schema by absolute or relative path.
- :func:`load_schema_by_name` resolves ``<name>/v<version>/schema.json``
  under a configurable schemas directory (default: ``AETHON_SCHEMAS_DIR``).

Schemas are cached in-process after the first load.  Call :func:`clear_cache`
to reset (useful in tests or after hot-reloading schema files).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from aethon_schema_validator.models import SchemaNotFoundError, SchemaParseError

_cache: dict[str, dict[str, Any]] = {}


def load_schema(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Load a JSON Schema from *path* and return the parsed dict.

    Results are cached by resolved absolute path so repeated calls for the
    same file skip disk I/O.

    Args:
        path: Filesystem path to a ``*.json`` schema file.
            May be relative (resolved against cwd) or absolute.

    Returns:
        The parsed JSON Schema as a dict.

    Raises:
        SchemaNotFoundError: *path* does not exist.
        SchemaParseError: *path* exists but contains invalid JSON.
    """
    resolved = str(Path(path).resolve())

    if resolved in _cache:
        return _cache[resolved]

    if not Path(resolved).is_file():
        raise SchemaNotFoundError(resolved)

    try:
        with open(resolved, encoding="utf-8") as fh:
            schema = json.load(fh)
    except json.JSONDecodeError as exc:
        raise SchemaParseError(resolved, str(exc)) from exc

    _cache[resolved] = schema
    return schema


def load_schema_by_name(
    name: str,
    version: str = "v1",
    schemas_dir: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    """Resolve and load a schema by logical name and version.

    The schema path is ``<schemas_dir>/<name>/<version>/schema.json``.

    Args:
        name: Schema name, e.g. ``"claude-call"``.
        version: Version directory, e.g. ``"v1"`` (default ``"v1"``).
        schemas_dir: Root directory containing schema subdirectories.
            When *None*, falls back to the ``AETHON_SCHEMAS_DIR`` env var.
            Raises :class:`SchemaNotFoundError` if neither is set.

    Returns:
        The parsed JSON Schema as a dict.

    Raises:
        SchemaNotFoundError: The resolved path does not exist or
            *schemas_dir* could not be determined.
        SchemaParseError: The file exists but contains invalid JSON.
    """
    base = _resolve_schemas_dir(schemas_dir)
    path = Path(base) / name / version / "schema.json"
    return load_schema(path)


def clear_cache() -> None:
    """Discard all cached schemas.

    Useful in tests or after modifying schema files on disk so subsequent
    :func:`load_schema` calls re-read from the filesystem.
    """
    _cache.clear()


def _resolve_schemas_dir(
    explicit: str | os.PathLike[str] | None,
) -> str:
    """Return the schemas directory from the explicit arg or env var.

    Args:
        explicit: Caller-provided schemas directory, or None.

    Returns:
        The resolved schemas directory path.

    Raises:
        SchemaNotFoundError: Neither *explicit* nor ``AETHON_SCHEMAS_DIR``
            is set.
    """
    if explicit is not None:
        return str(explicit)
    env = os.environ.get("AETHON_SCHEMAS_DIR")
    if env:
        return env
    raise SchemaNotFoundError(
        "schemas_dir not provided and AETHON_SCHEMAS_DIR is not set"
    )
