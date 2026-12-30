# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Browser sign-in: the whole flow with a simulated browser and a fake identity provider."""

from __future__ import annotations

import pickle
from urllib.parse import parse_qs, urlsplit

import pytest
from fixtures import FakeNomad, fake_client
from fixtures.browser import ISSUER, FakeProvider, SimulatedBrowser

from nomad_python_api.auth import BrowserCredential
from nomad_python_api.errors import (
    AuthenticationError,
    BrowserAuthenticationError,
    ReauthenticationRequiredError,
)

ME = {'user_id': 'U1', 'username': 'ada', 'name': 'Ada Lovelace'}


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def browser() -> SimulatedBrowser:
    return SimulatedBrowser()


@pytest.fixture
def provider(browser: SimulatedBrowser) -> FakeProvider:
    return FakeProvider(browser)


def credential_for(
    browser: SimulatedBrowser, provider: FakeProvider, **options: object
) -> BrowserCredential:
    options.setdefault('login_timeout', 5)
    credential = BrowserCredential(
        issuer=ISSUER,
        client_id='nomad_public',
        **options,  # ty: ignore[invalid-argument-type]
    )
    credential._open_browser = browser
    credential._identity = provider.client()
    return credential


def test_signs_in_on_the_first_request(
    fake_nomad: FakeNomad, browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    fake_nomad.route('GET', '/users/me', ME)
    credential = credential_for(browser, provider)
    assert fake_client(fake_nomad, credential=credential).me().username == 'ada'
    assert fake_nomad.last.headers['Authorization'] == 'Bearer access-1'
    (url,) = browser.urls
    assert url.startswith(f'{ISSUER}/protocol/openid-connect/auth?')
    params = browser.params
    assert params['client_id'] == 'nomad_public' and params['response_type'] == 'code'
    assert params['scope'] == 'openid' and params['code_challenge_method'] == 'S256'
    assert urlsplit(params['redirect_uri']).hostname == '127.0.0.1'
    (exchange,) = provider.forms
    assert exchange['grant_type'] == 'authorization_code'
    assert exchange['client_id'] == 'nomad_public'


def test_each_sign_in_has_its_own_state_and_verifier(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    credential = credential_for(browser, provider)
    credential.authenticate()
    first = browser.params
    credential.authenticate()
    second = browser.params
    assert first['state'] != second['state']
    assert first['code_challenge'] != second['code_challenge']
    verifiers = [form['code_verifier'] for form in provider.forms]
    assert len(set(verifiers)) == 2 and all(43 <= len(v) <= 128 for v in verifiers)


def test_renews_with_the_refresh_token(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    credential = credential_for(browser, provider)
    credential._clock = clock = Clock()
    assert credential.access_token() == 'access-1'
    clock.now += 300
    assert credential.access_token() == 'access-2'
    assert provider.forms[-1] == {
        'grant_type': 'refresh_token',
        'client_id': 'nomad_public',
        'refresh_token': 'refresh-1',
    }
    assert len(browser.urls) == 1  # the browser opened once


def test_an_ended_session_asks_for_authenticate(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    credential = credential_for(browser, provider)
    credential._clock = clock = Clock()
    credential.access_token()
    provider.refuse_refresh = True
    clock.now += 300
    with pytest.raises(ReauthenticationRequiredError, match=r'authenticate\(\)'):
        credential.access_token()
    assert len(browser.urls) == 1  # not opened again in the middle of a script
    credential.authenticate()
    assert credential.access_token() == 'access-2' and len(browser.urls) == 2


def test_a_failed_first_sign_in_is_not_retried_by_itself(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    browser.redirect = lambda params: {
        'error': 'access_denied',
        'state': params['state'],
    }
    credential = credential_for(browser, provider)
    with pytest.raises(BrowserAuthenticationError) as caught:
        credential.access_token()
    assert caught.value.error == 'access_denied'
    assert str(caught.value).startswith('browser sign-in failed (access_denied).')
    with pytest.raises(ReauthenticationRequiredError):
        credential.access_token()
    assert len(browser.urls) == 1 and not provider.forms


def test_an_unusual_provider_error_is_not_shown(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    browser.redirect = lambda params: {'error': '<script>', 'state': params['state']}
    with pytest.raises(BrowserAuthenticationError) as caught:
        credential_for(browser, provider).authenticate()
    assert caught.value.error is None and '<script>' not in str(caught.value)


def test_without_a_browser_it_suggests_a_token(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    browser.opens = False
    with pytest.raises(BrowserAuthenticationError, match='personal access token'):
        credential_for(browser, provider).authenticate()


def test_a_sign_in_not_finished_in_time(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    browser.send = False
    credential = credential_for(browser, provider, login_timeout=0.3)
    with pytest.raises(BrowserAuthenticationError, match='not finished in time'):
        credential.authenticate()


def test_a_refused_code_exchange(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    browser.redirect = lambda params: {'code': 'stolen-code', 'state': params['state']}
    with pytest.raises(BrowserAuthenticationError) as caught:
        credential_for(browser, provider).authenticate()
    assert isinstance(caught.value, AuthenticationError)
    assert (caught.value.status_code, caught.value.error) == (400, 'invalid_grant')


def test_defaults_are_nomad_centrals() -> None:
    credential = BrowserCredential()
    assert credential.issuer == (
        'https://nomad-lab.eu/fairdi/keycloak/auth/realms/fairdi_nomad_prod'
    )
    assert credential.client_id == 'nomad_public'
    assert repr(credential) == (
        "BrowserCredential(issuer='https://nomad-lab.eu/fairdi/keycloak/auth/realms/"
        "fairdi_nomad_prod', client_id='nomad_public')"
    )


def test_tokens_are_never_shown_or_pickled(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    credential = credential_for(browser, provider)
    credential.authenticate()
    assert 'access-1' not in repr(credential)
    with pytest.raises(TypeError, match='pickled'):
        pickle.dumps(credential)


@pytest.mark.parametrize(
    'options',
    [
        {'issuer': 'http://id.example.org/realms/nomad'},
        {'client_id': ''},
        {'client_id': 'two words'},
        {'login_timeout': 0},
        {'redirect_port': -1},
        {'redirect_port': 70000},
        {'redirect_path': 'callback'},
        {'redirect_path': '/a/../b'},
        {'redirect_path': '//evil'},
    ],
)
def test_settings_are_checked(options: dict[str, object]) -> None:
    with pytest.raises(ValueError):  # noqa: PT011 (each setting has its own message)
        BrowserCredential(**options)  # ty: ignore[invalid-argument-type]


def test_the_sign_in_url_holds_no_secret(
    browser: SimulatedBrowser, provider: FakeProvider
) -> None:
    credential_for(browser, provider).authenticate()
    query = parse_qs(urlsplit(browser.urls[0]).query)
    assert (
        'code_verifier' not in query
        and provider.forms[0]['code_verifier'] not in browser.urls[0]
    )
