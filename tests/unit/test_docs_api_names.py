"""The user documentation never shows removed APIs, and every included snippet section exists."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAGES = sorted([*(ROOT / "docs").rglob("*.md"), ROOT / "README.md"])

# APIs that were removed or renamed; the docs must use the replacements in parentheses.
REMOVED = {
    r"\barchive_as_model\b": "Entry.get(..., prefetch='*') and entry.archive.native",
    r"\bArchiveModelBinding\b": "inject a class or DataModelBinding with schema=",
    r"\b\w+_Archive\b": "the generated <name>_Data binding",
    r"schemas\.publish\(": "project.schemas.create(...)",
    r"\bCustomSection\b": "nomad.metainfo.MSection / EntryData",
}
SNIPPET = re.compile(r'--8<-- "([^":]+)(?::([\w-]+))?"')


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_removed_api_names(page):
    text = page.read_text(encoding="utf-8")
    found = [f"{pattern} (use {replacement})" for pattern, replacement in REMOVED.items()
             if re.search(pattern, text)]
    assert not found, f"{page.relative_to(ROOT)} mentions removed APIs: {found}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(ROOT)))
def test_included_snippet_sections_exist(page):
    missing = []
    for path, section in SNIPPET.findall(page.read_text(encoding="utf-8")):
        source = ROOT / path
        if not source.is_file():
            missing.append(path)
            continue
        if section:
            text = source.read_text(encoding="utf-8")
            if f"--8<-- [start:{section}]" not in text or f"--8<-- [end:{section}]" not in text:
                missing.append(f"{path}:{section}")
    assert not missing, f"{page.relative_to(ROOT)} includes missing snippets: {missing}"
