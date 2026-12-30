# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Password sign-in: a NOMAD username and password, exchanged at the deployment's ``/auth/token``."""

from __future__ import annotations

import os
import threading
from collections.abc import Iterable, Mapping
from os import PathLike
from typing import Any

import httpx

from .._core.http import NetworkTimeouts
from .._core.identity import IdentityClient
from .._scopes import Scope
from ..errors import PasswordAuthenticationError
from ._session import TokenSession

USERNAME_VARIABLE = 'NOMAD_USERNAME'
PASSWORD_VARIABLE = 'NOMAD_PASSWORD'


class PasswordCredential(TokenSession):
    """Sign in with a NOMAD username and password.

    Example::

        client = NomadClient(credential=PasswordCredential.from_env())
        client = NomadClient(credential=PasswordCredential("ada", getpass.getpass()))

    The credential signs in at the client's own deployment (``POST /auth/token``), which asks its
    identity service, so no further address is needed. NOMAD's access tokens expire within
    minutes; the credential signs in again shortly before, with the username and password it keeps
    in memory. A credential can be shared by clients of one deployment only.

    It works only where the deployment allows password sign-in. Otherwise, sign in with a
    personal access token.

    Args:
        username: The NOMAD username (or email address).
        password: The password. It is never shown in ``repr``, messages, or logs.
        requested_scopes: Scopes to ask for at sign-in, sent as OAuth's ``scope``. NOMAD
            2.0.2 does not pass them on, so the token can do what your account can; limit the
            client with ``enforced_scopes`` instead.
        refresh_margin: Seconds before expiry at which the credential signs in again.

    Raises:
        ValueError: the username or password is empty.
    """

    operation = 'auth.get_token'

    def __init__(
        self,
        username: str,
        password: str,
        *,
        requested_scopes: Iterable[Scope | str] | None = None,
        refresh_margin: float = 30,
    ) -> None:
        super().__init__(
            refresh_margin=refresh_margin, requested_scopes=requested_scopes
        )
        if not isinstance(username, str) or not username.strip():
            raise ValueError('PasswordCredential needs a username.')
        if not isinstance(password, str) or not password:
            raise ValueError('PasswordCredential needs a password.')
        self.username = username
        self._password = password
        self._attached = threading.Lock()
        self._endpoint: str | None = None
        self._identity: IdentityClient | None = None

    @classmethod
    def from_env(
        cls,
        *,
        requested_scopes: Iterable[Scope | str] | None = None,
        refresh_margin: float = 30,
    ) -> PasswordCredential:
        """The credential for ``NOMAD_USERNAME`` and ``NOMAD_PASSWORD``.

        Raises:
            ValueError: either variable is unset or empty.
        """
        username = os.environ.get(USERNAME_VARIABLE, '')
        password = os.environ.get(PASSWORD_VARIABLE, '')
        if not username or not password:
            raise ValueError(
                f'Set {USERNAME_VARIABLE} and {PASSWORD_VARIABLE} to sign in with a password.'
            )
        return cls(
            username,
            password,
            requested_scopes=requested_scopes,
            refresh_margin=refresh_margin,
        )

    def _attach(
        self,
        *,
        endpoint: str,
        ca_bundle: str | PathLike[str] | None,
        timeouts: NetworkTimeouts | None,
        transport: httpx.BaseTransport | None,
    ) -> None:
        with self._attached:
            if self._endpoint is None:
                self._endpoint = endpoint
                self._identity = IdentityClient(
                    ca_bundle=ca_bundle, timeouts=timeouts, transport=transport
                )
            elif self._endpoint != endpoint:  # the password goes to one deployment only
                raise ValueError(
                    'This PasswordCredential signs in at another deployment; create one per '
                    'deployment.'
                )

    def _sign_in(self) -> Mapping[str, Any]:
        if self._identity is None or self._endpoint is None:
            raise RuntimeError('Pass the PasswordCredential to a NomadClient first.')
        return self._identity.post_form(
            self.operation,
            f'{self._endpoint}/auth/token',
            {
                'grant_type': 'password',
                'username': self.username,
                'password': self._password,
                **(
                    {'scope': ' '.join(self.requested_scopes)}
                    if self.requested_scopes
                    else {}
                ),
            },
            refused=PasswordAuthenticationError,
        )

    def __repr__(self) -> str:
        return f'PasswordCredential(username={self.username!r}, password=<hidden>)'
