# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""``NomadClient``: one NOMAD deployment, one credential, and the rules every call follows.

The client is the ``Caller`` that the generated REST functions receive: it turns a ``Route``
plus parameters into a request through the request pipeline (token, scope policy, retries for
reads only, size limits, timeouts) and reads the reply with NOMAD's own model.
"""

from __future__ import annotations

import os
import warnings
from collections.abc import Callable, Iterable, Mapping
from datetime import date, datetime
from enum import Enum
from http import HTTPStatus
from os import PathLike
from types import TracebackType
from typing import TYPE_CHECKING, Any, NoReturn, SupportsIndex
from urllib.parse import urlencode

import httpx
from pydantic import BaseModel

from ._core.http import (
    MAX_RESPONSE_BYTES,
    ConnectionLimits,
    NetworkTimeouts,
    NomadTransport,
    Operation,
    OperationInfo,
    RequestPipeline,
    RetryPolicy,
    _Borrowed,
)
from ._core.route import Route
from ._scopes import Scope, as_scopes, scope_names
from .api.users import read_users_me
from .auth import AnonymousCredential, Credential, PatOperations
from .auth._credentials import as_credential
from .auth._session import TokenSession
from .errors import (
    HttpResponseError,
    InvalidResponseError,
    NomadError,
    NotSignedInError,
    PoolTimeoutError,
    ScopeNotAllowedError,
    TransportError,
    WriteOutcomeUnknownError,
)
from .types import Response, UploadFiles

if TYPE_CHECKING:
    from .models import User

URL_VARIABLE = 'NOMAD_URL'


class NomadClient:
    """Call one NOMAD deployment.

    Example::

        client = NomadClient()                                    # $NOMAD_URL, else NOMAD Central
        client = NomadClient("https://oasis.example.org/nomad-oasis/api/v1",
                             credential=os.environ["NOMAD_PAT"])
        get_dataset.sync("DS1", client=client)       # a generated operation, the client injected

    Args:
        url: The deployment's API base URL (``https://.../api/v1``) or ``"prod"`` for NOMAD
            Central. Defaults to the ``NOMAD_URL`` environment variable, else NOMAD Central.
        credential: Who the requests are sent as. A token string (personal access token or
            JWT) or a ``Credential`` from ``nomad_python_api.auth``, whose token is sent as
            ``Authorization: Bearer`` and asked for again on every request. ``None`` sends
            anonymous requests, which see public data only.
        enforced_scopes: A local limit on what the client attempts, checked before any request.
            It never widens what the token grants. Routes that declare no scope are refused.
        ca_bundle: A PEM CA bundle, for a deployment with a private certificate authority.
        pool_limits: Limits of the client's connection pool.
        timeouts: Per-phase network timeouts.
        retry_policy: Retries for reads and read-only POSTs; writes are never retried.
        transport: A caller-owned connection pool shared by several clients.
        http_client: A trusted, caller-owned ``httpx.Client`` to send with.

    Raises:
        TypeError, ValueError: for an invalid URL, credential, or setting, before any request.
    """

    def __init__(  # noqa: PLR0913 (keyword-only settings, documented one by one)
        self,
        url: str | None = None,
        *,
        credential: str | Credential | None = None,
        enforced_scopes: Iterable[Scope] | None = None,
        ca_bundle: str | PathLike[str] | None = None,
        pool_limits: ConnectionLimits | None = None,
        timeouts: NetworkTimeouts | None = None,
        retry_policy: RetryPolicy | None = None,
        transport: NomadTransport | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._credential = as_credential(credential)
        self._pipeline = RequestPipeline(
            endpoint=url or os.environ.get(URL_VARIABLE) or 'prod',
            credential=self._credential,
            enforced_scopes=enforced_scopes,
            ca_bundle=ca_bundle,
            pool_limits=pool_limits,
            timeouts=timeouts,
            retry_policy=retry_policy,
            transport=transport,
            http_client=http_client,
        )
        _warn_beyond_granted(self.enforced_scopes, self._credential)
        if isinstance(self._credential, TokenSession):  # signs in: give it the settings
            self._credential._attach(
                endpoint=self._pipeline.endpoint,
                ca_bundle=ca_bundle if transport is None else transport.ca_bundle,
                timeouts=timeouts,
                transport=None if transport is None else _Borrowed(transport),
            )

    @property
    def endpoint(self) -> str:
        """The deployment's API base URL."""
        return self._pipeline.endpoint

    @property
    def enforced_scopes(self) -> frozenset[Scope] | None:
        """The local scope policy, or ``None`` for no local limit."""
        return self._pipeline.enforced_scopes

    @property
    def pats(self) -> PatOperations:
        """The signed-in account's personal access tokens: create, list, rotate, revoke."""
        return PatOperations(self)

    def me(self) -> User:
        """The account this client acts as: NOMAD's own ``User``.

        Use it to check a sign-in before doing real work::

            me = client.me()
            print(me.username)

        Raises:
            NotSignedInError: the client is anonymous; nothing was sent.
            ClientAuthenticationError: NOMAD rejected the credential (HTTP 401).
            AuthorizationError: the token lacks the ``users:read`` scope (HTTP 403).
        """
        if isinstance(self._credential, AnonymousCredential):
            raise NotSignedInError(read_users_me.ROUTE.key)
        return read_users_me.sync(client=self)

    def call(  # noqa: PLR0913 (one keyword per part of a request, as Caller.call)
        self,
        route: Route,
        *,
        path: Mapping[str, Any] | None = None,
        query: Mapping[str, Any] | None = None,
        headers: Mapping[str, Any] | None = None,
        body: object = None,
        files: UploadFiles | None = None,
        sink: Callable[[bytes], object] | None = None,
    ) -> Response[Any]:
        """Send ``route``; the reply's ``parsed`` is NOMAD's model (see ``types.Caller``).

        Raises:
            ScopeNotAllowedError: the client's scope policy forbids the route; nothing was sent.
            HttpResponseError: NOMAD answered with an error status (401, 403, 429 as subclasses).
            TransportError: NOMAD could not be reached; reads were retried first.
            InvalidResponseError: the reply does not match NOMAD's model or is too large.
            WriteOutcomeUnknownError: a write may or may not have taken effect.
        """
        if route.binary and sink is None:
            raise TypeError(
                f'{route.key} returns binary data: pass sink=<callable taking bytes>.'
            )
        if self.enforced_scopes is not None and not route.scopes:
            raise ScopeNotAllowedError(
                route.key, frozenset()
            )  # NOMAD declares no scope: fail closed
        operation = Operation(
            OperationInfo(route.key, route.summary, as_scopes(route.scopes or ())),
            route.method,
            route.path,
            success_status=route.status,
            retryable=route.retryable,
            file_path_parameters=route.file_path_params,
        )
        request: dict[str, Any] = {
            'path_parameters': {
                key: str(_plain(value)) for key, value in (path or {}).items()
            },
            'query': httpx.QueryParams(
                {k: _plain(v) for k, v in (query or {}).items() if v is not None}
            )
            or None,
            'headers': {
                k: str(_plain(v)) for k, v in (headers or {}).items() if v is not None
            },
            **_body(route, body, files),
        }
        failure: NomadError
        try:
            if route.binary:
                assert sink is not None
                reply = self._pipeline.stream_detailed(operation, sink=sink, **request)
                return Response(
                    HTTPStatus(reply.status_code), b'', reply.headers, reply.value
                )
            limit = route.max_response_bytes or MAX_RESPONSE_BYTES
            reply = self._pipeline.send_detailed(
                operation, max_response_bytes=limit, **request
            )
            return Response(
                HTTPStatus(reply.status_code),
                reply.content,
                reply.headers,
                route.parse(reply.value),
            )
        except PoolTimeoutError:
            raise  # never sent
        except (TransportError, InvalidResponseError):
            if not route.is_write:
                raise
            failure = WriteOutcomeUnknownError(route.key)
        except HttpResponseError as error:
            if not (
                route.is_write and error.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR
            ):
                raise
            failure = WriteOutcomeUnknownError(route.key, error.status_code)
        raise failure  # outside the handler: nothing chained

    def close(self) -> None:
        """Close the client and the connections it owns; shared pools and clients stay open."""
        self._pipeline.close()

    def __enter__(self) -> NomadClient:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def __repr__(self) -> str:
        return f'NomadClient({self.endpoint!r})'

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError('NOMAD clients cannot be pickled. Construct one in the worker.')


def _warn_beyond_granted(
    enforced: frozenset[Scope] | None, credential: Credential
) -> None:
    """Warn when ``enforced_scopes`` allows scopes the credential is known not to have."""
    granted = getattr(credential, 'granted_scopes', None)
    if enforced is None or not isinstance(granted, frozenset):
        return
    if beyond := enforced - granted:
        warnings.warn(
            f'enforced_scopes allows {scope_names(beyond)}, which the token was not granted; '
            'NOMAD will refuse operations that need them.',
            UserWarning,
            stacklevel=3,
        )


def _plain(value: Any) -> Any:
    """A parameter value as NOMAD reads it from a URL or header."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_plain(item) for item in value]
    return value


def _json(body: object) -> object:
    if isinstance(body, BaseModel):
        return body.model_dump(mode='json', by_alias=True, exclude_unset=True)
    return dict(body) if isinstance(body, Mapping) else body


def _body(route: Route, body: object, files: UploadFiles | None) -> dict[str, Any]:
    """The pipeline's body arguments for ``route``: JSON, a form, or multipart files."""
    if files is not None and route.body != 'multipart':
        raise TypeError(f'{route.key} takes no file upload.')
    if body is not None and route.body is None:
        raise TypeError(f'{route.key} takes no request body.')
    if route.body == 'multipart':  # files, plus form fields given as ``body``
        return {
            'files': files or [],
            'form': {k: str(_plain(v)) for k, v in _fields(body).items()},
        }
    if body is None:
        return {}
    if route.body == 'form':
        encoded = urlencode(
            {k: _plain(v) for k, v in _fields(body).items()}, doseq=True
        )
        return {
            'content': [encoded.encode()],
            'content_type': 'application/x-www-form-urlencoded',
        }
    return {'json_body': _json(body)}


def _fields(body: object) -> dict[str, Any]:
    """Form fields from a mapping or model, without ``None`` values."""
    fields = _json(body) if body is not None else {}
    if not isinstance(fields, Mapping):
        raise TypeError('Form fields must be a mapping or a model.')
    return {key: value for key, value in fields.items() if value is not None}
