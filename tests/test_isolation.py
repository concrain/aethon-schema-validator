"""Isolation test — verify package has zero aethon sibling dependencies.

Story 2-4 (SS1.9): The package must be independently installable and testable
without any other aethon-* packages. This test verifies:
  1. No aethon-* imports in production source code
  2. No aethon-* dependencies in pyproject.toml
  3. No aethon-* dependencies in pixi.toml
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_PKG_DIR = Path(__file__).resolve().parent.parent
_SRC_DIR = _PKG_DIR / "src" / "aethon_schema_validator"
_SRC_FILES = sorted(_SRC_DIR.glob("*.py"))

# Pattern matches imports like:
#   import aethon_something
#   from aethon_something import ...
# but NOT:
#   from aethon_schema_validator import ...  (self-import is fine)
_SIBLING_IMPORT_RE = re.compile(
    r"^\s*(?:import|from)\s+aethon_(?!schema_validator\b)\w+",
    re.MULTILINE,
)


@pytest.mark.parametrize(
    "src_file",
    _SRC_FILES,
    ids=[f.name for f in _SRC_FILES],
)
def test_no_aethon_sibling_imports(src_file: Path) -> None:
    """Production code must not import any aethon-* sibling packages."""
    text = src_file.read_text(encoding="utf-8")
    matches = _SIBLING_IMPORT_RE.findall(text)
    assert not matches, (
        f"{src_file.name} imports aethon sibling package(s): {matches}"
    )


def test_no_aethon_deps_in_pyproject() -> None:
    """pyproject.toml must not depend on any aethon-* packages."""
    pyproject = _PKG_DIR / "pyproject.toml"
    text = pyproject.read_text(encoding="utf-8")
    # Look for aethon-* in dependencies list (but not self-reference)
    for line in text.splitlines():
        stripped = line.strip().strip('"').strip("'").strip(",")
        if stripped.startswith("aethon-") and "aethon-schema-validator" not in stripped:
            pytest.fail(
                f"pyproject.toml contains aethon sibling dependency: {line.strip()}"
            )


def test_no_aethon_deps_in_pixi() -> None:
    """pixi.toml must not depend on any aethon-* packages (except self)."""
    pixi = _PKG_DIR / "pixi.toml"
    text = pixi.read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("aethon-") and "aethon-schema-validator" not in stripped:
            pytest.fail(
                f"pixi.toml contains aethon sibling dependency: {stripped}"
            )


def test_package_is_self_contained() -> None:
    """Verify the package only depends on stdlib + jsonschema (no aethon siblings)."""
    pyproject = _PKG_DIR / "pyproject.toml"
    text = pyproject.read_text(encoding="utf-8")

    # Extract the dependencies section
    in_deps = False
    deps: list[str] = []
    for line in text.splitlines():
        if line.strip() == "dependencies = [":
            in_deps = True
            continue
        if in_deps:
            if line.strip() == "]":
                break
            dep = line.strip().strip('"').strip("'").strip(",")
            if dep:
                deps.append(dep)

    # Only jsonschema should be a runtime dependency
    for dep in deps:
        dep_name = dep.split(">=")[0].split("==")[0].split("<")[0].strip()
        assert dep_name in ("jsonschema",), (
            f"Unexpected runtime dependency: {dep_name}. "
            f"Package must only depend on jsonschema + stdlib."
        )
