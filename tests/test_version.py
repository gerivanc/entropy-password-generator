"""Checks that every file declaring the project version agrees."""

import re
from pathlib import Path

import pytest

from entropy_password_generator import __version__

ROOT = Path(__file__).resolve().parent.parent

# (file, pattern whose first match declares the current version)
DECLARATIONS = [
    ("pyproject.toml", r'^version = "([\d.]+)"'),
    ("entropy_password_generator/password_generator.py",
     r"^Version: ([\d.]+)$"),
    ("entropy_password_generator/password_generator.py",
     r'"Version: ([\d.]+)\\n"'),
    ("README.md", r"^# .*\(v([\d.]+)\)"),
    ("RELEASE.md", r"^# Release to .* v([\d.]+)"),
    ("CHANGELOG.md", r"^## \[([\d.]+)\]"),
    ("PASSWORDENTROPYCALCULATION.md", r"\*\*Project version:\*\* v([\d.]+)"),
]


@pytest.mark.parametrize("filename, pattern", DECLARATIONS)
def test_version_matches_package(filename, pattern):
    text = (ROOT / filename).read_text(encoding="utf-8")
    match = re.search(pattern, text, re.MULTILINE)
    assert match, f"No version declaration found in {filename}"
    assert match.group(1) == __version__
