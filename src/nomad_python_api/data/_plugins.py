"""Resolution of schema classes installed in the local Python environment.

Remote JSON Schema remains useful for inspection, but the SDK never turns it
into parallel Python classes and never downloads or executes plugin source.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from ._metainfo import section_class

if TYPE_CHECKING:
    from ._objects import Data

_SCHEMA_URL = re.compile(r"/schemas/(?P<name>[^/@]+)(?:@(?P<id>[a-f0-9]+))?$")


def split_schema_url(url: str) -> tuple[str, str | None]:
    """Return the qualified name and optional definition ID from a schema URL."""
    match = _SCHEMA_URL.search(url or "")
    if match:
        return match["name"], match["id"]
    name, _, definition_id = (url or "").partition("@")
    return name, definition_id or None


class PluginSchemas:
    """Per-client lookup of native classes supplied by installed plugin wheels."""

    def __init__(self, data: Data) -> None:
        self._data = data
        self._classes: dict[str, type | None] = {}

    def lookup(self, name: str) -> type | None:
        """Return the exact locally installed class, or ``None`` when unavailable."""
        if not isinstance(name, str):
            return None
        qualified = split_schema_url(name)[0]
        if qualified not in self._classes:
            self._classes[qualified] = section_class(qualified)
        return self._classes[qualified]

    def forget(self) -> None:
        self._classes.clear()


def plugin_class(entry: Any, name: Any) -> type | None:
    if entry is None or not isinstance(name, str):
        return None
    return entry._data._plugins.lookup(name)


def python_source(classes: list[type], *, title: str, resolve: Any = None) -> str:
    """Return explicit imports for native classes already installed locally.

    This intentionally does not synthesize classes from deployment JSON Schema.
    Oasis users install the matching plugin distribution and import its classes.
    """
    lines = [f'"""{title}"""', ""]
    for cls in sorted(set(classes), key=lambda item: (item.__module__, item.__name__)):
        lines.append(f"from {cls.__module__} import {cls.__name__}")
    return "\n".join(lines) + "\n"


__all__ = ["PluginSchemas", "plugin_class", "python_source", "split_schema_url"]
