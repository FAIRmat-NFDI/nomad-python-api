# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Requested, granted, and enforced scopes, and how they meet in a client."""

from __future__ import annotations

import warnings
from urllib.parse import parse_qs

import httpx
import pytest
from fixtures import FakeNomad, fake_client
from fixtures.browser import ISSUER, FakeProvider, SimulatedBrowser
from fixtures.samples import PatStore

from nomad_python_api import Scope
from nomad_python_api._core.route import Route
from nomad_python_api.auth import BrowserCredential, PasswordCredential, TokenCredential
from nomad_python_api.errors import ScopeNotAllowedError

GET_DATASETS = Route(
    key='datasets.get_datasets',
    method='GET',
    path='/datasets/',
    scopes=frozenset({'datasets:read'}),
)
POST_DATASETS = Route(
    key='datasets.post_datasets',
    method='POST',
    path='/datasets/',
    body='json',
    scopes=frozenset({'datasets:write'}),
)


# Requested scopes: what a sign-in asks for -----------------------------------------------------


def test_password_sign_in_sends_the_requested_scopes(fake_nomad: FakeNomad) -> None:
    forms: list[dict[str, list[str]]] = []

    def token(request: httpx.Request) -> dict[str, str]:
        forms.append(parse_qs(request.content.decode()))
        return {'access_token': 'jwt', 'token_type': 'Bearer'}

    fake_nomad.route('POST', '/auth/token', token)
    for requested in ([Scope.ENTRIES_READ, 'uploads:read'], None):
        credential = PasswordCredential('ada', 'pw', requested_scopes=requested)
        fake_client(fake_nomad, credential=credential)
        credential.access_token()
    assert forms[0]['scope'] == ['entries:read uploads:read']
    assert 'scope' not in forms[1]


def test_browser_sign_in_asks_for_openid_and_the_requested_scopes() -> None:
    browser = SimulatedBrowser()
    credential = BrowserCredential(
        issuer=ISSUER,
        requested_scopes=['openid', Scope.ENTRIES_READ, Scope.ENTRIES_READ],
        login_timeout=5,
    )
    credential._open_browser = browser
    credential._identity = FakeProvider(browser).client()
    credential.authenticate()
    assert browser.params['scope'] == 'openid entries:read'
    assert credential.requested_scopes == ('openid', 'entries:read')


def test_without_requested_scopes_nothing_extra_is_asked() -> None:
    assert BrowserCredential().requested_scopes is None
    assert PasswordCredential('ada', 'pw').requested_scopes is None


@pytest.mark.parametrize(
    ('requested', 'error'),
    [('entries:read', TypeError), (['two words'], ValueError), ([42], ValueError)],
)
def test_requested_scopes_are_checked(
    requested: object, error: type[Exception]
) -> None:
    with pytest.raises(error, match='requested_scopes'):
        PasswordCredential('ada', 'pw', requested_scopes=requested)  # ty: ignore[invalid-argument-type]


# Granted scopes: what a token may do, when known ------------------------------------------------


def test_an_issued_pat_knows_its_granted_scopes(fake_nomad: FakeNomad) -> None:
    PatStore(fake_nomad)
    issued = fake_client(fake_nomad).pats.create('notebook', [Scope.DATASETS_READ])
    assert issued.credential().granted_scopes == {Scope.DATASETS_READ}


def test_a_sign_in_does_not_know_its_granted_scopes() -> None:
    assert PasswordCredential('ada', 'pw').granted_scopes is None
    assert BrowserCredential().granted_scopes is None
    assert TokenCredential('t').granted_scopes is None


# Enforced scopes: what a client allows itself ---------------------------------------------------


def test_enforced_beyond_granted_warns(fake_nomad: FakeNomad) -> None:
    credential = TokenCredential('t', granted_scopes=[Scope.DATASETS_READ])
    with pytest.warns(
        UserWarning, match='allows datasets:write, which the token was not'
    ):
        fake_client(
            fake_nomad,
            credential=credential,
            enforced_scopes={Scope.DATASETS_READ, Scope.DATASETS_WRITE},
        )


@pytest.mark.parametrize(
    'credential',
    [
        TokenCredential(
            't', granted_scopes=[Scope.DATASETS_READ, Scope.DATASETS_WRITE]
        ),
        TokenCredential('t'),  # granted scopes unknown
        PasswordCredential('ada', 'pw'),
    ],
)
def test_no_warning_within_granted_or_unknown(
    fake_nomad: FakeNomad, credential: object
) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        fake_client(
            fake_nomad,
            credential=credential,
            enforced_scopes={Scope.DATASETS_READ},
        )
        fake_client(fake_nomad, credential=credential)  # no enforced scopes


def test_enforced_scopes_refuse_locally_whatever_the_token_may_do(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/datasets/', {'data': []})
    credential = TokenCredential('t', granted_scopes=list(Scope))  # may do everything
    reader = fake_client(
        fake_nomad, credential=credential, enforced_scopes={Scope.DATASETS_READ}
    )
    reader.call(GET_DATASETS)
    with pytest.raises(ScopeNotAllowedError, match='datasets:write'):
        reader.call(POST_DATASETS, body={'dataset_name': 'x'})
    assert [r.method for r in fake_nomad.requests] == ['GET']
