# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Browser sign-in: OAuth's authorization code flow with PKCE, through a loopback redirect."""

from __future__ import annotations

import re
import webbrowser
from base64 import urlsafe_b64encode
from collections.abc import Callable, Iterable, Mapping
from hashlib import sha256
from os import PathLike
from secrets import token_urlsafe
from typing import Any
from urllib.parse import urlencode, urlsplit

import httpx

from .._core.http import NetworkTimeouts, _check_seconds
from .._core.identity import IdentityClient, check_identity_url
from .._core.loopback import LoopbackError, plain, receive_redirect
from .._scopes import Scope
from ..errors import BrowserAuthenticationError, ReauthenticationRequiredError
from ._session import TokenSession

CENTRAL_ISSUER = 'https://nomad-lab.eu/fairdi/keycloak/auth/realms/fairdi_nomad_prod'
CENTRAL_CLIENT_ID = 'nomad_public'

_MAX_PORT = 65535
_REDIRECT_PATH = re.compile(r'/[A-Za-z0-9._~/-]*')
_ERROR_CODE = re.compile(r'[a-z_]{1,40}')
_NO_BROWSER = (
    'No browser could be opened here, for example in a remote session or on a cluster. '
    'Sign in with a personal access token instead.'
)
_TIMED_OUT = 'The browser sign-in was not finished in time. Try again with credential.authenticate().'
_SIGN_IN_AGAIN = (
    'The browser sign-in has ended: call credential.authenticate() to sign in again.'
)


class BrowserCredential(TokenSession):
    """Sign in in your browser, with your institution's sign-in and multi-factor authentication.

    Example::

        credential = BrowserCredential()        # NOMAD Central
        client = NomadClient(credential=credential)
        client.me()                             # opens the browser the first time

    The first request opens the identity provider's sign-in page in your browser. After you
    sign in, the browser returns to a one-time listener on ``127.0.0.1`` on this computer, and
    the credential exchanges the result for tokens (OAuth 2.0 authorization code with PKCE).
    Tokens are renewed with the refresh token, in memory only.

    When the sign-in ends (the refresh token expires, or is revoked), requests raise
    ``ReauthenticationRequiredError`` instead of opening the browser in the middle of a script:
    call ``authenticate()`` to sign in again.

    On a NOMAD Oasis, pass its identity provider's ``issuer`` and ``client_id``, and, for a
    provider other than Keycloak, ``discover=True`` or its endpoints.

    Browser sign-in needs a browser on the computer that runs Python. In a remote session, on a
    cluster, or in a job, use a personal access token.

    Args:
        issuer: The identity provider's issuer URL. Defaults to NOMAD Central's Keycloak realm.
        client_id: The deployment's public client ID. Defaults to NOMAD Central's.
        authorization_endpoint, token_endpoint: The provider's endpoints, both or neither, on
            the issuer's host and port. Without them, Keycloak's layout under ``issuer`` is
            used, or the discovery document with ``discover=True``.
        discover: Read the endpoints from ``<issuer>/.well-known/openid-configuration``, for a
            provider that is not Keycloak. The document must name the same issuer.
        identity_provider: A Keycloak identity provider's alias, to go straight to an external
            sign-in (``kc_idp_hint``), such as an institution's.
        ca_bundle: A PEM CA bundle for the identity provider. Defaults to the client's.
        login_timeout: Seconds to wait for the sign-in in the browser.
        redirect_port: The listener's port; 0 picks a free one.
        redirect_path: The listener's path, if the provider allows only a specific redirect.
        requested_scopes: Scopes to ask for, in addition to ``openid``. The identity service
            decides which it grants, and may refuse names it does not know.
        refresh_margin: Seconds before expiry at which the access token is renewed.

    Raises:
        ValueError: a setting is invalid.
    """

    operation = 'browser sign-in'

    def __init__(  # noqa: PLR0913 (keyword-only settings, documented one by one)
        self,
        *,
        issuer: str = CENTRAL_ISSUER,
        client_id: str = CENTRAL_CLIENT_ID,
        authorization_endpoint: str | None = None,
        token_endpoint: str | None = None,
        discover: bool = False,
        identity_provider: str | None = None,
        ca_bundle: str | PathLike[str] | None = None,
        login_timeout: float = 180,
        redirect_port: int = 0,
        redirect_path: str = '/',
        requested_scopes: Iterable[Scope | str] | None = None,
        refresh_margin: float = 30,
    ) -> None:
        super().__init__(
            refresh_margin=refresh_margin, requested_scopes=requested_scopes
        )
        self.issuer = check_identity_url(issuer, 'issuer').rstrip('/')
        if not plain(client_id):
            raise ValueError('client_id must be a nonempty name without whitespace.')
        if identity_provider is not None and not plain(identity_provider):
            raise ValueError('identity_provider must be an alias without whitespace.')
        if discover and (authorization_endpoint, token_endpoint) != (None, None):
            raise ValueError('Pass the endpoints or discover=True, not both.')
        if (authorization_endpoint is None) != (token_endpoint is None):
            raise ValueError('Pass both authorization_endpoint and token_endpoint.')
        self._endpoints: tuple[str, str] | None
        if authorization_endpoint is not None and token_endpoint is not None:
            self._endpoints = _same_origin(
                self.issuer, authorization_endpoint, token_endpoint
            )
        elif discover:
            self._endpoints = (
                None  # read from the issuer's discovery document when needed
            )
        else:  # Keycloak's layout, as NOMAD's own deployments use it
            self._endpoints = (
                f'{self.issuer}/protocol/openid-connect/auth',
                f'{self.issuer}/protocol/openid-connect/token',
            )
        _check_seconds('login_timeout', login_timeout)
        if type(redirect_port) is not int or not 0 <= redirect_port <= _MAX_PORT:
            raise ValueError('redirect_port must be 0 or a TCP port.')
        if (
            not isinstance(redirect_path, str)
            or not _REDIRECT_PATH.fullmatch(redirect_path)
            or '//' in redirect_path
            or {'.', '..'} & set(redirect_path.split('/'))
        ):
            raise ValueError("redirect_path must be an absolute path such as '/'.")
        self.client_id = client_id
        self.identity_provider = identity_provider
        self._ca_bundle = ca_bundle
        self._login_timeout = float(login_timeout)
        self._redirect_port = redirect_port
        self._redirect_path = redirect_path
        self._identity: IdentityClient | None = None
        self._tried = (
            False  # after the first sign-in, only authenticate() opens the browser
        )
        self._open_browser: Callable[[str], bool] = webbrowser.open

    def authenticate(self) -> None:
        """Sign in in the browser now, and replace the current sign-in.

        Raises:
            BrowserAuthenticationError: no browser, the sign-in was not finished in time, or
                the provider refused it.
        """
        with self._lock:
            issued_at = self._clock()
            self._tokens = self._token_set(self._browser_sign_in(), issued_at)

    def _attach(
        self,
        *,
        endpoint: str,
        ca_bundle: str | PathLike[str] | None,
        timeouts: NetworkTimeouts | None,
        transport: httpx.BaseTransport | None,
    ) -> None:
        with self._lock:
            if (
                self._identity is None
            ):  # the first client's settings; the provider is not NOMAD
                self._identity = IdentityClient(
                    ca_bundle=self._ca_bundle or ca_bundle, timeouts=timeouts
                )

    def _identity_client(self) -> IdentityClient:
        if self._identity is None:
            self._identity = IdentityClient(ca_bundle=self._ca_bundle)
        return self._identity

    def _sign_in(self) -> Mapping[str, Any]:
        if self._tried:
            raise ReauthenticationRequiredError(self.operation, guidance=_SIGN_IN_AGAIN)
        return self._browser_sign_in()

    def _browser_sign_in(self) -> Mapping[str, Any]:
        self._tried = True
        state = token_urlsafe(32)
        verifier = token_urlsafe(48)  # 64 characters, within PKCE's 43 to 128
        challenge = (
            urlsafe_b64encode(sha256(verifier.encode()).digest()).decode().rstrip('=')
        )

        authorization_endpoint, token_endpoint = self._identity_endpoints()

        def make_url(redirect_uri: str) -> str:
            hint = (
                {'kc_idp_hint': self.identity_provider}
                if self.identity_provider
                else {}
            )
            return f'{authorization_endpoint}?' + urlencode(
                {
                    'client_id': self.client_id,
                    'response_type': 'code',
                    'response_mode': 'query',
                    'scope': ' '.join(
                        [
                            'openid',
                            *(n for n in self.requested_scopes or () if n != 'openid'),
                        ]
                    ),
                    'redirect_uri': redirect_uri,
                    'state': state,
                    'code_challenge': challenge,
                    'code_challenge_method': 'S256',
                    **hint,
                }
            )

        try:
            redirect = receive_redirect(
                self._open_browser,
                make_url,
                port=self._redirect_port,
                path=self._redirect_path,
                state=state,
                issuer=self.issuer,
                timeout=self._login_timeout,
            )
        except LoopbackError as error:
            guidance = {'browser': _NO_BROWSER, 'timeout': _TIMED_OUT}.get(error.reason)
            raise BrowserAuthenticationError(
                self.operation, guidance=guidance
            ) from None
        if redirect.code is None:
            code = (
                redirect.error if _ERROR_CODE.fullmatch(redirect.error or '') else None
            )
            raise BrowserAuthenticationError(self.operation, error=code)
        return self._identity_client().post_form(
            self.operation,
            token_endpoint,
            {
                'grant_type': 'authorization_code',
                'client_id': self.client_id,
                'code': redirect.code,
                'redirect_uri': redirect.redirect_uri,
                'code_verifier': verifier,
            },
            refused=BrowserAuthenticationError,
        )

    def _refresh(self, refresh_token: str) -> Mapping[str, Any] | None:
        return self._identity_client().post_form(
            self.operation,
            self._identity_endpoints()[1],
            {
                'grant_type': 'refresh_token',
                'client_id': self.client_id,
                'refresh_token': refresh_token,
            },
            refused=BrowserAuthenticationError,
        )

    def _identity_endpoints(self) -> tuple[str, str]:
        """The authorization and token endpoints: given, Keycloak's, or discovered once."""
        if self._endpoints is None:
            document = self._identity_client().get_json(
                'OIDC discovery', f'{self.issuer}/.well-known/openid-configuration'
            )
            self._endpoints = _discovered(self.issuer, document)
        return self._endpoints

    def __repr__(self) -> str:
        return (
            f'BrowserCredential(issuer={self.issuer!r}, client_id={self.client_id!r})'
        )


def _origin(url: str) -> tuple[str, int]:
    parsed = urlsplit(url)
    return (parsed.hostname or '').lower(), parsed.port or 443


def _same_origin(issuer: str, authorization: object, token: object) -> tuple[str, str]:
    """The two endpoints, if they are HTTPS URLs on the issuer's origin (host and port)."""
    if not isinstance(authorization, str) or not isinstance(token, str):
        raise ValueError('The endpoints must be HTTPS URLs.')
    endpoints = (
        check_identity_url(authorization, 'authorization_endpoint'),
        check_identity_url(token, 'token_endpoint'),
    )
    if any(_origin(url) != _origin(issuer) for url in endpoints):
        raise ValueError("The endpoints must be on the issuer's host and port.")
    return endpoints


def _discovered(issuer: str, document: Mapping[str, Any]) -> tuple[str, str]:
    """The endpoints in an OIDC discovery document, checked against the issuer."""
    found = document.get('issuer')
    methods = document.get('code_challenge_methods_supported')
    if not isinstance(found, str) or found.rstrip('/') != issuer:
        problem = 'The discovery document belongs to another issuer.'
    elif methods is not None and (
        not isinstance(methods, list) or 'S256' not in methods
    ):
        problem = 'The identity service does not offer PKCE with S256.'
    else:
        try:
            return _same_origin(
                issuer,
                document.get('authorization_endpoint'),
                document.get('token_endpoint'),
            )
        except ValueError:
            problem = (
                "The discovery document's endpoints are not on the issuer's origin."
            )
    raise BrowserAuthenticationError('OIDC discovery', guidance=problem)
