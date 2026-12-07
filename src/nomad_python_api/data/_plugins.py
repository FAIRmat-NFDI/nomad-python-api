"""Resolution of schema classes installed in the local Python environment.

Remote JSON Schema remains useful for inspection, but the SDK never turns it
into parallel Python classes and never downloads or executes plugin source.
"""

from __future__ import annotations

import re
from typing import Any

from ._metainfo import section_class

_SCHEMA_URL = re.compile(r"/schemas/(?P<name>[^/@]+)(?:@(?P<id>[a-f0-9]+))?$")


def split_schema_url(url: str) -> tuple[str, str | None]:
    """Return the qualified name and optional definition ID from a schema URL."""
    match = _SCHEMA_URL.search(url or "")
    if match:
        return match["name"], match["id"]
    name, _, definition_id = (url or "").partition("@")
    return name, definition_id or None


def installed_class(name: Any) -> type | None:
    """The locally installed class for a qualified name or schema URL, or ``None``.

    Deliberately uncached here: ``section_class`` caches per registry state, so a
    plugin imported later in the session is found on the next lookup.
    """
    if not isinstance(name, str) or not name:
        return None
    return section_class(split_schema_url(name)[0])


def python_source(classes: list[type], *, title: str) -> str:
    """Return explicit imports for native classes already installed locally.

    This intentionally does not synthesize classes from deployment JSON Schema.
    Oasis users install the matching plugin distribution and import its classes.
    """
    lines = [f'"""{title}"""', ""]
    for cls in sorted(set(classes), key=lambda item: (item.__module__, item.__name__)):
        lines.append(f"from {cls.__module__} import {cls.__name__}")
    return "\n".join(lines) + "\n"


__all__ = ["installed_class", "python_source", "split_schema_url"]
