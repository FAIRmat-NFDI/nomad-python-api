# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Types shared by the client and the generated operations: ``Response``, ``Caller``, ``UploadFiles``.

As in openapi-python-client, every operation has ``sync`` (the parsed reply) and
``sync_detailed`` (a ``Response`` with the status code and headers as well)::

    reply = get_dataset.sync_detailed("DS1", client=client)
    reply.status_code, reply.headers["content-type"], reply.parsed     # HTTPStatus.OK, ..., DatasetResponse
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from http import HTTPStatus
from typing import IO, TYPE_CHECKING, Any, Generic, Protocol, TypeVar

if TYPE_CHECKING:
    from ._core.route import Route

__all__ = ['Caller', 'Response', 'UploadFiles']

T = TypeVar('T')

UploadFiles = Sequence[tuple[str, tuple[str, IO[bytes], str]]]
"""Multipart uploads: ``(field, (filename, file, content type))`` pairs; files are streamed."""


@dataclass(frozen=True)
class Response(Generic[T]):
    """One NOMAD reply: its status, headers, raw body, and the body as NOMAD's model.

    ``content`` is empty for streamed downloads (the bytes went to the ``sink``; ``parsed`` is
    their count) and for replies without a body.
    """

    status_code: HTTPStatus
    content: bytes = field(repr=False)
    headers: Mapping[str, str] = field(repr=False)
    parsed: T


class Caller(Protocol):
    """Sends a ``Route`` and returns the reply. ``NomadClient`` implements it; tests may pass their own.

    ``path`` fills the path template, ``query`` and ``headers`` are sent as given (``None``
    values are left out), ``body`` is a NOMAD model or a mapping, ``files`` are multipart uploads,
    and ``sink`` receives a binary reply in chunks (``parsed`` is then the byte count).
    """

    def call(  # noqa: PLR0913 (one keyword per part of a request)
        self,
        route: Route,
        *,
        path: Mapping[str, Any] | None = None,
        query: Mapping[str, Any] | None = None,
        headers: Mapping[str, Any] | None = None,
        body: object = None,
        files: UploadFiles | None = None,
        sink: Callable[[bytes], object] | None = None,
    ) -> Response[Any]: ...
