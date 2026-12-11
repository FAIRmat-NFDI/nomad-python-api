"""NOMAD's own Pydantic models, inherited by the SDK's record types instead of re-created.

``nomad_model("module:Name")`` imports one of NOMAD's classes (lazily, cached). ``record(ref)``
derives a frozen subclass that only changes how strictly it reads: extra fields are ignored and
inputs are never echoed in validation errors. Fields come from NOMAD; SDK subclasses add behaviour.
"""

from __future__ import annotations

import importlib
from functools import cache
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

_RECORD = ConfigDict(extra="ignore", hide_input_in_errors=True, frozen=True)


@cache
def nomad_model(ref: str) -> Any:
    """NOMAD's class at ``module:attribute`` (imported on first use)."""
    module, _, attr = ref.partition(":")
    return getattr(importlib.import_module(module), attr)


def record(ref: str, *, hidden: frozenset[str] | set[str] = frozenset()) -> Any:
    """Base class for an SDK record type: NOMAD's model at ``ref``, inherited, read tolerantly and frozen.

    Subclasses add behaviour (methods, properties, client links). They may narrow a field's type
    where NOMAD's declaration is too loose; that is the only kind of field they declare. ``hidden``
    fields (user IDs, emails) stay out of ``repr``.
    """
    base = nomad_model(ref)
    secret = frozenset(hidden)

    def __repr_args__(self: BaseModel) -> Any:
        return [(k, v) for k, v in super(cls, self).__repr_args__() if k not in secret]

    cls = type(base.__name__, (base,), {"model_config": _RECORD, "__module__": __name__,
                                        "__qualname__": base.__qualname__, "__repr_args__": __repr_args__})
    return cls


def empty_if_none(*fields: str) -> Any:
    """A validator for narrowed tuple fields: NOMAD's ``null`` list reads as ``()``.

    Use in a record's class body: ``_lists = empty_if_none("coauthors", "viewers")``.
    """
    return field_validator(*fields, mode="before")(lambda cls, value: () if value is None else value)


class Pagination(record("nomad.app.v1.models.pagination:PaginationResponse",       # type: ignore[misc]
                        hidden={"page_url", "next_page_url", "prev_page_url", "first_page_url"})):
    """Pagination metadata of a NOMAD listing (NOMAD's ``PaginationResponse``)."""

    total: int = Field(ge=0, strict=True)
