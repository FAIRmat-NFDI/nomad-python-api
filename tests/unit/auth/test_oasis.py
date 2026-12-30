# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Sign-in on an Oasis: its own Keycloak, explicit endpoints, identity providers, discovery."""

from __future__ import annotations

import pathlib
from typing import Any

import certifi
import httpx
import pytest
from fixtures import FakeNomad
from fixtures.browser import FakeProvider, SimulatedBrowser
from fixtures.samples import OASIS

from nomad_python_api import NomadClient, NomadTransport
from nomad_python_api._core.identity import IdentityClient
from nomad_python_api.auth import BrowserCredential, PasswordCredential
from nomad_python_api.auth import _browser as browser_module
from nomad_python_api.errors import BrowserAuthenticationError

KEYCLOAK = 'https://oasis.example.org/keycloak/realms/nomad'
SSO = 'https://sso.example.edu'


def signed_in(
    credential: BrowserCredential,
    token_url: str,
    document: dict[str, Any] | None = None,
) -> tuple[SimulatedBrowser, FakeProvider, list[httpx.Request]]:
    """Sign ``credential`` in with a simulated browser and a provider at ``token_url``."""
    browser = SimulatedBrowser()
    provider = FakeProvider(browser, token_url=token_url)
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.method == 'GET':  # the discovery document
            return httpx.Response(200, json=document)
        return provider.handle(request)

    credential._open_browser = browser
    credential._identity = IdentityClient(transport=httpx.MockTransport(handle))
    credential.authenticate()
    return browser, provider, seen


def test_an_oasis_with_its_own_keycloak() -> None:
    credential = BrowserCredential(
        issuer=KEYCLOAK, client_id='nomad_oasis', login_timeout=5
    )
    browser, provider, _ = signed_in(
        credential, f'{KEYCLOAK}/protocol/openid-connect/token'
    )
    assert browser.urls[0].startswith(f'{KEYCLOAK}/protocol/openid-connect/auth?')
    assert browser.params['client_id'] == 'nomad_oasis'
    assert credential.access_token() == 'access-1' and provider.forms


def test_explicit_endpoints() -> None:
    credential = BrowserCredential(
        issuer=KEYCLOAK,
        client_id='nomad_oasis',
        authorization_endpoint='https://oasis.example.org/sign-in/authorize',
        token_endpoint='https://oasis.example.org/sign-in/token',
        login_timeout=5,
    )
    browser, _, seen = signed_in(credential, 'https://oasis.example.org/sign-in/token')
    assert browser.urls[0].startswith('https://oasis.example.org/sign-in/authorize?')
    assert [r.method for r in seen] == ['POST']  # no discovery


def test_an_identity_provider_brokered_by_keycloak() -> None:
    credential = BrowserCredential(
        issuer=KEYCLOAK,
        client_id='nomad_oasis',
        identity_provider='university-sso',
        login_timeout=5,
    )
    browser, _, _ = signed_in(credential, f'{KEYCLOAK}/protocol/openid-connect/token')
    assert browser.params['kc_idp_hint'] == 'university-sso'


def test_no_identity_provider_hint_by_default() -> None:
    credential = BrowserCredential(issuer=KEYCLOAK, login_timeout=5)
    browser, _, _ = signed_in(credential, f'{KEYCLOAK}/protocol/openid-connect/token')
    assert 'kc_idp_hint' not in browser.params


def document(**changes: Any) -> dict[str, Any]:
    return {
        'issuer': SSO,
        'authorization_endpoint': f'{SSO}/oauth2/authorize',
        'token_endpoint': f'{SSO}/oauth2/token',
        'code_challenge_methods_supported': ['S256'],
        **changes,
    }


def test_an_sso_provider_found_by_discovery() -> None:
    credential = BrowserCredential(
        issuer=SSO, client_id='nomad', discover=True, login_timeout=5
    )
    browser, _, seen = signed_in(credential, f'{SSO}/oauth2/token', document())
    assert str(seen[0].url) == f'{SSO}/.well-known/openid-configuration'
    assert browser.urls[0].startswith(f'{SSO}/oauth2/authorize?')
    now = credential._clock()
    credential._clock = lambda: (
        now + 300
    )  # renew: the endpoints are not discovered again
    credential.access_token()
    assert [r.method for r in seen] == ['GET', 'POST', 'POST']


def test_an_issuer_with_a_trailing_slash() -> None:
    credential = BrowserCredential(
        issuer=f'{SSO}/', client_id='nomad', discover=True, login_timeout=5
    )
    browser = SimulatedBrowser()
    browser.redirect = lambda params: {
        'code': 'the-code',
        'state': params['state'],
        'iss': f'{SSO}/',
    }
    provider = FakeProvider(browser, token_url=f'{SSO}/oauth2/token')
    credential._open_browser = browser
    credential._identity = IdentityClient(
        transport=httpx.MockTransport(
            lambda r: (
                httpx.Response(200, json=document(issuer=f'{SSO}/'))
                if r.method == 'GET'
                else provider.handle(r)
            )
        )
    )
    credential.authenticate()
    assert credential.access_token() == 'access-1'


@pytest.mark.parametrize(
    ('changes', 'message'),
    [
        ({'issuer': 'https://evil.example'}, 'another issuer'),
        ({'token_endpoint': 'https://evil.example/token'}, "issuer's origin"),
        ({'authorization_endpoint': f'http://{SSO[8:]}/authorize'}, "issuer's origin"),
        ({'token_endpoint': None}, "issuer's origin"),
        ({'code_challenge_methods_supported': ['plain']}, 'PKCE'),
    ],
)
def test_a_discovery_document_that_does_not_fit_is_refused(
    changes: dict[str, Any], message: str
) -> None:
    credential = BrowserCredential(
        issuer=SSO, client_id='nomad', discover=True, login_timeout=5
    )
    with pytest.raises(BrowserAuthenticationError, match=message) as caught:
        signed_in(credential, f'{SSO}/oauth2/token', document(**changes))
    assert str(caught.value).startswith('OIDC discovery failed.')


@pytest.mark.parametrize(
    ('options', 'message'),
    [
        ({'issuer': 'http://sso.example.edu', 'discover': True}, 'HTTPS'),
        (
            {
                'authorization_endpoint': 'https://evil.example/authorize',
                'token_endpoint': f'{KEYCLOAK}/token',
            },
            "issuer's host",
        ),
        (
            {
                'authorization_endpoint': f'{KEYCLOAK}/auth',
                'token_endpoint': 'https://oasis.example.org:8443/token',
            },
            "issuer's host",
        ),
        (
            {
                'authorization_endpoint': f'{KEYCLOAK}/auth',
                'token_endpoint': 'http://oasis.example.org/token',
            },
            'HTTPS',
        ),
        ({'authorization_endpoint': f'{KEYCLOAK}/auth'}, 'both'),
        (
            {
                'discover': True,
                'authorization_endpoint': f'{KEYCLOAK}/auth',
                'token_endpoint': f'{KEYCLOAK}/token',
            },
            'not both',
        ),
        ({'identity_provider': 'two words'}, 'identity_provider'),
    ],
)
def test_settings_that_could_leak_a_sign_in_are_refused(
    options: dict[str, Any], message: str
) -> None:
    options.setdefault('issuer', KEYCLOAK)
    with pytest.raises(ValueError, match=message):
        BrowserCredential(**options)


def test_the_ca_bundle_reaches_the_identity_service(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path
) -> None:
    made: list[dict[str, Any]] = []

    class Recorder:
        def __init__(self, **options: Any) -> None:
            made.append(options)

    monkeypatch.setattr(browser_module, 'IdentityClient', Recorder)
    institution = certifi.where()
    keycloak = str(tmp_path / 'keycloak-ca.pem')
    pathlib.Path(keycloak).write_bytes(pathlib.Path(institution).read_bytes())
    NomadClient(
        OASIS, credential=BrowserCredential(issuer=KEYCLOAK), ca_bundle=institution
    )
    with NomadTransport(ca_bundle=institution) as pool:  # a shared pool trusts it too
        NomadClient(
            OASIS, credential=BrowserCredential(issuer=KEYCLOAK), transport=pool
        )
    NomadClient(
        OASIS,
        credential=BrowserCredential(issuer=KEYCLOAK, ca_bundle=keycloak),
        ca_bundle=institution,
    )  # the credential's own bundle wins
    assert [m['ca_bundle'] for m in made] == [institution, institution, keycloak]


def test_password_sign_in_on_an_oasis() -> None:
    oasis = FakeNomad(OASIS)
    oasis.route(
        'POST', '/auth/token', {'access_token': 'oasis-jwt', 'token_type': 'Bearer'}
    )
    oasis.route('GET', '/users/me', {'user_id': 'U1', 'username': 'ada'})
    with NomadTransport() as pool:
        pool._http = oasis.transport  # ty: ignore[invalid-assignment]
        client = NomadClient(
            OASIS, credential=PasswordCredential('ada', 'pw'), transport=pool
        )
        assert client.me().username == 'ada'
    assert str(oasis.requests[0].url) == f'{OASIS}/auth/token'
    assert oasis.last.headers['Authorization'] == 'Bearer oasis-jwt'
