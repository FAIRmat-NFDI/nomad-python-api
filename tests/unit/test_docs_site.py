# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The docs site: every page is reachable from the navigation."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_page_is_in_the_navigation() -> None:
    config = (ROOT / 'mkdocs.yml').read_text(encoding='utf-8')
    listed = set(
        re.findall(
            r'^\s*-\s*(?:[^:\n]+:\s*)?([\w./-]+\.md)\s*$',
            config.split('\nnav:', 1)[1],
            re.MULTILINE,
        )
    )
    pages = {
        path.relative_to(ROOT / 'docs').as_posix()
        for path in (ROOT / 'docs').rglob('*.md')
    }
    assert pages - listed == set(), 'add these pages to nav: in mkdocs.yml'
    assert listed - pages == set(), 'nav: in mkdocs.yml lists pages that do not exist'
