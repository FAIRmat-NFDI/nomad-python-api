# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""A stand-in NOMAD deployment for offline tests.

``FakeNomad`` answers requests the way a NOMAD deployment would, from handlers registered per
method and path template, and records every request so tests can check what the client sent::

    nomad = FakeNomad()

    @nomad.route("GET", "/datasets/{dataset_id}")
    def dataset(request, dataset_id):
        return {"dataset_id": dataset_id, "dataset_name": "Si"}

    with httpx.Client(transport=nomad.transport) as http:
        http.get(nomad.url("/datasets/DS1")).json()      # {"dataset_id": "DS1", ...}
    nomad.last.url.path                                   # "/api/v1/datasets/DS1"

A handler returns an ``httpx.Response``, or JSON-serialisable data for a 200 reply. Requests that
match no route go to ``respond`` (by default a 404 like NOMAD's), which a test can replace.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any, TypeVar, overload

import httpx

from nomad_python_api import NomadClient
from nomad_python_api._core.http import NomadTransport, RequestPipeline
from nomad_python_api.auth import TokenCredential

BASE_URL = 'https://nomad.example.org/api/v1'
Handler = Callable[..., Any]
H = TypeVar('H', bound=Handler)


def nomad_info(**fields: Any) -> dict[str, Any]:
    """A ``GET /info`` reply with every field NOMAD's ``InfoModel`` requires, plus ``fields``."""
    return {
        'version': '2.0.1',
        'deployment': 'test',
        'oasis': False,
        'parsers': [],
        'metainfo_packages': [],
        'codes': [],
        'normalizers': [],
        **fields,
    }


def not_found(request: httpx.Request) -> httpx.Response:
    """NOMAD's reply for an unknown route or resource."""
    return httpx.Response(404, json={'detail': 'Not found'})


class FakeNomad:
    """A NOMAD deployment's API, faked: routes by method and path template, requests recorded."""

    def __init__(self, base_url: str = BASE_URL) -> None:
        self.base_url = base_url.rstrip('/')
        self._prefix = httpx.URL(self.base_url).path.rstrip('/')
        self._routes: list[tuple[str, re.Pattern[str], Handler]] = []
        self.requests: list[httpx.Request] = []
        self.respond: Callable[[httpx.Request], httpx.Response] = not_found

    def url(self, path: str) -> str:
        """The full URL of an API path, e.g. ``url("/datasets")``."""
        return self.base_url + path

    @overload
    def route(self, method: str, path: str) -> Callable[[H], H]: ...
    @overload
    def route(self, method: str, path: str, reply: Any) -> Any: ...
    def route(self, method: str, path: str, reply: Any = None) -> Any:
        """Register a handler for ``method`` and ``path``.

        In ``path``, ``{name}`` matches one segment and ``{name:path}`` the rest of the path, as in
        NOMAD's routes. Use it as a decorator, or pass ``reply`` (a response, data, or a handler).
        """
        segment = re.sub(r'\\\{(\w+)\\\}', r'(?P<\1>[^/]+)', re.escape(path))
        pattern = re.compile(
            re.sub(r'\\\{(\w+):path\\\}', r'(?P<\1>.+)', segment) + '/?'
        )

        def register(handler: Any) -> Any:
            target = handler if callable(handler) else (lambda request, **_: handler)
            self._routes.append((method.upper(), pattern, target))
            return handler

        return register if reply is None else register(reply)

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Answer one request: the first matching route, else ``respond``."""
        self.requests.append(request)
        path = request.url.path
        path = path[len(self._prefix) :] if path.startswith(self._prefix) else path
        for method, pattern, handler in self._routes:
            found = pattern.fullmatch(path)
            if method == request.method and found:
                reply = handler(request, **found.groupdict())
                return (
                    reply
                    if isinstance(reply, httpx.Response)
                    else httpx.Response(200, json=reply)
                )
        return self.respond(request)

    @property
    def transport(self) -> httpx.MockTransport:
        """An httpx transport that sends every request to this fake."""
        return httpx.MockTransport(self.handle)

    @property
    def last(self) -> httpx.Request:
        """The most recent request (``AssertionError`` if none was sent)."""
        assert self.requests, 'no request was sent to the fake NOMAD'
        return self.requests[-1]


def fake_pipeline(fake: FakeNomad, **options: Any) -> Any:
    """A ``RequestPipeline`` whose own httpx client sends to ``fake`` (via a shared ``NomadTransport``).

    ``options`` are the pipeline's keyword arguments; the credential defaults to the token ``"test-token"``.
    """
    pool = NomadTransport()
    pool._http = fake.transport  # ty: ignore[invalid-assignment]
    options.setdefault('credential', TokenCredential('test-token'))
    return RequestPipeline(endpoint=fake.base_url, transport=pool, **options)


def fake_client(fake: FakeNomad, **options: Any) -> Any:
    """A ``NomadClient`` whose requests go to ``fake``; ``options`` are the client's keyword arguments."""
    pool = NomadTransport()
    pool._http = fake.transport  # ty: ignore[invalid-assignment]
    options.setdefault('credential', 'test-token')
    return NomadClient(fake.base_url, transport=pool, **options)
