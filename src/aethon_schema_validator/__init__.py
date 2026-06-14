"""aethon-schema-validator — JSON Schema validation for aethon event payloads and configuration."""

from aethon_schema_validator.loader import clear_cache, load_schema, load_schema_by_name
from aethon_schema_validator.models import (
    SchemaNotFoundError,
    SchemaParseError,
    ValidationResult,
)
from aethon_schema_validator.validator import validate, validate_by_name, validate_file

__version__ = "0.1.0"

__all__ = [
    "ValidationResult",
    "SchemaNotFoundError",
    "SchemaParseError",
    "clear_cache",
    "load_schema",
    "load_schema_by_name",
    "validate",
    "validate_by_name",
    "validate_file",
]
