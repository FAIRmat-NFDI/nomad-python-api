"""Turn the SDK's typed inputs into the REST shapes NOMAD expects.

Operations accept both: typed objects (``F`` fields and conditions, ``A`` archive
selections, queries) and the REST-shaped dicts NOMAD documents. The objects are
recognised by their attributes, so this module needs no import of the data layer.
"""

from collections.abc import Mapping, Sequence
from typing import Any


def query_value(query: Any) -> dict[str, Any] | None:
    """A search query from a ``Condition``, an ``EntryQuery``, or a dict."""
    if query is None:
        return None
    if isinstance(query, Mapping):
        return dict(query)
    inner = getattr(query, "query", None)
    if isinstance(inner, Mapping):
        return dict(inner)
    raise TypeError("query= takes a condition (F.x == …), a query (Entries(…).filter(…)), or a dict.")


def metadata_required(required: Any) -> dict[str, Any] | None:
    """Which metadata fields to return, from fields (``[F.entry_id, F.mainfile]``) or a dict."""
    if required is None:
        return None
    if isinstance(required, Mapping):
        return dict(required)
    items = [required] if hasattr(required, "path") else required
    if isinstance(items, Sequence) and not isinstance(items, (str, bytes)):
        paths = [item.path if hasattr(item, "path") else item for item in items]
        if all(isinstance(p, str) and p for p in paths):
            return {"include": paths}
    raise TypeError("required= takes fields ([F.entry_id, F.results.material]) or a dict.")


def archive_required(required: Any) -> Mapping[str, Any] | str:
    """Which archive branches to return, from ``A`` selections, ``"*"``, or a dict."""
    if required == "*":
        return "*"
    if isinstance(required, Mapping):
        return dict(required)
    selection = getattr(required, "required", None)
    if selection is not None:
        return selection
    if isinstance(required, Sequence) and not isinstance(required, (str, bytes)) and required:
        merged: Any = None
        for item in required:
            part = archive_required(item)
            merged = part if merged is None else merge_required(merged, part)
        return merged
    raise ValueError("required must select archive sections, e.g. A.results.material, {'results': '*'}, "
                     "or '*' for all.")


def order_value(order_by: Any) -> str | None:
    """A sort field from ``F.…`` or its dotted name."""
    if order_by is None or isinstance(order_by, str):
        return order_by
    path = getattr(order_by, "path", None)
    if isinstance(path, str):
        return path
    raise TypeError("order_by= takes a field (F.entry_create_time) or its dotted name.")


def merge_required(a: Any, b: Any) -> Any:
    """Combine two ``required`` selections; ``"*"`` covers everything below it."""
    if a == "*" or b == "*":
        return "*"
    merged = dict(a)
    for key, value in b.items():
        merged[key] = merge_required(merged[key], value) if key in merged else value
    return merged
