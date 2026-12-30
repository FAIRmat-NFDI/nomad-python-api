# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: sign in on an Oasis, for each way an Oasis can set up its sign-in."""

from __future__ import annotations

import pathlib
import webbrowser
from collections.abc import Callable
from typing import Any

import certifi
import httpx
import pytest
from fixtures import FakeNomad
from fixtures.browser import FakeProvider, SimulatedBrowser
from fixtures.samples import OASIS

CENTRAL_KEYCLOAK = 'https://nomad-lab.eu/fairdi/keycloak/auth/realms/fairdi_nomad_prod'
OASIS_KEYCLOAK = 'https://oasis.example.org/keycloak/realms/nomad'
SSO = 'https://sso.example.edu'
ME = {'user_id': 'U1', 'username': 'ada', 'name': 'Ada Lovelace'}

Serve = Callable[[str], FakeNomad]


@pytest.fixture
def oasis(serve: Serve) -> FakeNomad:
    fake = serve(OASIS)
    fake.route('GET', '/users/me', ME)
    return fake


@pytest.fixture
def browser(monkeypatch: pytest.MonkeyPatch) -> SimulatedBrowser:
    simulated = SimulatedBrowser()
    monkeypatch.setattr(webbrowser, 'open', simulated)
    return simulated


def provider(
    serve: Serve, browser: SimulatedBrowser, issuer: str, token_path: str
) -> FakeProvider:
    fake = FakeProvider(browser, token_url=f'{issuer}{token_path}')
    serve(issuer).route('POST', token_path, fake.handle)
    return fake


KEYCLOAK_TOKEN = '/protocol/openid-connect/token'


def test_central_realm(
    serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser
) -> None:
    provider(serve, browser, CENTRAL_KEYCLOAK, KEYCLOAK_TOKEN)
    # --8<-- [start:central]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    client = NomadClient(
        'https://oasis.example.org/nomad-oasis/api/v1',
        credential=BrowserCredential(),  # NOMAD Central's sign-in
    )
    # --8<-- [end:central]
    assert client.me().username == 'ada'
    assert browser.urls[0].startswith(CENTRAL_KEYCLOAK)
    client.close()


def test_own_keycloak(
    serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser
) -> None:
    provider(serve, browser, OASIS_KEYCLOAK, KEYCLOAK_TOKEN)
    # --8<-- [start:keycloak]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential(
        issuer='https://oasis.example.org/keycloak/realms/nomad',
        client_id='nomad_public',
    )
    client = NomadClient(
        'https://oasis.example.org/nomad-oasis/api/v1', credential=credential
    )
    # --8<-- [end:keycloak]
    assert client.me().username == 'ada'
    assert browser.params['client_id'] == 'nomad_public'
    client.close()


def test_explicit_endpoints(
    serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser
) -> None:
    provider(serve, browser, OASIS_KEYCLOAK, '/custom/token')
    # --8<-- [start:endpoints]
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential(
        issuer='https://oasis.example.org/keycloak/realms/nomad',
        client_id='nomad_public',
        authorization_endpoint='https://oasis.example.org/keycloak/realms/nomad/custom/auth',
        token_endpoint='https://oasis.example.org/keycloak/realms/nomad/custom/token',
    )
    # --8<-- [end:endpoints]
    credential.authenticate()
    assert browser.urls[0].startswith(f'{OASIS_KEYCLOAK}/custom/auth?')


def test_identity_provider(
    serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser
) -> None:
    provider(serve, browser, OASIS_KEYCLOAK, KEYCLOAK_TOKEN)
    # --8<-- [start:provider]
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential(
        issuer='https://oasis.example.org/keycloak/realms/nomad',
        client_id='nomad_public',
        identity_provider='university-sso',  # straight to your institution's sign-in
    )
    # --8<-- [end:provider]
    credential.authenticate()
    assert browser.params['kc_idp_hint'] == 'university-sso'


def test_discovery(serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser) -> None:
    sso = serve(SSO)  # the provider: its discovery document and token endpoint
    sso.route(
        'POST', '/oauth2/token', FakeProvider(browser, f'{SSO}/oauth2/token').handle
    )
    document: dict[str, Any] = {
        'issuer': SSO,
        'authorization_endpoint': f'{SSO}/oauth2/authorize',
        'token_endpoint': f'{SSO}/oauth2/token',
        'code_challenge_methods_supported': ['S256'],
    }
    sso.route('GET', '/.well-known/openid-configuration', document)
    # --8<-- [start:discover]
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential(
        issuer='https://sso.example.edu',
        client_id='nomad-oasis',
        discover=True,  # read the endpoints from the provider's discovery document
    )
    # --8<-- [end:discover]
    credential.authenticate()
    assert browser.urls[0].startswith(f'{SSO}/oauth2/authorize?')


def test_password(oasis: FakeNomad, monkeypatch: pytest.MonkeyPatch) -> None:
    oasis.route(
        'POST',
        '/auth/token',
        httpx.Response(200, json={'access_token': 'jwt', 'token_type': 'Bearer'}),
    )
    monkeypatch.setenv('NOMAD_USERNAME', 'ada')
    monkeypatch.setenv('NOMAD_PASSWORD', 'test-password')
    # --8<-- [start:password]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import PasswordCredential

    client = NomadClient(
        'https://oasis.example.org/nomad-oasis/api/v1',
        credential=PasswordCredential.from_env(),
    )
    # --8<-- [end:password]
    assert client.me().username == 'ada'
    assert str(oasis.requests[0].url) == f'{OASIS}/auth/token'
    client.close()


def test_private_ca(serve: Serve, oasis: FakeNomad, browser: SimulatedBrowser) -> None:
    provider(serve, browser, OASIS_KEYCLOAK, KEYCLOAK_TOKEN)
    pathlib.Path('institution-ca.pem').write_bytes(
        pathlib.Path(certifi.where()).read_bytes()
    )
    # --8<-- [start:ca]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    client = NomadClient(
        'https://oasis.example.org/nomad-oasis/api/v1',
        credential=BrowserCredential(
            issuer='https://oasis.example.org/keycloak/realms/nomad'
        ),
        ca_bundle='institution-ca.pem',  # trusted for the Oasis and its sign-in
    )
    # --8<-- [end:ca]
    assert client.me().username == 'ada'
    client.close()
