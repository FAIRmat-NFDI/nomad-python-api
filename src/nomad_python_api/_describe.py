"""``describe()``: what a definition, a piece of data, or a deployment object offers.

Every ``describe()`` in the SDK returns a :class:`Description`. Printing it (or showing
it in a REPL or notebook) gives a short, aligned summary: the name, the description
NOMAD has for it, a few facts, and tables of members such as quantities with their
types and units. ``to_dict()`` gives the same content as data.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

__all__ = ["Description", "Row"]

_WIDTH = 100
_ABBREVIATIONS = ("i.e", "e.g", "etc", "cf", "vs", "approx", "resp", "incl", "Fig", "Eq")


@dataclass(frozen=True)
class Row:
    """One member in a :class:`Description` table: its name, type, value, and description."""

    name: str
    kind: str = ""
    value: str = ""
    text: str = ""

    def to_dict(self) -> dict[str, str]:
        return {key: value for key, value in (("name", self.name), ("kind", self.kind), ("value", self.value),
                                              ("text", self.text)) if value}


@dataclass(frozen=True)
class Description:
    """A readable summary returned by every ``describe()``.

    ``title`` and ``kind`` say what is described (``ELNSample``, ``section``), ``name``
    is its full name or ID, ``text`` the description NOMAD has for it. ``facts`` are
    short labelled values, ``groups`` are named tables of :class:`Row`, and
    ``children`` describe parts of it (``describe(depth=1)``).
    """

    title: str
    kind: str
    name: str = ""
    text: str = ""
    facts: tuple[tuple[str, str], ...] = ()
    groups: tuple[tuple[str, tuple[Row, ...]], ...] = ()
    children: tuple[Description, ...] = ()

    def group(self, name: str) -> tuple[Row, ...]:
        """The rows of one table, such as ``description.group("Quantities")``."""
        for title, rows in self.groups:
            if title == name:
                return rows
        raise KeyError(f"{self.title} has no {name!r} table; it has {', '.join(t for t, _ in self.groups) or 'none'}.")

    @property
    def names(self) -> list[str]:
        """The names of all rows, in order."""
        return [row.name for _, rows in self.groups for row in rows]

    def to_dict(self) -> dict[str, Any]:
        return {"title": self.title, "kind": self.kind, "name": self.name, "text": self.text,
                "facts": dict(self.facts),
                "groups": {title: [row.to_dict() for row in rows] for title, rows in self.groups},
                "children": [child.to_dict() for child in self.children]}

    # ── text ─────────────────────────────────────────────────────────────────
    def _lines(self, indent: str = "") -> list[str]:
        head = f"{self.title} ({self.kind})"
        if self.name and self.name != self.title:
            head += f" {self.name}"
        lines = [indent + head]
        if self.text:
            lines.append(indent + "  " + first_sentence(self.text, _WIDTH))
        if self.facts:
            width = max(len(label) for label, _ in self.facts)
            lines += [f"{indent}  {label:<{width}}  {value}" for label, value in self.facts]
        for title, rows in self.groups:
            lines.append(f"{indent}  {title} ({len(rows)})")
            lines += _table(rows, indent + "    ")
        for child in self.children:
            lines.append("")
            lines += child._lines(indent + "  ")
        return lines

    def __str__(self) -> str:
        return "\n".join(line.rstrip() for line in self._lines())

    def __repr__(self) -> str:
        return str(self)

    def _repr_markdown_(self) -> str:
        parts = [f"**{self.title}** ({self.kind})" + (f" `{self.name}`" if self.name != self.title and self.name else "")]
        if self.text:
            parts.append(self.text)
        if self.facts:
            parts.append("\n".join(f"- {label}: {value}" for label, value in self.facts))
        for title, rows in self.groups:
            columns = [c for c in ("name", "kind", "value", "text") if any(getattr(r, c) for r in rows)]
            header = "| " + " | ".join(columns) + " |\n|" + " --- |" * len(columns)
            body = "\n".join("| " + " | ".join(getattr(r, c).replace("|", "\\|") for c in columns) + " |"
                             for r in rows)
            parts.append(f"*{title}*\n\n{header}\n{body}")
        parts += [child._repr_markdown_() for child in self.children]
        return "\n\n".join(parts)


def _table(rows: Iterable[Row], indent: str) -> list[str]:
    rows = list(rows)
    widths = [max((len(getattr(r, column)) for r in rows), default=0) for column in ("name", "kind", "value")]
    lines = []
    for row in rows:
        cells = [f"{getattr(row, column):<{width}}" for column, width in zip(("name", "kind", "value"), widths)
                 if width]
        used = len(indent) + sum(widths) + 2 * len(cells)
        text = first_sentence(row.text, max(40, _WIDTH - used)) if row.text else ""
        lines.append(indent + "  ".join([*cells, text]).rstrip())
    return lines


# ── helpers shared by the describe() implementations ───────────────────────────
def read_ago(read_at: float | None) -> str:
    """When something was read from NOMAD, for ``describe()``: ``just now``, ``12 min ago``, ``3 h ago``."""
    import time

    if read_at is None:
        return "not yet"
    seconds = max(0.0, time.time() - read_at)
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{int(seconds // 60)} min ago"
    return f"{int(seconds // 3600)} h ago"


def first_sentence(text: str, limit: int = _WIDTH) -> str:
    """The first sentence of a description, on one line, shortened to ``limit`` characters."""
    text = " ".join((text or "").split("\n\n", 1)[0].split())
    start = 0
    while (end := text.find(". ", start)) != -1:
        if not text[:end].endswith(_ABBREVIATIONS):
            text = text[: end + 1]
            break
        start = end + 2
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def preview(value: Any, limit: int = 40) -> str:
    """A short text form of a value: quantities with their unit, lists and sections by size."""
    from .units import Quantity

    if value is None:
        return ""
    if isinstance(value, Quantity):
        magnitude = value.magnitude
        shown = preview(magnitude.tolist() if hasattr(magnitude, "tolist") else magnitude, limit - 8)
        return f"{shown} {value.unit:~P}".strip()
    if isinstance(value, datetime):
        return value.isoformat(timespec="seconds")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Mapping):
        return f"{{{len(value)} keys}}"
    text = repr(value) if isinstance(value, str) else str(value)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def quantity_kind(quantity: Any) -> str:
    """``float [eV]``, ``str[*]``, ``enum``, ``reference → System``, as one short type text."""
    kind = quantity.type
    if quantity.shape:
        kind += "[" + ", ".join(str(s) for s in quantity.shape) + "]"
    if quantity.unit:
        kind += f" [{quantity.unit}]"
    if quantity.type == "reference" and quantity.target:
        kind += " → " + quantity.target.rsplit("/", 1)[-1].rsplit(".", 1)[-1]
    return kind
