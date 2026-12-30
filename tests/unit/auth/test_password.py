# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Password sign-in against the fake NOMAD's ``POST /auth/token``."""

from __future__ import annotations

import logging
import pickle
from urllib.parse import parse_qs

import httpx
import pytest
from fixtures import BASE_URL, FakeNomad, fake_client
from fixtures.samples import OASIS

from nomad_python_api import NomadClient, NomadTransport
from nomad_python_api.auth import PasswordCredential
from nomad_python_api.errors import (
    AuthenticationError,
    HttpResponseError,
    PasswordAuthenticationError,
)

PASSWORD = 'correct horse battery staple'
ME = {'user_id': 'U1', 'username': 'ada', 'name': 'Ada Lovelace'}


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def token_service(fake_nomad: FakeNomad) -> list[dict[str, list[str]]]:
    """NOMAD's /auth/token: numbered access tokens for ada's password, else 401."""
    forms: list[dict[str, list[str]]] = []

    def token(request: httpx.Request) -> httpx.Response:
        form = parse_qs(request.content.decode())
        forms.append(form)
        if form.get('password') != [PASSWORD]:
            return httpx.Response(
                401, json={'detail': 'Incorrect username or password'}
            )
        return httpx.Response(
            200,
            json={
                'access_token': f'access-{len(forms)}',
                'token_type': 'Bearer',
                'expires_in': 300,
                'refresh_token': 'refresh',
                'refresh_expires_in': 1800,
            },
        )

    fake_nomad.route('POST', '/auth/token', token)
    fake_nomad.route('GET', '/users/me', ME)
    return forms


def test_signs_in_at_the_deployment_and_works_with_me(
    fake_nomad: FakeNomad,
) -> None:
    forms = token_service(fake_nomad)
    client = fake_client(fake_nomad, credential=PasswordCredential('ada', PASSWORD))
    assert client.me().username == 'ada'
    token_request, me_request = fake_nomad.requests
    assert token_request.url == f'{BASE_URL}/auth/token'
    assert 'Authorization' not in token_request.headers
    assert forms == [
        {'grant_type': ['password'], 'username': ['ada'], 'password': [PASSWORD]}
    ]
    assert me_request.headers['Authorization'] == 'Bearer access-1'


def test_signs_in_again_before_the_token_expires(fake_nomad: FakeNomad) -> None:
    forms = token_service(fake_nomad)
    credential = PasswordCredential('ada', PASSWORD)
    credential._clock = clock = Clock()
    client = fake_client(fake_nomad, credential=credential)
    client.me()
    clock.now += 269
    client.me()
    clock.now += 1  # 30 s before the 300 s lifetime ends
    client.me()
    assert len(forms) == 2  # NOMAD has no refresh route: the pair is sent again
    assert fake_nomad.last.headers['Authorization'] == 'Bearer access-2'


def test_wrong_credentials_raise_a_password_error(fake_nomad: FakeNomad) -> None:
    token_service(fake_nomad)
    client = fake_client(fake_nomad, credential=PasswordCredential('ada', 'wrong'))
    with pytest.raises(PasswordAuthenticationError) as caught:
        client.me()
    error = caught.value
    assert isinstance(error, AuthenticationError) and error.status_code == 401
    assert 'personal access token' in str(error) and 'wrong' not in str(error)
    assert [str(r.url) for r in fake_nomad.requests] == [f'{BASE_URL}/auth/token']


def test_a_failing_identity_service_is_an_http_error(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('POST', '/auth/token', httpx.Response(500, text=PASSWORD))
    client = fake_client(fake_nomad, credential=PasswordCredential('ada', PASSWORD))
    with pytest.raises(HttpResponseError) as caught:
        client.me()
    assert PASSWORD not in str(caught.value)


def test_the_password_is_never_shown_logged_or_pickled(
    fake_nomad: FakeNomad, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    token_service(fake_nomad)
    credential = PasswordCredential('ada', PASSWORD)
    fake_client(fake_nomad, credential=credential).me()
    assert repr(credential) == "PasswordCredential(username='ada', password=<hidden>)"
    assert PASSWORD not in caplog.text and 'access-1' not in caplog.text
    with pytest.raises(TypeError, match='pickled'):
        pickle.dumps(credential)


def test_from_env_reads_the_username_and_password(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv('NOMAD_USERNAME', 'ada')
    monkeypatch.setenv('NOMAD_PASSWORD', PASSWORD)
    assert PasswordCredential.from_env().username == 'ada'
    monkeypatch.delenv('NOMAD_PASSWORD')
    with pytest.raises(ValueError, match='NOMAD_PASSWORD'):
        PasswordCredential.from_env()


@pytest.mark.parametrize(('username', 'password'), [('', 'p'), (' ', 'p'), ('ada', '')])
def test_empty_values_are_refused(username: str, password: str) -> None:
    with pytest.raises(ValueError, match='PasswordCredential needs'):
        PasswordCredential(username, password)


def test_the_password_goes_to_one_deployment_only(fake_nomad: FakeNomad) -> None:
    credential = PasswordCredential('ada', PASSWORD)
    with NomadTransport() as pool:
        NomadClient(BASE_URL, credential=credential, transport=pool)
        NomadClient(BASE_URL, credential=credential, transport=pool)  # the same: fine
        with pytest.raises(ValueError, match='another deployment'):
            NomadClient(OASIS, credential=credential, transport=pool)


def test_it_needs_a_client_first() -> None:
    with pytest.raises(RuntimeError, match='NomadClient'):
        PasswordCredential('ada', PASSWORD).access_token()
