# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Signing in against a real NOMAD deployment, read-only (skipped unless NOMAD_TEST_PAT is set)."""

from __future__ import annotations

import os

import pytest

from nomad_python_api import NomadClient
from nomad_python_api.auth import PasswordCredential
from nomad_python_api.errors import AuthorizationError
from nomad_python_api.models import User


def test_me_is_the_tokens_account(client: NomadClient) -> None:
    me = client.me()
    assert isinstance(me, User) and me.user_id


def test_the_accounts_tokens_can_be_listed(client: NomadClient) -> None:
    # Listing needs tokens:read, which NOMAD never gives a personal access token.
    try:
        first = next(client.pats.list(page_size=1), None)  # one small request
    except AuthorizationError:
        pytest.skip('a personal access token cannot hold tokens:read (NOMAD rule)')
    assert first is None or first.id


def test_a_sign_in_lists_the_accounts_tokens() -> None:
    # NOMAD gives a sign-in the tokens:* scopes it never gives a personal access token.
    if not (os.environ.get('NOMAD_USERNAME') and os.environ.get('NOMAD_PASSWORD')):
        pytest.skip('NOMAD_USERNAME and NOMAD_PASSWORD are not set')
    with NomadClient(
        os.environ.get('NOMAD_TEST_URL'), credential=PasswordCredential.from_env()
    ) as signed_in:
        first = next(signed_in.pats.list(page_size=1), None)  # then one request
    assert first is None or first.id
