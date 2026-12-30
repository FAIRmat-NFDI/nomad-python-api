# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Calls to an identity service: NOMAD's ``/auth/token``, or a Keycloak or other OIDC provider.

The sign-in credentials use ``IdentityClient`` for every request they make outside the NOMAD
API. It follows the request pipeline's rules where they apply:

- HTTPS only, no redirects, no proxy or ``.netrc`` settings from the environment;
- ``Accept-Encoding: identity``, and compressed replies are refused;
- small JSON replies only (64 KiB), within ``NetworkTimeouts``;
- errors carry the operation and status, never the reply body, the form, or the httpx error.
  Only the OAuth ``error`` code of a refused sign-in is kept, when it is a short plain word.
- no retries: a sign-in or a renewal is sent once.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from contextlib import closing
from http import HTTPStatus
from os import PathLike
from typing import Any
from urllib.parse import urlsplit

import httpx

from ..errors import (
    AuthenticationError,
    HttpResponseError,
    InvalidResponseError,
    TransportError,
)
from .http import _CHUNK, NetworkTimeouts, _require, _tls

MAX_IDENTITY_BYTES = 64 * 1024  # the most an identity-service reply may hold
_REFUSED = (
    HTTPStatus.BAD_REQUEST,
    HTTPStatus.UNAUTHORIZED,
)  # a refused grant (RFC 6749 §5.2)
_ERROR_CODE = re.compile(r'[a-z_]{1,40}')


def check_identity_url(url: str, name: str = 'url') -> str:
    """``url`` if it is a plain HTTPS URL: a host, no user info, query, or fragment."""
    message = f'{name} must be an HTTPS URL without user info, query, or fragment.'
    if not isinstance(url, str) or any(c.isspace() or not c.isprintable() for c in url):
        raise ValueError(message)
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError:
        raise ValueError(message) from None
    if (
        parsed.scheme != 'https'
        or not parsed.hostname
        or '@' in parsed.netloc
        or port == 0
        or parsed.query
        or parsed.fragment
        or '?' in url
        or '#' in url
    ):
        raise ValueError(message)
    return url


class IdentityClient:
    """Send form posts and JSON reads to an identity service, and read small JSON replies.

    Args:
        ca_bundle: A PEM CA bundle, for an identity service with a private certificate authority.
        timeouts: Per-phase network timeouts.
        transport: The httpx transport to send with; tests pass a fake one.
    """

    def __init__(
        self,
        *,
        ca_bundle: str | PathLike[str] | None = None,
        timeouts: NetworkTimeouts | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        _require(timeouts, NetworkTimeouts, 'timeouts')
        limits = timeouts or NetworkTimeouts()
        self._http = httpx.Client(
            transport=transport
            or httpx.HTTPTransport(verify=_tls(ca_bundle), trust_env=False),
            timeout=httpx.Timeout(
                connect=limits.connect,
                read=limits.read,
                write=limits.write,
                pool=limits.pool,
            ),
            trust_env=False,
            follow_redirects=False,
        )

    def post_form(
        self,
        operation: str,
        url: str,
        fields: Mapping[str, str],
        *,
        refused: type[AuthenticationError] = AuthenticationError,
    ) -> dict[str, Any]:
        """POST ``fields`` as a form and return the JSON object NOMAD or the provider answers.

        Raises:
            AuthenticationError: the service refused the sign-in (HTTP 400 or 401), as
                ``refused``, the sign-in method's own subclass.
            HttpResponseError: any other unsuccessful status.
            TransportError: the service could not be reached, or did not answer in time.
            InvalidResponseError: the reply is not a small JSON object.
        """
        request = self._http.build_request(
            'POST',
            check_identity_url(url),
            data=dict(fields),
            headers=self._headers(),
        )
        return self._send(operation, request, refused)

    def get_json(self, operation: str, url: str) -> dict[str, Any]:
        """GET ``url`` and return its JSON object, for example an OIDC discovery document."""
        request = self._http.build_request(
            'GET', check_identity_url(url), headers=self._headers()
        )
        return self._send(operation, request, AuthenticationError)

    def close(self) -> None:
        """Close the connections."""
        self._http.close()

    @staticmethod
    def _headers() -> dict[str, str]:
        return {'Accept': 'application/json', 'Accept-Encoding': 'identity'}

    def _send(
        self,
        operation: str,
        request: httpx.Request,
        refused: type[AuthenticationError],
    ) -> dict[str, Any]:
        failure: Exception
        try:
            with closing(self._http.send(request, stream=True)) as response:
                status = response.status_code
                if status == HTTPStatus.OK:
                    return _json_object(operation, _read(operation, response))
                if status in _REFUSED:
                    failure = refused(operation, status, error=_error_code(response))
                else:
                    failure = HttpResponseError.for_status(operation, status)
        except httpx.TransportError:
            failure = TransportError(
                f'{operation} could not reach the identity service or exceeded a network timeout.'
            )
        raise failure from None  # the httpx error may carry URLs or form fields


def _read(operation: str, response: httpx.Response) -> bytes:
    if response.headers.get('Content-Encoding', 'identity').lower() != 'identity':
        raise InvalidResponseError(
            f'{operation} returned an unsupported content encoding.'
        )
    data = bytearray()
    for chunk in response.iter_bytes(chunk_size=_CHUNK):
        if len(data) + len(chunk) > MAX_IDENTITY_BYTES:
            raise InvalidResponseError(f'{operation} response exceeded the size limit.')
        data.extend(chunk)
    return bytes(data)


def _json_object(operation: str, raw: bytes) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError):
        value = None
    if not isinstance(value, dict):
        raise InvalidResponseError(f'{operation} did not return a JSON object.')
    return value


def _error_code(response: httpx.Response) -> str | None:
    """The OAuth ``error`` code of a refusal, if it is a short plain word; nothing else is kept."""
    try:
        value = json.loads(_read('', response))
    except (InvalidResponseError, ValueError, RecursionError, httpx.HTTPError):
        return None
    code = value.get('error') if isinstance(value, dict) else None
    return code if isinstance(code, str) and _ERROR_CODE.fullmatch(code) else None
