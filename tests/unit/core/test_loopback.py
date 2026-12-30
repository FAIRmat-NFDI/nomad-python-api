# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The loopback listener for browser sign-in: strict, local, one-time."""

from __future__ import annotations

import socket
from urllib.parse import urlsplit

import pytest
from fixtures.browser import SimulatedBrowser

from nomad_python_api._core.loopback import LoopbackError, Redirect, receive_redirect

STATE = 'the-state'
ISSUER = 'https://id.example.org/realms/nomad'


def listen(
    browser: SimulatedBrowser, *, timeout: float = 5, path: str = '/'
) -> Redirect:
    return receive_redirect(
        browser,
        lambda uri: f'https://id.example.org/auth?redirect_uri={uri}&state={STATE}',
        port=0,
        path=path,
        state=STATE,
        issuer=ISSUER,
        timeout=timeout,
    )


def test_returns_the_code_on_127_0_0_1() -> None:
    browser = SimulatedBrowser()
    redirect = listen(browser)
    browser.wait()
    assert redirect.code == 'the-code' and redirect.error is None
    uri = urlsplit(redirect.redirect_uri)
    assert uri.scheme == 'http' and uri.hostname == '127.0.0.1' and uri.path == '/'
    ((status, body, headers),) = browser.answers
    assert status == 200 and b'close this tab' in body
    assert headers['Cache-Control'] == 'no-store'
    assert headers['Content-Security-Policy'] == "default-src 'none'"


def test_closes_after_the_redirect() -> None:
    browser = SimulatedBrowser()
    port = urlsplit(listen(browser).redirect_uri).port
    assert port is not None
    with socket.socket() as probe:
        probe.settimeout(1)
        assert probe.connect_ex(('127.0.0.1', port)) != 0  # nobody listens any more


def test_returns_the_providers_error() -> None:
    browser = SimulatedBrowser()
    browser.redirect = lambda params: {
        'error': 'access_denied',
        'state': params['state'],
    }
    assert listen(browser).error == 'access_denied'


@pytest.mark.parametrize(
    ('path', 'query', 'headers'),
    [
        ('/', {'code': 'c', 'state': 'wrong'}, {}),  # another sign-in's state
        ('/', {'code': 'c'}, {}),  # no state
        ('/', {'code': 'c', 'state': STATE, 'iss': 'https://evil.example'}, {}),
        ('/favicon.ico', {}, {}),
        ('/', {'code': 'c', 'state': STATE}, {'Host': 'evil.example'}),
        ('/', {'code': 'c', 'state': STATE, 'error': 'x'}, {}),
    ],
)
def test_other_requests_are_refused_and_it_keeps_waiting(
    path: str, query: dict[str, str], headers: dict[str, str]
) -> None:
    browser = SimulatedBrowser()
    browser.extra = [(path, query, headers)]
    assert listen(browser).code == 'the-code'
    browser.wait()
    (refused, accepted) = browser.answers
    assert refused[0] == 400 and accepted[0] == 200
    assert b'evil' not in refused[1] and b'wrong' not in refused[1]  # nothing is echoed


def test_a_custom_path() -> None:
    browser = SimulatedBrowser()
    browser.extra = [('/', {'code': 'c', 'state': STATE}, {})]
    redirect = listen(browser, path='/callback')
    assert redirect.redirect_uri.endswith('/callback') and redirect.code == 'the-code'


def test_times_out_without_a_redirect() -> None:
    browser = SimulatedBrowser()
    browser.send = False
    with pytest.raises(LoopbackError) as caught:
        listen(browser, timeout=0.3)
    assert caught.value.reason == 'timeout'


@pytest.mark.parametrize('failure', ['returns False', 'raises'])
def test_says_so_when_no_browser_opens(failure: str) -> None:
    def no_browser(url: str) -> bool:
        if failure == 'raises':
            raise RuntimeError(f'cannot open {url}')
        return False

    with pytest.raises(LoopbackError) as caught:
        listen(no_browser, timeout=5)  # ty: ignore[invalid-argument-type]
    assert caught.value.reason == 'browser' and caught.value.__context__ is None


def test_a_busy_port_is_a_listen_error() -> None:
    with socket.socket() as busy:
        busy.bind(('127.0.0.1', 0))
        busy.listen(1)
        port = busy.getsockname()[1]
        with pytest.raises(LoopbackError) as caught:
            receive_redirect(
                SimulatedBrowser(),
                lambda uri: uri,
                port=port,
                path='/',
                state=STATE,
                issuer=None,
                timeout=1,
            )
    assert caught.value.reason == 'listen'
