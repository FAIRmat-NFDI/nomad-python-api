# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The clients the integration tests share: NOMAD_TEST_URL (default: NOMAD Central), NOMAD_TEST_PAT."""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

from nomad_python_api import NomadClient


@pytest.fixture
def client() -> Iterator[NomadClient]:
    with NomadClient(
        os.environ.get('NOMAD_TEST_URL'), credential=os.environ['NOMAD_TEST_PAT']
    ) as connected:
        yield connected


@pytest.fixture
def anonymous() -> Iterator[NomadClient]:
    """A client without a token, as for public routes: a token's scopes don't apply to it."""
    with NomadClient(os.environ.get('NOMAD_TEST_URL')) as connected:
        yield connected
