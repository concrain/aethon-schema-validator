"""Data models for schema validation results and errors.

Defines the core types returned and raised by the validator:
- ValidationResult: outcome of validating data against a JSON Schema
- SchemaNotFoundError: raised when a schema file cannot be located
- SchemaParseError: raised when a schema file contains invalid JSON
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Outcome of validating data against a JSON Schema.

    Args:
        valid: Whether the data passed validation.
        errors: Human-readable error messages from the validator.
            Empty when valid is True.
        schema_id: The ``$id`` field from the schema, if present.
            None when the schema does not declare an ``$id``.
    """

    valid: bool
    errors: list[str] = field(default_factory=list)
    schema_id: str | None = None


class SchemaNotFoundError(FileNotFoundError):
    """Raised when a schema file cannot be located on disk.

    Args:
        path: The filesystem path that was attempted.

    Attributes:
        path: The filesystem path that was attempted.
    """

    def __init__(self, path: str) -> None:
        self.path = path
        super().__init__(f"Schema not found: {path}")


class SchemaParseError(ValueError):
    """Raised when a schema file contains invalid JSON.

    Args:
        path: The filesystem path of the malformed schema.
        cause: The underlying parse error message.

    Attributes:
        path: The filesystem path of the malformed schema.
    """

    def __init__(self, path: str, cause: str) -> None:
        self.path = path
        super().__init__(f"Failed to parse schema {path}: {cause}")
