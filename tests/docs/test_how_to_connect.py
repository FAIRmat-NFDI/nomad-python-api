# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: connect to NOMAD Central or an Oasis, with or without a token."""

from __future__ import annotations

import pathlib
from collections.abc import Callable

import pytest
from fixtures import FakeNomad, nomad_info
from fixtures.samples import OASIS, dataset

ME = {
    'user_id': '68878af7-6845-46c0-b2c1-250d4d8606d2',
    'username': 'jdoe',
    'name': 'Jane Doe',
}


def test_public_data_needs_no_account(central: FakeNomad) -> None:
    central.route('GET', '/info', nomad_info())
    # --8<-- [start:anonymous]
    from nomad_python_api import NomadClient

    client = NomadClient()  # NOMAD Central, anonymous: public data only
    # --8<-- [end:anonymous]
    from nomad_python_api.api.info import get_info

    get_info.sync(client=client)
    assert 'Authorization' not in central.last.headers
    client.close()


def test_sign_in_with_a_token(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('GET', '/users/me', ME)
    # --8<-- [start:token]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.api.users import read_users_me

    client = NomadClient(credential=os.environ['NOMAD_PAT'])

    me = read_users_me.sync(client=client)
    print(f'Signed in as {me.username}')
    # --8<-- [end:token]
    client.close()
    assert 'Signed in as jdoe' in capsys.readouterr().out
    assert central.last.headers['Authorization'] == 'Bearer test-token'


def test_keep_the_token_in_a_file(central: FakeNomad) -> None:
    central.route('GET', '/users/me', ME)
    pathlib.Path('nomad-token.txt').write_text('first-token\n')
    # --8<-- [start:credential]
    from pathlib import Path

    from nomad_python_api import NomadClient
    from nomad_python_api.api.users import read_users_me

    class TokenFile:
        """The token in a file, read again before every request."""

        def __init__(self, path):
            self.path = Path(path)

        def access_token(self):
            return self.path.read_text().strip()

    client = NomadClient(credential=TokenFile('nomad-token.txt'))
    read_users_me.sync(client=client)
    # --8<-- [end:credential]
    assert central.last.headers['Authorization'] == 'Bearer first-token'
    pathlib.Path('nomad-token.txt').write_text('renewed-token\n')
    read_users_me.sync(client=client)
    assert central.last.headers['Authorization'] == 'Bearer renewed-token'
    client.close()


def test_connect_to_an_oasis(serve: Callable[[str], FakeNomad]) -> None:
    oasis = serve(OASIS)
    oasis.route('GET', '/info', nomad_info(oasis=True))
    # --8<-- [start:oasis]
    import os

    from nomad_python_api import NomadClient

    client = NomadClient(
        'https://oasis.example.org/nomad-oasis/api/v1',
        credential=os.environ['NOMAD_PAT'],
    )
    # --8<-- [end:oasis]
    from nomad_python_api.api.info import get_info

    assert get_info.sync(client=client).oasis is True
    client.close()


def test_the_url_from_the_environment(
    serve: Callable[[str], FakeNomad], monkeypatch: pytest.MonkeyPatch
) -> None:
    oasis = serve(OASIS)
    oasis.route('GET', '/info', nomad_info())
    monkeypatch.setenv('NOMAD_URL', OASIS)
    from nomad_python_api import NomadClient
    from nomad_python_api.api.info import get_info

    # --8<-- [start:with]
    with NomadClient() as client:  # $NOMAD_URL, else NOMAD Central
        info = get_info.sync(client=client)
    # the connections are closed here
    # --8<-- [end:with]
    assert info.deployment == 'test' and oasis.requests


def test_limit_what_a_script_may_do(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('GET', '/datasets/{dataset_id}', dataset)
    # --8<-- [start:scopes]
    import os

    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.api.datasets import get_dataset, post_datasets
    from nomad_python_api.errors import ScopeNotAllowedError
    from nomad_python_api.models import DatasetCreate

    reader = NomadClient(
        credential=os.environ['NOMAD_PAT'], enforced_scopes={Scope.DATASETS_READ}
    )

    get_dataset.sync(
        'mF1mJhTJQhyyc2xg7KoAFw', client=reader
    )  # allowed: needs datasets:read
    try:
        post_datasets.sync(client=reader, body=DatasetCreate(dataset_name='test'))
    except ScopeNotAllowedError as error:
        print(error)  # needs datasets:write; nothing was sent
    # --8<-- [end:scopes]
    reader.close()
    assert len(central.requests) == 1
    assert 'datasets:write' in capsys.readouterr().out
