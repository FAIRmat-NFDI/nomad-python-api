# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: keep a notebook read-only, with enforced scopes and a read-only token."""

from __future__ import annotations

import pathlib

import httpx
import pytest
from fixtures import FakeNomad
from fixtures.samples import PatStore, dataset

PAGE = pathlib.Path(__file__).parents[2] / 'docs' / 'how-to' / 'read-only.md'


def test_a_read_only_client(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('GET', '/datasets/{dataset_id}', dataset)
    # --8<-- [start:client]
    import os

    from nomad_python_api import NomadClient, Scope

    READ = {scope for scope in Scope if scope.action == 'read'}
    client = NomadClient(credential=os.environ['NOMAD_PAT'], enforced_scopes=READ)
    # --8<-- [end:client]
    # --8<-- [start:refused]
    from nomad_python_api.api.datasets import get_dataset, post_datasets
    from nomad_python_api.errors import ScopeNotAllowedError
    from nomad_python_api.models import DatasetCreate

    get_dataset.sync('mF1mJhTJQhyyc2xg7KoAFw', client=client)  # reading works
    try:
        post_datasets.sync(client=client, body=DatasetCreate(dataset_name='test'))
    except ScopeNotAllowedError as error:
        print(error)  # nothing was sent
    # --8<-- [end:refused]
    client.close()
    out = capsys.readouterr().out.strip()
    assert out in PAGE.read_text(encoding='utf-8') and len(central.requests) == 1


def sign_in(central: FakeNomad, monkeypatch: pytest.MonkeyPatch) -> None:
    """A password sign-in: NOMAD gives a sign-in the tokens:* scopes."""
    reply = {'access_token': 'jwt', 'token_type': 'Bearer', 'expires_in': 300}
    central.route(
        'POST', '/auth/token', lambda request: httpx.Response(200, json=reply)
    )
    monkeypatch.setenv('NOMAD_USERNAME', 'ada')
    monkeypatch.setenv('NOMAD_PASSWORD', 'test-password')


def test_a_read_only_token(central: FakeNomad, monkeypatch: pytest.MonkeyPatch) -> None:
    store = PatStore(central)
    sign_in(central, monkeypatch)
    # --8<-- [start:token]
    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.auth import PasswordCredential

    # Every read scope but tokens:read, which NOMAD never gives a token.
    READ = {s for s in Scope if s.action == 'read'} - {Scope.TOKENS_READ}
    with NomadClient(credential=PasswordCredential.from_env()) as account:
        issued = account.pats.create('notebook, read-only', READ, expires_in_days=7)

    notebook = NomadClient(credential=issued.credential(), enforced_scopes=READ)
    # --8<-- [end:token]
    assert set(store.pats['pat-1']['scopes']) == {s.value for s in READ}
    assert all(name.endswith(':read') for name in store.pats['pat-1']['scopes'])
    assert 'tokens:read' not in store.pats['pat-1']['scopes']
    notebook.close()


def test_the_warning(central: FakeNomad, monkeypatch: pytest.MonkeyPatch) -> None:
    PatStore(central)
    sign_in(central, monkeypatch)
    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.auth import PasswordCredential

    with NomadClient(credential=PasswordCredential.from_env()) as account:
        issued = account.pats.create('notebook, read-only', [Scope.DATASETS_READ])
    with pytest.warns(UserWarning) as caught:
        # --8<-- [start:warning]
        notebook = NomadClient(
            credential=issued.credential(),
            enforced_scopes={Scope.DATASETS_READ, Scope.DATASETS_WRITE},
        )
        # --8<-- [end:warning]
    assert str(caught[0].message) in PAGE.read_text(encoding='utf-8')
    notebook.close()
