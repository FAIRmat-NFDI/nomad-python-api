# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Errors raised by nomad-python-api.

Every failure derives from ``NomadError``, so one ``except NomadError`` catches them all.
The tree, by when the failure happens:

- before sending: ``ScopeNotAllowedError`` and ``NotSignedInError`` (nothing was sent);
- while sending: ``TransportError`` and its ``PoolTimeoutError``;
- after NOMAD answered: ``HttpResponseError`` (``ClientAuthenticationError`` 401,
  ``AuthorizationError`` 403, ``RateLimitError`` 429) and ``InvalidResponseError``;
- a write whose outcome is not known: ``WriteOutcomeUnknownError``;
- signing in: ``AuthenticationError``, with ``PasswordAuthenticationError``,
  ``BrowserAuthenticationError``, and ``ReauthenticationRequiredError``.

Feature areas add their own subclasses (for example a not-found error per resource), each with
its own ``guidance``::

    try:
        get_dataset.sync("DS1", client=client)
    except AuthorizationError as error:
        print(error.status_code, error)     # 403 ... Check the token's scopes and ...
"""

from __future__ import annotations

from ._scopes import Scope, scope_names

__all__ = [
    'AuthenticationError',
    'AuthorizationError',
    'BrowserAuthenticationError',
    'ClientAuthenticationError',
    'HttpResponseError',
    'InvalidResponseError',
    'NomadError',
    'NotSignedInError',
    'PasswordAuthenticationError',
    'PoolTimeoutError',
    'RateLimitError',
    'ReauthenticationRequiredError',
    'ScopeNotAllowedError',
    'TransportError',
    'WriteOutcomeUnknownError',
]


class NomadError(Exception):
    """Base class of every failure this package raises."""


# Before sending -------------------------------------------------------------------------------


class ScopeNotAllowedError(NomadError):
    """The client's own scope policy (``enforced_scopes``) blocks the operation; nothing was sent."""

    def __init__(self, operation: str, missing_scopes: frozenset[Scope]) -> None:
        self.operation, self.missing_scopes = operation, missing_scopes
        super().__init__(
            f"{operation} requires scopes outside this client's policy: {scope_names(missing_scopes)}."
            if missing_scopes
            else f'{operation} declares no scope, so a client with enforced scopes does not send it.'
        )


class NotSignedInError(NomadError):
    """The operation needs a signed-in account, and the client is anonymous; nothing was sent."""

    guidance = (
        'Pass credential= to NomadClient: a personal access token, or a credential from '
        'nomad_python_api.auth.'
    )

    def __init__(self, operation: str) -> None:
        self.operation = operation
        super().__init__(
            f'{operation} needs a signed-in account, and this client is anonymous. '
            f'{self.guidance}'
        )


# While sending --------------------------------------------------------------------------------


class TransportError(NomadError):
    """A connection, timeout, or other HTTP transport failure."""


class PoolTimeoutError(TransportError):
    """No connection became free in time, so the request was never sent."""


# After NOMAD answered -------------------------------------------------------------------------


class HttpResponseError(NomadError):
    """NOMAD answered with an unsuccessful or unexpected status.

    Subclasses set ``guidance``, the hint at the end of the message. ``for_status`` picks the
    subclass for the statuses that mean the same thing on every route (401, 403, 429).
    """

    guidance = 'Check the operation and deployment.'

    def __init__(
        self, operation: str, status_code: int, *, guidance: str | None = None
    ) -> None:
        self.operation, self.status_code = operation, status_code
        super().__init__(
            f'{operation} failed with HTTP {status_code}. {guidance or self.guidance}'
        )

    @classmethod
    def for_status(cls, operation: str, status_code: int) -> HttpResponseError:
        """The error for ``status_code``: a 401/403/429 subclass, else ``cls`` itself."""
        return _BY_STATUS.get(status_code, cls)(operation, status_code)


class ClientAuthenticationError(HttpResponseError):
    """NOMAD rejected the credential (HTTP 401)."""

    guidance = 'Check the token and its issuing deployment.'


class AuthorizationError(HttpResponseError):
    """NOMAD refused access (HTTP 403)."""

    guidance = "Check the token's scopes and the account's resource access."


class RateLimitError(HttpResponseError):
    """NOMAD throttled the request (HTTP 429)."""

    guidance = 'Wait before issuing another request.'


_BY_STATUS: dict[int, type[HttpResponseError]] = {
    401: ClientAuthenticationError,
    403: AuthorizationError,
    429: RateLimitError,
}


class InvalidResponseError(NomadError):
    """NOMAD's reply could not be read safely as the expected model."""


# Unknown outcome ------------------------------------------------------------------------------


class WriteOutcomeUnknownError(NomadError):
    """A write may or may not have taken effect, e.g. the connection broke after it was sent.

    Retrying blindly could apply it twice, so check the server state first. Feature areas
    subclass it with their own ``guidance``.
    """

    guidance = 'Verify the server state before another write.'

    def __init__(
        self,
        operation: str,
        status_code: int | None = None,
        *,
        guidance: str | None = None,
    ) -> None:
        self.operation, self.status_code = operation, status_code
        super().__init__(
            f'The outcome of {operation} is unknown. {guidance or self.guidance}'
        )


# Signing in -----------------------------------------------------------------------------------


class AuthenticationError(NomadError):
    """Signing in failed: the identity service refused the sign-in or the renewal.

    ``error`` is the identity service's short OAuth error code, such as ``"invalid_grant"``, when
    it sent one; the rest of its reply is never kept. Sign-in methods subclass it with their own
    ``guidance``.
    """

    guidance = 'Check the sign-in details, or sign in again.'

    def __init__(
        self,
        operation: str,
        status_code: int | None = None,
        *,
        error: str | None = None,
        guidance: str | None = None,
    ) -> None:
        self.operation, self.status_code, self.error = operation, status_code, error
        status = f' with HTTP {status_code}' if status_code is not None else ''
        code = f' ({error})' if error else ''
        super().__init__(
            f'{operation} failed{status}{code}. {guidance or self.guidance}'
        )


class ReauthenticationRequiredError(AuthenticationError):
    """The sign-in session ended and cannot be renewed without you, for example in the browser."""

    guidance = 'The sign-in session ended: sign in again.'


class PasswordAuthenticationError(AuthenticationError):
    """The deployment refused the username and password (HTTP 401).

    NOMAD gives the same answer for a wrong pair and for a deployment that does not allow password
    sign-in, so the message mentions both.
    """

    guidance = (
        'Check the username and password. If they are right, this deployment may not allow '
        'password sign-in: use a personal access token instead.'
    )


class BrowserAuthenticationError(AuthenticationError):
    """Browser sign-in did not finish: no browser, no answer in time, or the provider refused.

    ``error`` is the provider's short error code, such as ``"access_denied"``, when it sent one.
    """

    guidance = (
        'Try again with credential.authenticate(), or use a personal access token.'
    )
