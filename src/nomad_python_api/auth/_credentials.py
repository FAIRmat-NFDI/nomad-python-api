# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Credentials: what a client sends to prove who it is.

A credential gives the client a bearer token, or ``None`` for anonymous requests. The client asks
for it on every request, so a credential can hand out a new token when the old one expires.
"""

from __future__ import annotations

from typing import NoReturn, Protocol, SupportsIndex, runtime_checkable

from .._core.http import check_token


@runtime_checkable
class Credential(Protocol):
    """Anything with an ``access_token()`` method can sign a client's requests.

    The client calls ``access_token()`` before every request and sends the result as
    ``Authorization: Bearer <token>``; ``None`` sends the request without the header.
    """

    def access_token(self) -> str | None:
        """The bearer token for the next request, or ``None`` for an anonymous request."""
        ...


class TokenCredential:
    """A fixed token: a personal access token, or a JWT you obtained yourself.

    Example::

        credential = TokenCredential(os.environ["NOMAD_PAT"])
        client = NomadClient(credential=credential)

    ``NomadClient(credential="...")`` with a plain string does the same.

    Raises:
        ValueError: ``token`` is not one token, for example empty, with whitespace, or with
            the ``Bearer`` prefix.
    """

    __slots__ = ('_token',)

    def __init__(self, token: str) -> None:
        if token is None:
            raise ValueError(
                'TokenCredential needs a token; use AnonymousCredential().'
            )
        self._token = check_token(token)

    def access_token(self) -> str | None:
        """The token, the same for every request."""
        return self._token

    def __repr__(self) -> str:
        return 'TokenCredential(<hidden>)'

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError('Credentials cannot be pickled. Construct one in the worker.')


class AnonymousCredential:
    """No sign-in: requests carry no ``Authorization`` header and see public data only.

    ``NomadClient(credential=None)``, the default, does the same.
    """

    __slots__ = ()

    def access_token(self) -> str | None:
        """Always ``None``."""
        return None

    def __repr__(self) -> str:
        return 'AnonymousCredential()'


def as_credential(value: str | Credential | None) -> Credential:
    """The credential for ``NomadClient(credential=value)``.

    A string becomes a ``TokenCredential`` and ``None`` an ``AnonymousCredential``, so the client
    has one way to get its token.

    Raises:
        TypeError: ``value`` is neither a string, ``None``, nor a ``Credential``.
        ValueError: ``value`` is a string that is not one token.
    """
    if value is None:
        return AnonymousCredential()
    if isinstance(value, str):
        return TokenCredential(value)
    if isinstance(value, Credential):
        return value
    raise TypeError(
        'credential must be a token string, None, or a credential with access_token(); '
        f'got {type(value).__name__}.'
    )
