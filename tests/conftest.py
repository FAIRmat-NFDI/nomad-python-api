# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Shared test setup: markers per folder, the live-test switch, and the fake NOMAD fixture."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fakes import FakeNomad

HERE = Path(__file__).parent


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Mark tests by folder, and skip live tests unless a NOMAD token is configured."""
    no_token = pytest.mark.skip(
        reason='live test: set NOMAD_TEST_PAT (and NOMAD_TEST_URL) to run it'
    )
    for item in items:
        folder = Path(item.path).relative_to(HERE).parts[0]
        if folder in ('docs', 'live'):
            item.add_marker(getattr(pytest.mark, folder))
        if item.get_closest_marker('live') and not os.environ.get('NOMAD_TEST_PAT'):
            item.add_marker(no_token)


@pytest.fixture
def fake_nomad() -> FakeNomad:
    """A fresh stand-in NOMAD deployment (see ``tests/fakes/nomad.py``)."""
    return FakeNomad()
