# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""A simulated browser and identity provider for browser sign-in, without a real browser.

``SimulatedBrowser`` stands in for ``webbrowser.open``: it reads the sign-in URL and, like a
browser after the user signs in, sends the redirect to the local listener. ``FakeProvider`` is
the provider's token endpoint: it checks the PKCE verifier against the challenge from the URL.
"""

from __future__ import annotations

import http.client
import threading
from base64 import urlsafe_b64encode
from hashlib import sha256
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx

from nomad_python_api._core.identity import IdentityClient

ISSUER = 'https://id.example.org/realms/nomad'
TOKEN_URL = f'{ISSUER}/protocol/openid-connect/token'


class SimulatedBrowser:
    """``webbrowser.open``: records each sign-in URL and sends the redirect the test chooses.

    ``redirect(params)`` returns the query to send back; by default a code with the right state.
    ``extra`` requests (path, query, headers) are sent first, as stray tabs would.
    """

    def __init__(self) -> None:
        self.urls: list[str] = []
        self.answers: list[tuple[int, bytes, dict[str, str]]] = []
        self.opens = True
        self.send = True
        self.extra: list[tuple[str, dict[str, str], dict[str, str]]] = []
        self.redirect = lambda params: {'code': 'the-code', 'state': params['state']}
        self._visits: list[threading.Thread] = []

    @property
    def params(self) -> dict[str, str]:
        """The query of the last sign-in URL."""
        return {k: v[0] for k, v in parse_qs(urlsplit(self.urls[-1]).query).items()}

    def __call__(self, url: str) -> bool:
        self.urls.append(url)
        if not self.opens:
            return False
        if self.send:
            visit = threading.Thread(target=self._visit, daemon=True)
            self._visits.append(visit)
            visit.start()
        return True

    def wait(self) -> None:
        """Wait until the browser has read every answer it was sent."""
        for visit in self._visits:
            visit.join(timeout=5)

    def _visit(self) -> None:
        params = self.params
        target = urlsplit(params['redirect_uri'])
        for path, query, headers in self.extra:
            self._get(target.netloc, path, query, headers)
        self._get(target.netloc, target.path, self.redirect(params), {})

    def _get(
        self, netloc: str, path: str, query: dict[str, str], headers: dict[str, str]
    ) -> None:
        host, port = netloc.split(':')
        connection = http.client.HTTPConnection(host, int(port), timeout=5)
        try:
            connection.request(
                'GET', f'{path}?{urlencode(query)}' if query else path, headers=headers
            )
            reply = connection.getresponse()
            self.answers.append((reply.status, reply.read(), dict(reply.getheaders())))
        finally:
            connection.close()


class FakeProvider:
    """The identity provider's token endpoint: code exchange (checking PKCE) and refresh."""

    def __init__(self, browser: SimulatedBrowser, token_url: str = TOKEN_URL) -> None:
        self.browser = browser
        self.token_url = token_url
        self.forms: list[dict[str, str]] = []
        self.refuse_refresh = False
        self.issued = 0

    def client(self) -> IdentityClient:
        return IdentityClient(transport=httpx.MockTransport(self.handle))

    def handle(self, request: httpx.Request) -> httpx.Response:
        assert str(request.url) == self.token_url
        form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
        self.forms.append(form)
        if form['grant_type'] == 'refresh_token':
            if self.refuse_refresh:
                return httpx.Response(400, json={'error': 'invalid_grant'})
            return self._tokens()
        params = self.browser.params
        verifier = form['code_verifier'].encode()
        challenge = urlsafe_b64encode(sha256(verifier).digest()).decode().rstrip('=')
        if (
            form['code'] != 'the-code'
            or challenge != params['code_challenge']
            or form['redirect_uri'] != params['redirect_uri']
        ):
            return httpx.Response(400, json={'error': 'invalid_grant'})
        return self._tokens()

    def _tokens(self) -> httpx.Response:
        self.issued += 1
        reply: dict[str, Any] = {
            'access_token': f'access-{self.issued}',
            'token_type': 'Bearer',
            'expires_in': 300,
            'refresh_token': f'refresh-{self.issued}',
            'refresh_expires_in': 1800,
        }
        return httpx.Response(200, json=reply)
