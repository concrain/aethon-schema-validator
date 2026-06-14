"""Schema validation — validate data dicts against JSON Schemas.

Three entry points at increasing convenience:

- :func:`validate` — validate against an already-loaded schema dict.
- :func:`validate_file` — validate against a schema at a filesystem path.
- :func:`validate_by_name` — validate against a schema resolved by name/version.

All return a :class:`~aethon_schema_validator.models.ValidationResult`.
"""

from __future__ import annotations

import os
from typing import Any

from jsonschema import Draft202012Validator

from aethon_schema_validator.loader import load_schema, load_schema_by_name
from aethon_schema_validator.models import ValidationResult


def validate(data: dict[str, Any], schema: dict[str, Any]) -> ValidationResult:
    """Validate *data* against a JSON Schema dict.

    Uses ``Draft202012Validator`` (JSON Schema 2020-12) and collects all
    errors rather than failing on the first one.

    Args:
        data: The data dict to validate.
        schema: A parsed JSON Schema dict.

    Returns:
        A :class:`ValidationResult` with ``valid=True`` when the data
        conforms, or ``valid=False`` with a list of human-readable error
        messages.
    """
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    if not errors:
        return ValidationResult(
            valid=True,
            errors=[],
            schema_id=schema.get("$id"),
        )
    return ValidationResult(
        valid=False,
        errors=[_format_error(e) for e in errors],
        schema_id=schema.get("$id"),
    )


def validate_file(
    data: dict[str, Any],
    schema_path: str | os.PathLike[str],
) -> ValidationResult:
    """Validate *data* against a schema loaded from *schema_path*.

    Combines :func:`~aethon_schema_validator.loader.load_schema` and
    :func:`validate` in one call.

    Args:
        data: The data dict to validate.
        schema_path: Filesystem path to a ``*.json`` schema file.

    Returns:
        A :class:`ValidationResult`.

    Raises:
        SchemaNotFoundError: *schema_path* does not exist.
        SchemaParseError: *schema_path* contains invalid JSON.
    """
    schema = load_schema(schema_path)
    return validate(data, schema)


def validate_by_name(
    data: dict[str, Any],
    name: str,
    version: str = "v1",
    schemas_dir: str | os.PathLike[str] | None = None,
) -> ValidationResult:
    """Validate *data* against a schema resolved by name and version.

    Combines :func:`~aethon_schema_validator.loader.load_schema_by_name`
    and :func:`validate` in one call.

    Args:
        data: The data dict to validate.
        name: Schema name, e.g. ``"claude-call"``.
        version: Version directory, e.g. ``"v1"`` (default ``"v1"``).
        schemas_dir: Root directory containing schema subdirectories.
            Falls back to ``AETHON_SCHEMAS_DIR`` env var when *None*.

    Returns:
        A :class:`ValidationResult`.

    Raises:
        SchemaNotFoundError: The resolved schema path does not exist or
            *schemas_dir* could not be determined.
        SchemaParseError: The schema file contains invalid JSON.
    """
    schema = load_schema_by_name(name, version, schemas_dir=schemas_dir)
    return validate(data, schema)


def _format_error(error: Any) -> str:
    """Format a single jsonschema ValidationError into a readable string.

    Args:
        error: A ``jsonschema.ValidationError`` instance.

    Returns:
        A string like ``"$.path.to.field: 'x' is not of type 'integer'"``
        or the bare message if the path is empty.
    """
    path = ".".join(str(p) for p in error.absolute_path)
    if path:
        return f"$.{path}: {error.message}"
    return error.message
