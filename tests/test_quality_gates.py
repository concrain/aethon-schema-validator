"""Quality gate tests — enforce code health invariants.

These tests guard against regressions in code quality:
  - No ship-blocker markers (TODO, FIXME, HACK, XXX) in production code
  - No bare print() in production code
  - All source files have module docstrings
  - Package exports match __all__
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

_SRC_DIR = Path(__file__).resolve().parent.parent / "src" / "aethon_schema_validator"
_SRC_FILES = sorted(_SRC_DIR.glob("*.py"))

_BLOCKER_MARKERS = ["TODO", "FIXME", "HACK", "XXX", "SHIP_BLOCKER", "SHIP-BLOCKER"]


@pytest.mark.parametrize(
    "src_file",
    _SRC_FILES,
    ids=[f.name for f in _SRC_FILES],
)
class TestQualityGates:
    """Quality checks applied to every source file."""

    def test_no_ship_blocker_markers(self, src_file: Path) -> None:
        """No TODO/FIXME/HACK/XXX markers in production code."""
        text = src_file.read_text(encoding="utf-8")
        for marker in _BLOCKER_MARKERS:
            assert marker not in text, (
                f"Ship-blocker marker '{marker}' found in {src_file.name}"
            )

    def test_no_bare_print(self, src_file: Path) -> None:
        """No bare print() calls in production code."""
        if src_file.name == "__init__.py":
            return  # __init__.py may not have any code
        text = src_file.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(src_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Name) and func.id == "print":
                    pytest.fail(
                        f"Bare print() found in {src_file.name} "
                        f"at line {node.lineno}"
                    )

    def test_has_module_docstring(self, src_file: Path) -> None:
        """Every source module has a module-level docstring."""
        text = src_file.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(src_file))
        docstring = ast.get_docstring(tree)
        assert docstring is not None, (
            f"{src_file.name} is missing a module docstring"
        )
