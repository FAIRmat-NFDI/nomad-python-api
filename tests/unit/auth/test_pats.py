# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Personal access tokens: ``client.pats`` against a fake NOMAD that keeps tokens in memory."""

from __future__ import annotations

import json
import logging
import pickle
from typing import Any

import httpx
import pytest
from fixtures import FakeNomad, fake_client
from fixtures.samples import PatStore

from nomad_python_api import Scope
from nomad_python_api.auth import TokenCredential
from nomad_python_api.errors import ScopeNotAllowedError, WriteOutcomeUnknownError


@pytest.fixture
def store(fake_nomad: FakeNomad) -> PatStore:
    return PatStore(fake_nomad)


def test_create_returns_the_token_once_and_a_credential(
    fake_nomad: FakeNomad, store: PatStore
) -> None:
    pats = fake_client(fake_nomad).pats
    issued = pats.create('CI', [Scope.ENTRIES_READ, 'uploads:read'], expires_in_days=7)
    sent = json.loads(fake_nomad.last.content)
    assert sent == {
        'metadata': {
            'name': 'CI',
            'scopes': ['entries:read', 'uploads:read'],
            'description': None,
        },
        'expires_in_days': 7,
    }
    assert issued.pat.id == 'pat-1' and issued.raw_token() == 'secret-1'
    credential = issued.credential()
    assert credential.access_token() == 'secret-1' and credential.pat_id == 'pat-1'
    assert credential.granted_scopes == {Scope.ENTRIES_READ, Scope.UPLOADS_READ}


def test_the_new_token_signs_a_client_right_away(
    fake_nomad: FakeNomad, store: PatStore
) -> None:
    fake_nomad.route('GET', '/users/me', {'user_id': 'U1', 'username': 'ada'})
    issued = fake_client(fake_nomad).pats.create('CI', ['users:read'])
    fake_client(fake_nomad, credential=issued.credential()).me()
    assert fake_nomad.last.headers['Authorization'] == 'Bearer secret-1'


def test_list_pages_through_every_token(fake_nomad: FakeNomad, store: PatStore) -> None:
    pats = fake_client(fake_nomad).pats
    for number in range(5):
        pats.create(f'token {number}', ['entries:read'])
    names = [pat.name for pat in pats.list(state='active', page_size=2)]
    assert names == [f'token {number}' for number in range(5)]
    listed = [r for r in fake_nomad.requests if r.method == 'GET']
    assert [r.url.params['page'] for r in listed] == ['1', '2', '3']
    assert all(r.url.params['state'] == 'active' for r in listed)


def test_list_with_no_tokens_sends_one_request(
    fake_nomad: FakeNomad, store: PatStore
) -> None:
    assert list(fake_client(fake_nomad).pats.list()) == []
    assert len(fake_nomad.requests) == 1


def test_get_rotate_and_revoke(fake_nomad: FakeNomad, store: PatStore) -> None:
    pats = fake_client(fake_nomad).pats
    first = pats.create('CI', ['entries:read'])
    rotated = pats.rotate(first.pat.id)
    assert rotated.raw_token() == 'secret-2' and rotated.pat.name == 'CI'
    assert first.pat.id not in store.pats
    assert pats.get(rotated.pat.id).name == 'CI'
    assert pats.revoke(rotated.pat.id) is None
    assert fake_nomad.last.method == 'DELETE'
    assert store.pats[rotated.pat.id]['revoked'] is True


def test_the_secret_is_never_shown_logged_or_pickled(
    fake_nomad: FakeNomad, store: PatStore, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    issued = fake_client(fake_nomad).pats.create('CI', ['entries:read'])
    shown = [repr(issued), str(issued), repr(issued.credential()), caplog.text]
    assert issued.raw_token() == 'secret-1'
    assert not any('secret-1' in text for text in shown)
    assert repr(issued) == "IssuedPat(id='pat-1', name='CI', token=<hidden>)"
    with pytest.raises(TypeError, match='pickled'):
        pickle.dumps(issued)


def test_a_reply_that_does_not_match_is_an_unknown_outcome_without_the_secret(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route(
        'POST',
        '/auth/pats',
        httpx.Response(201, json={'pat': {'id': 1}, 'raw_token': 'secret-x'}),
    )
    with pytest.raises(WriteOutcomeUnknownError) as caught:  # the token may exist
        fake_client(fake_nomad).pats.create('CI', ['entries:read'])
    error = caught.value
    assert error.__cause__ is None and error.__context__ is None
    assert 'secret-x' not in repr(error) and 'secret-x' not in str(error)


def test_enforced_scopes_refuse_create_before_sending(
    fake_nomad: FakeNomad, store: PatStore
) -> None:
    reader = fake_client(fake_nomad, enforced_scopes={Scope.TOKENS_READ})
    list(reader.pats.list())
    with pytest.raises(ScopeNotAllowedError, match='tokens:create'):
        reader.pats.create('CI', ['entries:read'])
    assert [r.method for r in fake_nomad.requests] == ['GET']


@pytest.mark.parametrize(
    ('scopes', 'days', 'reason'),
    [
        (['tokens:read'], 30, 'not allowed to operate on PATs'),
        ([Scope.TOKENS_CREATE, 'entries:read'], 30, 'not allowed to operate on PATs'),
        ([], 30, 'At least one scope'),
        (['entries:fly'], 30, 'Invalid scopes'),
        (['entries:read'], 0, 'already expired'),
    ],
)
def test_nomads_rules_refuse_a_token_before_sending(
    fake_nomad: FakeNomad, store: PatStore, scopes: Any, days: int, reason: str
) -> None:
    # The same check NOMAD runs, nomad-lab's validate_creation, so nothing is sent.
    with pytest.raises(ValueError, match=reason):
        fake_client(fake_nomad).pats.create('CI', scopes, expires_in_days=days)
    assert fake_nomad.requests == []


def test_a_token_that_never_expires_is_left_to_the_deployment(
    fake_nomad: FakeNomad, store: PatStore
) -> None:
    fake_client(fake_nomad).pats.create('CI', ['entries:read'], expires_in_days=None)
    assert json.loads(fake_nomad.last.content)['expires_in_days'] is None


@pytest.mark.parametrize('scopes', ['entries:read', [42]])
def test_scopes_must_be_a_list_of_scopes(fake_nomad: FakeNomad, scopes: Any) -> None:
    with pytest.raises(TypeError, match='scopes'):
        fake_client(fake_nomad).pats.create('CI', scopes)
    assert not fake_nomad.requests


def test_page_size_must_be_positive(fake_nomad: FakeNomad) -> None:
    with pytest.raises(ValueError, match='page_size'):
        next(fake_client(fake_nomad).pats.list(page_size=0))


def test_granted_scopes_are_scope_members() -> None:
    with pytest.raises(TypeError, match='granted_scopes'):
        TokenCredential('t', granted_scopes=['entries:read'])  # ty: ignore[invalid-argument-type]
