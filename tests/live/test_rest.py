# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Generated operations against a real NOMAD deployment, read-only (skipped unless NOMAD_TEST_PAT is set)."""

from __future__ import annotations

import os
from collections.abc import Iterator
from http import HTTPStatus

import pytest

from nomad_python_api import NomadClient
from nomad_python_api.api.info import get_info
from nomad_python_api.api.users import read_users_me
from nomad_python_api.models import InfoModel, User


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


def test_info_reads_as_nomads_model(anonymous: NomadClient) -> None:
    # Without a token: with one, NOMAD needs info:read, which a test token may lack.
    reply = get_info.sync_detailed(client=anonymous)
    assert (
        reply.status_code == HTTPStatus.OK
        and isinstance(reply.parsed, InfoModel)
        and reply.parsed.version
    )


def test_the_token_belongs_to_a_user(client: NomadClient) -> None:
    me = read_users_me.sync(
        client=client
    )  # NOMAD builds User at runtime; it is still NOMAD's class
    assert isinstance(me, User) and me.user_id
