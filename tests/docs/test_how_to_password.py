# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: sign in with a NOMAD username and password."""

from __future__ import annotations

import getpass as getpass_module
import pathlib
from urllib.parse import parse_qs

import httpx
import pytest
from fixtures import FakeNomad

ME = {'user_id': 'U1', 'username': 'ada', 'name': 'Ada Lovelace'}
PASSWORD = 'test-password'


def sign_in(central: FakeNomad) -> None:
    def token(request: httpx.Request) -> httpx.Response:
        if parse_qs(request.content.decode()).get('password') != [PASSWORD]:
            return httpx.Response(
                401, json={'detail': 'Incorrect username or password'}
            )
        return httpx.Response(
            200,
            json={'access_token': 'jwt', 'token_type': 'Bearer', 'expires_in': 300},
        )

    central.route('POST', '/auth/token', token)
    central.route('GET', '/users/me', ME)


def test_sign_in_from_the_environment(
    central: FakeNomad,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    sign_in(central)
    monkeypatch.setenv('NOMAD_USERNAME', 'ada')
    monkeypatch.setenv('NOMAD_PASSWORD', PASSWORD)
    # --8<-- [start:env]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import PasswordCredential

    client = NomadClient(credential=PasswordCredential.from_env())
    print(f'Signed in as {client.me().username}')
    # --8<-- [end:env]
    client.close()
    assert 'Signed in as ada' in capsys.readouterr().out
    assert central.last.headers['Authorization'] == 'Bearer jwt'


def test_sign_in_with_a_prompt(
    central: FakeNomad, monkeypatch: pytest.MonkeyPatch
) -> None:
    sign_in(central)
    monkeypatch.setattr(getpass_module, 'getpass', lambda prompt='': PASSWORD)
    # --8<-- [start:prompt]
    from getpass import getpass

    from nomad_python_api import NomadClient
    from nomad_python_api.auth import PasswordCredential

    password = getpass('NOMAD password: ')  # typed, never shown or stored
    client = NomadClient(credential=PasswordCredential('ada', password))
    # --8<-- [end:prompt]
    assert client.me().username == 'ada'
    client.close()


def test_a_refused_password(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    sign_in(central)
    # --8<-- [start:refused]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import PasswordCredential
    from nomad_python_api.errors import PasswordAuthenticationError

    client = NomadClient(credential=PasswordCredential('ada', 'not my password'))
    try:
        client.me()
    except PasswordAuthenticationError as error:
        print(error)
    # --8<-- [end:refused]
    client.close()
    out = capsys.readouterr().out.strip()
    page = pathlib.Path(__file__).parents[2] / 'docs' / 'how-to' / 'sign-in-password.md'
    assert out and out in page.read_text(encoding='utf-8')
