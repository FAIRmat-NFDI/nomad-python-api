# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: create, list, rotate, and revoke personal access tokens."""

from __future__ import annotations

import pathlib

import httpx
import pytest
from fixtures import FakeNomad
from fixtures.samples import PatStore


@pytest.fixture
def signed_in(central: FakeNomad, monkeypatch: pytest.MonkeyPatch) -> FakeNomad:
    """Central with a password sign-in: NOMAD gives a sign-in the tokens:* scopes."""
    reply = {'access_token': 'jwt', 'token_type': 'Bearer', 'expires_in': 300}
    central.route(
        'POST', '/auth/token', lambda request: httpx.Response(200, json=reply)
    )
    central.route('GET', '/users/me', {'user_id': 'U1', 'username': 'ada'})
    monkeypatch.setenv('NOMAD_USERNAME', 'ada')
    monkeypatch.setenv('NOMAD_PASSWORD', 'test-password')
    return central


def test_create_a_token(
    signed_in: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central = signed_in
    store = PatStore(central)
    # --8<-- [start:create]
    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.auth import PasswordCredential

    client = NomadClient(credential=PasswordCredential.from_env())  # your account
    issued = client.pats.create(
        'analysis on the cluster',
        [Scope.ENTRIES_READ, Scope.UPLOADS_READ],
        expires_in_days=30,
    )
    print(issued)
    # --8<-- [end:create]
    out = capsys.readouterr().out
    assert (
        "IssuedPat(id='pat-1', name='analysis on the cluster', token=<hidden>)" in out
    )
    page = pathlib.Path(__file__).parents[2] / 'docs' / 'how-to' / 'pats.md'
    assert out.strip() in page.read_text(encoding='utf-8')
    assert store.pats['pat-1']['scopes'] == ['entries:read', 'uploads:read']
    assert central.last.headers['Authorization'] == 'Bearer jwt'

    # --8<-- [start:use]
    worker = NomadClient(credential=issued.credential())  # signed in with the new token
    # --8<-- [end:use]
    worker.me()
    assert central.last.headers['Authorization'] == 'Bearer secret-1'

    # --8<-- [start:store]
    from pathlib import Path

    saved = Path('cluster-token.txt')
    saved.write_text(issued.raw_token())
    saved.chmod(0o600)  # on Linux and macOS: readable by you only
    # --8<-- [end:store]
    assert pathlib.Path('cluster-token.txt').read_text() == 'secret-1'
    client.close()
    worker.close()


def test_list_rotate_and_revoke(
    signed_in: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    store = PatStore(signed_in)
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import PasswordCredential

    client = NomadClient(credential=PasswordCredential.from_env())
    client.pats.create('analysis on the cluster', ['entries:read'])
    client.pats.create('laptop', ['entries:read', 'uploads:write'])
    # --8<-- [start:list]
    for pat in client.pats.list(state='active'):
        print(pat.id, pat.name, pat.scopes)
    # --8<-- [end:list]
    assert 'pat-2 laptop' in capsys.readouterr().out

    # --8<-- [start:rotate]
    new = client.pats.rotate('pat-1')  # the old token stops working
    print(new.pat.id)
    # --8<-- [end:rotate]
    assert 'pat-1' not in store.pats and new.raw_token() == 'secret-3'

    # --8<-- [start:revoke]
    client.pats.revoke('pat-2')
    # --8<-- [end:revoke]
    assert store.pats['pat-2']['revoked'] is True
    client.close()
