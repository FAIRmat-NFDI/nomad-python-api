# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: keep a notebook read-only, with enforced scopes and a read-only token."""

from __future__ import annotations

import pathlib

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


def test_a_read_only_token(central: FakeNomad) -> None:
    store = PatStore(central)
    # --8<-- [start:token]
    import os

    from nomad_python_api import NomadClient, Scope

    READ = {scope for scope in Scope if scope.action == 'read'}
    with NomadClient(credential=os.environ['NOMAD_PAT']) as account:
        issued = account.pats.create('notebook, read-only', READ, expires_in_days=7)

    notebook = NomadClient(credential=issued.credential(), enforced_scopes=READ)
    # --8<-- [end:token]
    assert set(store.pats['pat-1']['scopes']) == {s.value for s in READ}
    assert all(name.endswith(':read') for name in store.pats['pat-1']['scopes'])
    notebook.close()


def test_the_warning(central: FakeNomad) -> None:
    PatStore(central)
    import os

    from nomad_python_api import NomadClient, Scope

    with NomadClient(credential=os.environ['NOMAD_PAT']) as account:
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
