# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Signing in against a real NOMAD deployment, read-only (skipped unless NOMAD_TEST_PAT is set)."""

from __future__ import annotations

from nomad_python_api import NomadClient
from nomad_python_api.models import User


def test_me_is_the_tokens_account(client: NomadClient) -> None:
    me = client.me()
    assert isinstance(me, User) and me.user_id
