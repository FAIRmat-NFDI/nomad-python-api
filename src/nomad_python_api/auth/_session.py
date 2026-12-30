# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The sign-in core: a token set, and its renewal before it expires.

Password and browser sign-in build on ``TokenSession``. A subclass says how to sign in and,
if it can, how to renew with the refresh token; the session decides when:

- before the first request, it signs in;
- ``refresh_margin`` seconds before the access token expires, it renews: with the refresh token
  while that is valid, else by signing in again (``_sign_in`` may raise
  ``ReauthenticationRequiredError`` when that needs the user);
- a refused refresh token (``AuthenticationError``) also leads to signing in again;
- threads that need a token at the same time wait for one renewal.

Tokens are kept in memory only, never written anywhere.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from math import inf
from os import PathLike
from time import monotonic
from typing import Any, NoReturn, SupportsIndex

import httpx

from .._core.http import NetworkTimeouts, _check_seconds, check_token
from .._core.loopback import plain
from .._scopes import Scope
from ..errors import AuthenticationError, InvalidResponseError


def scope_names(scopes: Iterable[Scope | str] | None) -> tuple[str, ...] | None:
    """``requested_scopes`` as names, in order and without repeats; ``None`` stays ``None``."""
    if scopes is None:
        return None
    if isinstance(scopes, str):
        raise TypeError(
            'requested_scopes must be a list of Scope members or scope names.'
        )
    names = [scope.value if isinstance(scope, Scope) else scope for scope in scopes]
    if not all(plain(name) for name in names):
        raise ValueError(
            'requested_scopes must hold Scope members or names without spaces.'
        )
    return tuple(dict.fromkeys(names))


def _seconds(value: object) -> float | None:
    """A lifetime in seconds from a token reply: ``None`` if absent, else a positive number."""
    if value is None:
        return None
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not 0 < value < inf
    ):
        raise ValueError(value)  # also refuses NaN and infinity
    return float(value)


@dataclass(frozen=True, repr=False)
class TokenSet:
    """An access token, an optional refresh token, and when to renew them (``clock`` seconds).

    ``renew_at`` is ``None`` when the identity service gave no lifetime; ``refresh_until`` is
    ``None`` when the refresh token does not expire.
    """

    access_token: str
    renew_at: float | None
    refresh_token: str | None = None
    refresh_until: float | None = None

    @classmethod
    def from_reply(
        cls,
        reply: Mapping[str, Any],
        *,
        issued_at: float,
        margin: float,
        operation: str,
    ) -> TokenSet:
        """The token set in an OAuth token reply (RFC 6749 §5.1), timed from ``issued_at``.

        The renewal margin is at most half the token's lifetime, so a short-lived token is not
        renewed on every request.

        Raises:
            InvalidResponseError: the reply is not a bearer token reply.
        """
        valid = True
        try:
            token_type = reply.get('token_type', 'Bearer')
            if not isinstance(token_type, str) or token_type.lower() != 'bearer':
                raise ValueError(token_type)
            access = check_token(reply['access_token'])
            refresh = reply.get('refresh_token')
            refresh = None if refresh is None else check_token(refresh)
            lifetime = _seconds(reply.get('expires_in'))
            refresh_value = reply.get('refresh_expires_in')
            refresh_lifetime = None if refresh_value == 0 else _seconds(refresh_value)
        except (KeyError, TypeError, ValueError, AttributeError):
            valid = False  # raised below, outside the handler: nothing chained
        if not valid or access is None:
            raise InvalidResponseError(f'{operation} returned an invalid token reply.')
        return cls(
            access,
            None
            if lifetime is None
            else issued_at + lifetime - min(margin, lifetime / 2),
            refresh,
            None if refresh_lifetime is None else issued_at + refresh_lifetime,
        )

    def due(self, now: float) -> bool:
        """Whether the access token should be renewed at ``now``."""
        return self.renew_at is not None and now >= self.renew_at

    def can_refresh(self, now: float) -> bool:
        """Whether the refresh token can still be used at ``now``."""
        return self.refresh_token is not None and (
            self.refresh_until is None or now < self.refresh_until
        )

    def __repr__(self) -> str:
        return f'TokenSet(renew_at={self.renew_at!r}, tokens=<hidden>)'

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError('Token sets cannot be pickled.')


class TokenSession:
    """Base class of the credentials that sign in: keeps a ``TokenSet`` and renews it.

    Subclasses implement ``_sign_in`` and may implement ``_refresh``; both return the identity
    service's token reply. ``operation`` names the sign-in in errors.

    Args:
        refresh_margin: Seconds before expiry at which the access token is renewed.
        requested_scopes: Scopes the sign-in asks for; the identity service decides.
        clock: The time source, in seconds; tests pass a fake one.
    """

    operation = 'sign-in'

    def __init__(
        self,
        *,
        refresh_margin: float = 30,
        requested_scopes: Iterable[Scope | str] | None = None,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        _check_seconds('refresh_margin', refresh_margin, allow_zero=True)
        self._requested_scopes = scope_names(requested_scopes)
        self._margin = float(refresh_margin)
        self._clock = clock
        self._lock = threading.Lock()
        self._tokens: TokenSet | None = None

    @property
    def requested_scopes(self) -> tuple[str, ...] | None:
        """The scopes the sign-in asks for, or ``None`` for the identity service's default."""
        return self._requested_scopes

    @property
    def granted_scopes(self) -> frozenset[Scope] | None:
        """Always ``None``: the scopes a sign-in grants are not known to the package."""
        return None

    def _attach(
        self,
        *,
        endpoint: str,
        ca_bundle: str | PathLike[str] | None,
        timeouts: NetworkTimeouts | None,
        transport: httpx.BaseTransport | None,
    ) -> None:
        """Called by each ``NomadClient`` the credential is given to, with its settings."""

    def access_token(self) -> str:
        """The current access token, signing in or renewing first when needed."""
        with self._lock:
            tokens = self._tokens
            if tokens is None or tokens.due(self._clock()):
                tokens = self._tokens = self._renew(tokens)
            return tokens.access_token

    def sign_out(self) -> None:
        """Forget the tokens; the next request signs in again."""
        with self._lock:
            self._tokens = None

    def _renew(self, current: TokenSet | None) -> TokenSet:
        if current is not None and current.can_refresh(self._clock()):
            assert current.refresh_token is not None
            issued_at = self._clock()
            try:
                reply = self._refresh(current.refresh_token)
            except AuthenticationError:
                reply = None  # the refresh token was refused: sign in again
            if reply is not None:
                return self._token_set(reply, issued_at)
        issued_at = self._clock()
        return self._token_set(self._sign_in(), issued_at)

    def _token_set(self, reply: Mapping[str, Any], issued_at: float) -> TokenSet:
        return TokenSet.from_reply(
            reply, issued_at=issued_at, margin=self._margin, operation=self.operation
        )

    def _sign_in(self) -> Mapping[str, Any]:
        """Sign in and return the token reply; raise ``ReauthenticationRequiredError`` if that
        needs the user."""
        raise NotImplementedError

    def _refresh(self, refresh_token: str) -> Mapping[str, Any] | None:
        """Renew with ``refresh_token`` and return the token reply, or ``None`` if this sign-in
        method cannot refresh (then it signs in again)."""
        return None

    def __repr__(self) -> str:
        return f'{type(self).__name__}()'

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError('Credentials cannot be pickled. Construct one in the worker.')
