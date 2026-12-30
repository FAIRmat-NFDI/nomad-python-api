# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Generated operations against a real NOMAD deployment, read-only (skipped unless NOMAD_TEST_PAT is set)."""

from __future__ import annotations

from http import HTTPStatus

from nomad_python_api import NomadClient
from nomad_python_api.api.info import get_info
from nomad_python_api.api.users import read_users_me
from nomad_python_api.models import InfoModel, User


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
