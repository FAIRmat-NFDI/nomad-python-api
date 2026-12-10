"""NOMAD's own Pydantic models, inherited instead of re-created.

``nomad_model("module:Name")`` imports one of NOMAD's classes (lazily, cached). ``tolerant(cls)``
derives a subclass that only changes how strictly it reads: extra fields are ignored and inputs are
never echoed in validation errors. Fields always come from NOMAD; SDK subclasses add behaviour only.
"""

from __future__ import annotations

import datetime
import importlib
import json
from functools import cache
from typing import Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

_TOLERANT = ConfigDict(extra="ignore", hide_input_in_errors=True)
_NAMES: dict[str, Any] = {
    "str": str, "int": int, "float": float, "bool": bool, "bytes": bytes, "None": type(None),
    "Any": Any, "datetime": datetime.datetime, "date": datetime.date,
}


@cache
def nomad_model(ref: str) -> Any:
    """NOMAD's class at ``module:attribute`` (imported on first use)."""
    module, _, attr = ref.partition(":")
    return getattr(importlib.import_module(module), attr)


@cache
def tolerant(cls: type[BaseModel]) -> type[BaseModel]:
    """A subclass of NOMAD's ``cls`` that ignores unknown fields and hides inputs in errors."""
    return type(cls.__name__, (cls,), {"model_config": _TOLERANT, "__module__": __name__,
                                       "__doc__": cls.__doc__, "__qualname__": cls.__qualname__})


def python_type(tree: object) -> Any:
    """Rebuild a type from its manifest description. Models met directly or inside containers are
    tolerant subclasses; the models nested in their fields stay NOMAD's own classes."""
    if isinstance(tree, str):
        return _NAMES.get(tree, Any)
    (kind, value), = tree.items()                                  # type: ignore[union-attr]
    if kind == "model":
        cls = nomad_model(value)
        return tolerant(cls) if isinstance(cls, type) and issubclass(cls, BaseModel) else cls
    if kind == "literal":
        return Literal[tuple(value)]
    args = tuple(python_type(v) for v in value)
    if kind == "union":
        return Union[args]                                         # noqa: UP007 (built at runtime)
    if kind == "dict":
        return dict[args] if len(args) == 2 else dict[str, Any]   # type: ignore[valid-type]
    return list[args[0] if args else Any]                          # type: ignore[valid-type]


@cache
def _adapter(tree_json: str) -> TypeAdapter[Any]:
    return TypeAdapter(python_type(json.loads(tree_json)))


def parse(tree: object, data: object) -> Any:
    """Validate ``data`` against the manifest type ``tree`` (raises ``pydantic.ValidationError``)."""
    return _adapter(json.dumps(tree, sort_keys=True)).validate_python(data)


_RECORD = ConfigDict(extra="ignore", hide_input_in_errors=True, frozen=True)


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
