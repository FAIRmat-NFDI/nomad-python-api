# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: sign in with your browser, on NOMAD Central."""

from __future__ import annotations

import webbrowser
from collections.abc import Callable

import pytest
from fixtures import FakeNomad
from fixtures.browser import FakeProvider, SimulatedBrowser

KEYCLOAK = 'https://nomad-lab.eu/fairdi/keycloak/auth/realms/fairdi_nomad_prod'
ME = {'user_id': 'U1', 'username': 'ada', 'name': 'Ada Lovelace'}


@pytest.fixture
def browser(
    central: FakeNomad,
    serve: Callable[[str], FakeNomad],
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[SimulatedBrowser, FakeProvider]:
    """NOMAD Central, its Keycloak, and a browser where the user signs in."""
    simulated = SimulatedBrowser()
    monkeypatch.setattr(webbrowser, 'open', simulated)
    provider = FakeProvider(
        simulated, token_url=f'{KEYCLOAK}/protocol/openid-connect/token'
    )
    serve(KEYCLOAK).route('POST', '/protocol/openid-connect/token', provider.handle)
    central.route('GET', '/users/me', ME)
    return simulated, provider


def test_sign_in_with_the_browser(
    central: FakeNomad,
    browser: tuple[SimulatedBrowser, FakeProvider],
    capsys: pytest.CaptureFixture[str],
) -> None:
    # --8<-- [start:sign_in]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    client = NomadClient(credential=BrowserCredential())
    print(f'Signed in as {client.me().username}')  # opens the browser the first time
    # --8<-- [end:sign_in]
    client.close()
    assert 'Signed in as ada' in capsys.readouterr().out
    assert central.last.headers['Authorization'] == 'Bearer access-1'
    assert browser[0].urls[0].startswith(f'{KEYCLOAK}/protocol/openid-connect/auth?')


def test_sign_in_before_the_work_starts(
    central: FakeNomad, browser: tuple[SimulatedBrowser, FakeProvider]
) -> None:
    # --8<-- [start:authenticate]
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential()
    credential.authenticate()  # sign in now, in the browser
    client = NomadClient(credential=credential)
    # --8<-- [end:authenticate]
    assert client.me().username == 'ada' and len(browser[0].urls) == 1
    client.close()


def test_sign_in_again(
    central: FakeNomad, browser: tuple[SimulatedBrowser, FakeProvider]
) -> None:
    from nomad_python_api import NomadClient
    from nomad_python_api.auth import BrowserCredential

    credential = BrowserCredential()
    client = NomadClient(credential=credential)
    client.me()
    browser[1].refuse_refresh = True
    credential._tokens = credential._token_set(  # the sign-in is about to end
        {'access_token': 'old', 'refresh_token': 'old', 'expires_in': 1},
        credential._clock() - 10,
    )
    # --8<-- [start:again]
    from nomad_python_api.errors import ReauthenticationRequiredError

    try:
        me = client.me()
    except ReauthenticationRequiredError:
        credential.authenticate()  # the sign-in ended: sign in again in the browser
        me = client.me()
    # --8<-- [end:again]
    assert me.username == 'ada' and len(browser[0].urls) == 2
    client.close()
