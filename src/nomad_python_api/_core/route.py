# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""``Route``: what one NOMAD route is, as NOMAD declares it.

Every generated operation (``api/<group>/<operation>.py``) holds one ``Route`` and passes it to the
client it receives. A route's reply is read with NOMAD's own model::

    route = Route(key="datasets.get_dataset", method="GET", path="/datasets/{dataset_id}",
                  scopes=frozenset({"datasets:read"}), response=lambda: DatasetResponse)
    route.parse({"dataset_id": "DS1", "data": {...}})     # DatasetResponse
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import Any, Literal

from pydantic import TypeAdapter, ValidationError

from ..errors import InvalidResponseError

__all__ = ['Route']


@dataclass(frozen=True, kw_only=True)
class Route:
    """One NOMAD route, as NOMAD declares it.

    ``scopes`` is ``None`` when NOMAD declares no authentication for the route. ``response`` returns
    NOMAD's reply type when called (imported lazily); ``None`` means the reply is returned as JSON.
    ``retryable`` marks read-only POSTs; ``max_response_bytes`` raises the reply size limit.
    """

    key: str
    method: str
    path: str
    summary: str = ''
    status: int = 200
    scopes: frozenset[str] | None = frozenset()
    login: bool = False
    body: Literal['json', 'form', 'multipart'] | None = None
    binary: bool = False
    file_path_params: frozenset[str] = frozenset()
    retryable: bool | None = None
    max_response_bytes: int | None = None
    response: Callable[[], Any] | None = None

    @property
    def is_write(self) -> bool:
        """Whether the route may change data: neither a GET nor a read-only POST."""
        return self.method != 'GET' and not self.retryable

    def parse(self, data: object) -> Any:
        """``data`` as NOMAD's reply type, or unchanged when the route declares none."""
        if self.response is None:
            return data
        try:
            return _adapter(self.response()).validate_python(data)
        except ValidationError:
            pass  # raised below, outside the handler: no chained error carries the reply
        raise InvalidResponseError(
            f"{self.key} returned a reply that does not match NOMAD's model."
        )


@cache
def _adapter(kind: Any) -> TypeAdapter[Any]:
    return TypeAdapter(kind)
