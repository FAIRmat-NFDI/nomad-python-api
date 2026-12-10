"""Search entries with typed fields: ``client.data.entries.filter(F.results.material.elements.contains("Si"))``.

``F`` builds field paths that are checked against NOMAD's definitions (typos fail at
once, with suggestions). Comparisons turn into NOMAD search queries that run on the
server; values with units are converted to the units NOMAD stores. An
:class:`EntryQuery` is immutable: each method returns a new query.
"""

from __future__ import annotations

import csv
import difflib
from collections.abc import Callable, Iterable, Iterator, Sequence
from datetime import datetime
from os import PathLike
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pint

from .. import units
from ._metainfo import (QuantityDefinition, SectionDefinition, convert_value,
                        quantity_values, section_class, sub_definition)

if TYPE_CHECKING:
    from ..client import NomadClient
    from .._describe import Description
    from ._data import Data
    from ._entry import Entry

_METADATA = "nomad.datamodel.datamodel.EntryMetadata"
_RESULTS = "nomad.datamodel.results.Results"
_ALWAYS = ("entry_id", "upload_id", "mainfile")


def _definition(name: str) -> SectionDefinition | None:
    cls = section_class(name)
    return cls.m_def if cls is not None else None


# ── fields ─────────────────────────────────────────────────────────────────────
class Field:
    """A searchable metadata field, such as ``F.results.material.elements``.

    Attribute access walks NOMAD's definitions of the entry metadata and ``results``;
    compare a field to build a :class:`Condition`.
    """

    __slots__ = ("_path", "_node", "_display", "_schema")

    def __init__(self, path: tuple[str, ...] = (), node: Any = None, display: str | None = None,
                 schema: str | None = None) -> None:
        self._path, self._node, self._display, self._schema = path, node, display, schema

    def of(self, section: type) -> Field:
        """Fields of a plugin section's data, searchable as NOMAD's ``data.<path>#<class>``.

        ``F.of(XPSMeasurement).excitation_energy > 1400 * u.eV`` finds entries whose
        ``data`` is that class (not its subclasses), with values compared in the
        definition's units. ``deployment.search_quantities(dynamic=True)`` lists them and says
        which are aggregatable.
        """
        if self._path:
            raise TypeError("Start plugin fields from F: F.of(XPSMeasurement).regions.peaks.position.")
        definition = getattr(section, "m_def", None) if isinstance(section, type) else None
        name = definition.qualified_name() if definition is not None else None
        if name is None or name.startswith(("custom:", "../")):
            raise TypeError("F.of() takes a section class with a full class name, such as one from an "
                            "Oasis plugin (deployment.schema_packages[...].section(...)).")
        return Field(("data",), definition, schema=name)

    # navigation
    def __getattr__(self, name: str) -> Field:
        if name.startswith("_"):
            raise AttributeError(name)
        return self._child(name)

    def _child(self, name: str) -> Field:
        if isinstance(self._node, QuantityDefinition):
            raise AttributeError(f"{self.path} is a quantity; it has no field {name!r}.")
        children = self._children()
        if children is None:                         # definitions not available: accept any name
            return Field(self._path + (name,), None, schema=self._schema)
        if name not in children:
            close = difflib.get_close_matches(name, list(children), n=3)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            where = self.path or "Entry metadata"
            raise AttributeError(f"{where} has no searchable field {name!r}.{hint}")
        return Field(self._path + (name,), children[name], schema=self._schema)

    def _children(self) -> dict[str, Any] | None:
        if not self._path:
            metadata, results = _definition(_METADATA), _definition(_RESULTS)
            if metadata is None:
                return None
            children: dict[str, Any] = dict(metadata.all_quantities)
            children.update({k: sub_definition(v) for k, v in metadata.all_sub_sections.items()})
            children["results"] = results
            return children
        if isinstance(self._node, SectionDefinition):
            from ._metainfo import definition_of

            children = dict(self._node.all_quantities)
            children.update({k: sub_definition(v) for k, v in self._node.all_sub_sections.items()})
            return children
        return None

    def __dir__(self) -> list[str]:
        children = self._children() or {}
        return sorted(set(children) | {"path", "to", "isin", "contains", "contains_all", "contains_any",
                                       "excludes", "between", "describe"})

    def describe(self, *, depth: int = 0) -> Description:
        """What this field holds: for a quantity its type, unit, and allowed values; for a section
        the searchable fields below it. ``F.describe()`` lists the top-level metadata fields."""
        from .._describe import Description, Row, quantity_kind
        from ._metainfo import describe_quantity, describe_section

        node = self._node
        if isinstance(node, QuantityDefinition):
            return describe_quantity(node, title=self.path, kind="search field")
        if isinstance(node, SectionDefinition):
            return describe_section(node, depth=depth, title=self.path, kind="search fields")
        children = self._children() if not self._path else None
        if children is None:
            return Description(self.path, "search field", text="NOMAD's definitions do not describe this field.")
        rows = []
        for name, child in children.items():
            if isinstance(child, QuantityDefinition):
                rows.append(Row(name, quantity_kind(child), text=child.description))
            elif isinstance(child, SectionDefinition):
                rows.append(Row(name, child.name, text=child.description))
        metadata = _definition(_METADATA)
        return Description("Entry metadata", "search fields", text=metadata.description if metadata else "",
                           groups=(("Fields", tuple(rows)),))

    @property
    def path(self) -> str:
        """The dotted name NOMAD's search uses, such as ``results.material.elements``
        (for plugin fields ``data.<path>#<class>``)."""
        dotted = ".".join(self._path)
        return f"{dotted}#{self._schema}" if self._schema else dotted

    def suggest(self, text: str, *, client: NomadClient, size: int = 5) -> list[Any]:
        """Values of this field that complete ``text``, best first (``POST /suggestions``, ``suggestions:read``).

        For fields with suggestions, such as ``results.material.elements`` or
        ``results.material.chemical_formula_hill``.
        """
        if not isinstance(self._node, QuantityDefinition) or self._schema:
            raise TypeError(f"{self.path or 'F'} has no suggestions; suggest values of a metadata quantity.")
        return client.entries.get_suggestions(quantities=[self.path], input=text, size=size).get(self.path, [])

    @property
    def definition(self) -> QuantityDefinition | SectionDefinition | None:
        return self._node

    def to(self, unit: Any) -> Field:
        """The same field, reported in ``unit`` by ``get_values`` and ``to_table``."""
        if isinstance(self._node, QuantityDefinition) and self._node.unit:
            units.unit(unit)  # fails early for unknown units
        return Field(self._path, self._node, unit, schema=self._schema)

    # conditions
    def _quantity(self) -> QuantityDefinition | None:
        if isinstance(self._node, SectionDefinition):
            raise TypeError(f"{self.path} is a section; compare one of its quantities, "
                            f"such as {self.path}.{next(iter(self._node.all_quantities), 'name')}.")
        return self._node

    def _value(self, value: Any) -> Any:
        quantity = self._quantity()
        if isinstance(value, (units.Quantity, pint.Quantity)):
            pint_value = value
            if quantity is not None and quantity.unit:
                return float(pint_value.to(quantity.unit).magnitude)
            return float(pint_value.to_base_units().magnitude)
        if isinstance(value, datetime):
            return value.isoformat()
        allowed = quantity_values(quantity) if quantity is not None else ()
        if allowed and isinstance(value, str) and value not in allowed:
            close = difflib.get_close_matches(value, list(allowed), n=3)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            raise ValueError(f"{value!r} is not an allowed value of {self.path}.{hint}")
        return value

    def _values(self, values: Iterable[Any]) -> list[Any]:
        if isinstance(values, (str, bytes)) or not isinstance(values, Iterable):
            raise TypeError("Pass a list of values.")
        return [self._value(v) for v in values]

    def __eq__(self, value: object) -> Condition:  # type: ignore[override]
        return Condition({self.path: self._value(value)})

    def __ne__(self, value: object) -> Condition:  # type: ignore[override]
        return ~(self == value)

    def __gt__(self, value: Any) -> Condition:
        return Condition({self.path: {"gt": self._value(value)}})

    def __ge__(self, value: Any) -> Condition:
        return Condition({self.path: {"gte": self._value(value)}})

    def __lt__(self, value: Any) -> Condition:
        return Condition({self.path: {"lt": self._value(value)}})

    def __le__(self, value: Any) -> Condition:
        return Condition({self.path: {"lte": self._value(value)}})

    def between(self, low: Any, high: Any) -> Condition:
        """``low <= field <= high``."""
        return Condition({self.path: {"gte": self._value(low), "lte": self._value(high)}})

    def isin(self, values: Iterable[Any]) -> Condition:
        """The field equals any of ``values`` (for lists: contains any of them)."""
        return Condition({self.path: {"any": self._values(values)}})

    def contains(self, value: Any) -> Condition:
        """A list field contains ``value``, such as an element in ``results.material.elements``."""
        return Condition({self.path: {"all": [self._value(value)]}})

    def contains_all(self, values: Iterable[Any]) -> Condition:
        return Condition({self.path: {"all": self._values(values)}})

    def contains_any(self, values: Iterable[Any]) -> Condition:
        return self.isin(values)

    def excludes(self, values: Iterable[Any]) -> Condition:
        """The field contains none of ``values``."""
        return Condition({self.path: {"none": self._values(values)}})

    def __hash__(self) -> int:
        return hash(self._path)

    def __bool__(self) -> bool:
        raise TypeError("Fields cannot be used as booleans; compare them, e.g. F.entry_type == 'ELNSample'.")

    def __repr__(self) -> str:
        node = self._node
        if isinstance(node, QuantityDefinition):
            detail = f" ({node.type}{', ' + str(node.unit) if node.unit else ''})"
        elif isinstance(node, SectionDefinition):
            detail = f" (section {node.name})"
        else:
            detail = ""
        return f"<Field {self.path or 'entry'}{detail}>"


F = Field()


def field(path: str) -> Field:
    """A field from its dotted name: ``field("results.material.elements")`` is ``F.results.material.elements``."""
    node = F
    for part in path.split("."):
        node = node._child(part)
    return node


class Condition:
    """A search condition. Combine with ``&`` (and), ``|`` (or), and ``~`` (not)."""

    __slots__ = ("query",)

    def __init__(self, query: dict[str, Any]) -> None:
        self.query = query

    def __and__(self, other: Condition) -> Condition:
        return Condition({"and": [self.query, _condition(other).query]})

    def __or__(self, other: Condition) -> Condition:
        return Condition({"or": [self.query, _condition(other).query]})

    def __invert__(self) -> Condition:
        return Condition({"not": self.query})

    def __bool__(self) -> bool:
        raise TypeError("Combine conditions with & and |, not with 'and' and 'or'.")

    def __repr__(self) -> str:
        return f"<Condition {self.query}>"


def _condition(value: object) -> Condition:
    if isinstance(value, Condition):
        return value
    raise TypeError("Combine conditions built from fields, such as F.entry_type == 'ELNSample'.")


def _get(data: Any, path: Sequence[str]) -> Any:
    """Read a dotted path from a search hit; lists along the way give lists."""
    for i, part in enumerate(path):
        if isinstance(data, list):
            return [_get(item, path[i:]) for item in data]
        if not isinstance(data, dict):
            return None
        data = data.get(part)
    return data


def _present(field_: Field, value: Any) -> Any:
    if isinstance(value, list) and not isinstance(field_._node, QuantityDefinition):
        return [_present(field_, v) for v in value]
    if isinstance(field_._node, QuantityDefinition):
        if isinstance(value, list) and (not field_._node.shape or (value and isinstance(value[0], list)
                                                                   and len(field_._node.shape) < 2)):
            return [_present(field_, v) for v in value]      # one value per repeated subsection
        value = convert_value(field_._node, value)
    if field_._display and isinstance(value, units.Quantity):
        return value.to(field_._display).magnitude
    if isinstance(value, list):
        return [_present(field_, v) for v in value] if field_._display else value
    return value


# ── queries ────────────────────────────────────────────────────────────────────
def _indexed_condition(data: Data, definition: Any) -> dict[str, Any] | None:
    """The search condition for a class of a project's schema file, as NOMAD indexes it, or None.

    NOMAD names such classes ``entry_id:<schema entry>.<Section>`` in ``section_defs``; a class
    from a generated module with a pinned ``definition_id`` is searched by that ID.
    """
    from ._schema_arg import origin_for
    from ._schemas import CUSTOM_REF

    cls = definition.section_cls if isinstance(definition, SectionDefinition) else definition
    if not isinstance(cls, type):
        return None
    origin = origin_for(data, cls)
    if origin is not None:
        if origin.definition_id:
            return {"section_defs.definition_id": origin.definition_id}
        if origin.qualified_name:
            return {"section_defs.definition_qualified_name": origin.qualified_name}
    reference = data._schemas.reference_for(cls)
    match = CUSTOM_REF.match(reference or "")
    if match is None:
        return None
    from ._packages import SchemaPackage

    package = SchemaPackage._make(data, upload_id=match["upload"], path=match["path"])
    names = []
    current = cls.m_def
    while current is not None and getattr(current, "name", None) and type(current).__name__ == "Section":
        names.append(current.name)
        current = current.m_parent
    return {"section_defs.definition_qualified_name": package.qualified_name(".".join(reversed(names)))}


class EntryQuery:
    """A search over entries; immutable and lazy. Iterate it to get :class:`Entry` objects."""

    def __init__(self, data: Data, *, owner: str = "visible", conditions: tuple[dict, ...] = (),
                 order: tuple[str, bool] | None = None, maximum: int | None = None,
                 predicates: tuple[Callable[[Entry], bool], ...] = (), page_size: int = 50) -> None:
        self._data, self._owner, self._conditions = data, owner, conditions
        self._order, self._maximum, self._predicates, self._page_size = order, maximum, predicates, page_size

    def _copy(self, **changes: Any) -> EntryQuery:
        state = {"owner": self._owner, "conditions": self._conditions, "order": self._order,
                 "maximum": self._maximum, "predicates": self._predicates, "page_size": self._page_size}
        state.update(changes)
        return EntryQuery(self._data, **state)

    # building
    def filter(self, *conditions: Condition, **equals: Any) -> EntryQuery:
        """Keep entries that meet every condition. Keywords are equality on top-level fields."""
        added = [_condition(c).query for c in conditions]
        added += [(getattr(F, name) == value).query for name, value in equals.items()]
        return self._copy(conditions=self._conditions + tuple(added))

    def of_type(self, definition: type | str | SectionDefinition) -> EntryQuery:
        """Keep entries that contain a section of this definition or of a subclass of it.

        Accepts a native NOMAD class, a definition, a name as in ``m_def``, a definition ID,
        or ``entry_id:<schema entry>.<Name>``. NOMAD matches base definitions too, so ``of_type(basesections.Activity)``
        finds every process, measurement, and analysis.
        """
        indexed = _indexed_condition(self._data, definition)
        if indexed is not None:                               # a class from a project's schema file
            return self._copy(conditions=self._conditions + (indexed,))
        from ._schema_arg import DEFINITION_ID, QUALIFIED

        if isinstance(definition, str) and DEFINITION_ID.fullmatch(definition):
            return self._copy(conditions=self._conditions + ({"section_defs.definition_id": definition},))
        if isinstance(definition, str) and QUALIFIED.match(definition):
            return self._copy(conditions=self._conditions + (
                {"section_defs.definition_qualified_name": definition},))
        if isinstance(definition, SectionDefinition):
            name = definition.qualified_name()
        elif isinstance(definition, type):
            found = getattr(definition, "m_def", None)
            if found is None:
                raise TypeError("Pass a native NOMAD class, a definition, or a definition name.")
            name = found.qualified_name()
        elif isinstance(definition, str):
            cls = section_class(definition)
            name = cls.m_def.qualified_name() if cls is not None else definition
        else:
            raise TypeError("Pass a native NOMAD class, a definition, or a definition name.")
        if name.startswith("custom:") or "/raw/" in name:     # a schema reference given as text
            from ._schemas import CUSTOM_REF

            label = name.rsplit("/", 1)[-1] if not isinstance(definition, (SectionDefinition, type)) else (
                definition.name if isinstance(definition, SectionDefinition) else definition.m_def.name)
            match = CUSTOM_REF.match(name)
            if match and match["upload"]:                     # scoped to the schema's project, never global
                from ._packages import SchemaPackage

                package = SchemaPackage._make(self._data, upload_id=match["upload"], path=match["path"])
                index = match["fragment"].rstrip("/").rsplit("/", 1)[-1]
                section = package._package().names()[int(index)] if index.isdecimal() else index
                return self._copy(conditions=self._conditions + (
                    {"section_defs.definition_qualified_name": package.qualified_name(section)},))
            return self._copy(conditions=self._conditions + ({"entry_type": label},))
        return self._copy(conditions=self._conditions + ({"section_defs.definition_qualified_name": name},))

    def where(self, predicate: Callable[[Entry], bool]) -> EntryQuery:
        """Keep entries for which ``predicate(entry)`` is true. Runs locally, after the search."""
        return self._copy(predicates=self._predicates + (predicate,))

    def sort_by(self, field_: Field | str, *, descending: bool = False) -> EntryQuery:
        path = field_.path if isinstance(field_, Field) else field(field_).path
        return self._copy(order=(path, descending))

    def limit(self, count: int) -> EntryQuery:
        if type(count) is not int or count < 0:
            raise ValueError("limit must be a nonnegative whole number.")
        return self._copy(maximum=count)

    def page_size(self, size: int) -> EntryQuery:
        if type(size) is not int or not 1 <= size <= 10000:
            raise ValueError("page_size must be between 1 and 10000.")
        return self._copy(page_size=size)

    # REST
    @property
    def query(self) -> dict[str, Any]:
        """The NOMAD search query this object sends."""
        if not self._conditions:
            return {}
        return dict(self._conditions[0]) if len(self._conditions) == 1 else {"and": list(self._conditions)}

    def as_rest_request(self, *fields: Field) -> dict[str, Any]:
        """The ``POST /entries/query`` request that runs this search, for use outside the SDK."""
        body: dict[str, Any] = {"owner": self._owner, "query": self.query,
                                "pagination": {"page_size": self._page_size},
                                "required": {"include": self._include(fields)}}
        if self._order:
            body["pagination"].update(order_by=self._order[0], order="desc" if self._order[1] else "asc")
        return {"method": "POST", "path": "/entries/query", "json": body}

    def _include(self, fields: Sequence[Field]) -> list[str]:
        return list(dict.fromkeys([*_ALWAYS, *(f.path for f in fields)]))

    def _hits(self, fields: Sequence[Field] = ()) -> Iterator[dict[str, Any]]:
        order_by, order = (self._order[0], "desc" if self._order[1] else "asc") if self._order else (None, None)
        limit = None if self._predicates else self._maximum
        yield from self._data._client.entries.iter_query(
            owner=self._owner, query=self.query, required={"include": self._include(fields)},
            page_size=self._page_size, order_by=order_by, order=order, limit=limit)

    def _entry(self, hit: dict[str, Any]) -> Entry:
        entry = self._data._entry(hit["entry_id"])
        entry._upload_id = hit.get("upload_id", entry._upload_id)
        return entry

    def _pairs(self, fields: Sequence[Field] = ()) -> Iterator[tuple[Entry, dict[str, Any]]]:
        count = 0
        for hit in self._hits(fields):
            entry = self._entry(hit)
            if all(predicate(entry) for predicate in self._predicates):
                if self._maximum is not None and count >= self._maximum:
                    return
                count += 1
                yield entry, hit

    # results
    def __iter__(self) -> Iterator[Entry]:
        return (entry for entry, _ in self._pairs())

    def first(self) -> Entry | None:
        return next(iter(self.limit(1) if not self._predicates else self), None)

    def with_lowest(self, field_: Field, count: int | None = None) -> Entry | list[Entry] | None:
        """The entry (or the ``count`` entries) with the smallest value of ``field_``."""
        query = self.sort_by(field_)
        return query.first() if count is None else list(query.limit(count))

    def with_highest(self, field_: Field, count: int | None = None) -> Entry | list[Entry] | None:
        query = self.sort_by(field_, descending=True)
        return query.first() if count is None else list(query.limit(count))

    def count(self) -> int:
        """The number of matching entries (one request, unless ``where`` filters locally)."""
        if self._predicates:
            return sum(1 for _ in self)
        page = self._data._client.entries.query(owner=self._owner, query=self.query, pagination={"page_size": 0})
        total = page.pagination.total
        return min(total, self._maximum) if self._maximum is not None else total

    def count_by(self, field_: Field, *, size: int = 20) -> dict[Any, int]:
        """How many matching entries have each value of ``field_`` (the ``size`` most common)."""
        return self._terms(field_.path, size)

    def _terms(self, path: str, size: int, *, include: str | None = None) -> dict[Any, int]:
        terms: dict[str, Any] = {"quantity": path, "size": size}
        if include:
            terms["include"] = include              # NOMAD: letters, digits, _, -, and spaces only
        page = self._data._client.entries.query(
            owner=self._owner, query=self.query, pagination={"page_size": 0},
            aggregations={"counts": {"terms": terms}})
        buckets = ((page.aggregations or {}).get("counts") or {}).get("terms", {}).get("data", [])
        return {bucket["value"]: bucket["count"] for bucket in buckets}

    def projects(self, *, size: int = 100) -> list[Any]:
        """The projects the matching entries belong to (one aggregation request)."""
        return [self._data.project(upload_id) for upload_id in self._terms("upload_id", size)]

    def datasets(self, *, size: int = 100) -> list[Any]:
        """The datasets the matching entries belong to (one aggregation request)."""
        return [self._data.datasets[dataset_id] for dataset_id in self._terms("datasets.dataset_id", size)]

    def get_values(self, field_: Field) -> list[Any]:
        """The values of one field for every matching entry, typed (units, datetimes)."""
        return [_present(field_, _get(hit, field_._path)) for _, hit in self._pairs([field_])]

    def to_table(self, *fields: Field, **named: Field) -> Table:
        """A table with one row per entry: ``entry_id`` and the given fields."""
        columns = [(f.path if f._display is None else f"{f.path} [{f._display}]", f) for f in fields]
        columns += list(named.items())
        rows = [(entry.id, *(_present(f, _get(hit, f._path)) for _, f in columns))
                for entry, hit in self._pairs([f for _, f in columns])]
        return Table(["entry_id", *(name for name, _ in columns)], rows)

    def set_metadata(self, *, verify_only: bool = False, **fields: Any) -> EntryQuery:
        """Set user metadata on every matching entry in one request (``entries:write``).

        ``fields`` are ``comment``, ``references``, and ``external_id``. With
        ``verify_only=True`` NOMAD checks the change without storing it.
        """
        from ._entry import _EDITABLE

        unknown = sorted(set(fields) - _EDITABLE)
        if unknown or not fields:
            raise ValueError(f"set_metadata() takes {', '.join(sorted(_EDITABLE))}; "
                             f"got {', '.join(unknown) or 'nothing'}.")
        if self._predicates:
            raise ValueError("where() filters run locally; edit those entries one by one (entry.metadata).")
        self._data._client.entries.edit(metadata=dict(fields), owner=self._owner, query=self.query,
                                        verify_only=verify_only)
        return self

    def prefetch(self, *sections: Any) -> Iterator[Entry]:
        """Iterate the matching entries with these archive sections loaded, one request per page."""
        from ._select import prefetch_plan

        if "*" in sections:
            raise ValueError("Load whole archives entry by entry (entry.prefetch('*')); for many entries, "
                             "name the sections, such as prefetch('results') or prefetch(A.run.calculation).")
        required, full, partial = prefetch_plan(sections)
        if partial:
            raise ValueError(
                "Native connected archives prefetch complete top-level branches only. "
                "Use entry.archive.project(...) for a detached narrow projection."
            )
        count = 0
        for record in self._data._client.entries.iter_archives(
                owner=self._owner, query=self.query, required=required, page_size=self._page_size):
            entry = self._data._entry(record.entry_id)
            entry._upload_id = record.upload_id
            entry.archive._store(record.archive, wanted=set(full), complete=False)
            if all(predicate(entry) for predicate in self._predicates):
                if self._maximum is not None and count >= self._maximum:
                    return
                count += 1
                yield entry

    def __repr__(self) -> str:
        parts = [f"owner={self._owner}", f"{len(self._conditions)} conditions"]
        if self._order:
            parts.append(f"sorted by {self._order[0]}{' descending' if self._order[1] else ''}")
        if self._maximum is not None:
            parts.append(f"limit {self._maximum}")
        if self._predicates:
            parts.append(f"{len(self._predicates)} local filters")
        return f"<EntryQuery {', '.join(parts)}>"


class Entries(EntryQuery):
    """A search over the entries you can see: ``Entries(client=client)`` is ``client.data.entries``.

    ``owner`` follows NOMAD (``"visible"``: published data and yours; ``"public"``,
    ``"user"``, ``"shared"``, …). Every method returns a new :class:`EntryQuery`.
    """

    def __init__(self, *, client: NomadClient, owner: str = "visible") -> None:
        from ._data import _data_for

        super().__init__(_data_for(client, None, "Entries"), owner=owner)


class Table:
    """Rows of values with named columns. Print it, iterate it, or export it."""

    def __init__(self, columns: list[str], rows: list[tuple[Any, ...]]) -> None:
        self.columns, self.rows = columns, rows

    def __len__(self) -> int:
        return len(self.rows)

    def __iter__(self) -> Iterator[tuple[Any, ...]]:
        return iter(self.rows)

    def column(self, name: str) -> list[Any]:
        index = self.columns.index(name)
        return [row[index] for row in self.rows]

    def to_dicts(self) -> list[dict[str, Any]]:
        return [dict(zip(self.columns, row)) for row in self.rows]

    def to_csv(self, destination: str | PathLike[str], *, replace_existing: bool = False) -> Path:
        """Write UTF-8 CSV atomically; refuse an existing file unless replacement is explicit."""
        from .._core.values import write_file

        def export(write):
            class TextSink:
                def write(self, text: str) -> int:
                    return write(text.encode("utf-8"))

            writer = csv.writer(TextSink(), lineterminator="\r\n")
            writer.writerow(self.columns)
            for row in self.rows:
                writer.writerow([_text(value) for value in row])

        path, _ = write_file(destination, export, replace_existing=replace_existing)
        return path

    def to_pandas(self):
        """A ``pandas.DataFrame``; needs pandas installed."""
        try:
            import pandas
        except ImportError:
            raise ImportError("to_pandas() needs pandas: pip install pandas") from None
        return pandas.DataFrame(self.rows, columns=self.columns)

    def __repr__(self) -> str:
        cells = [self.columns] + [[_text(v) for v in row] for row in self.rows]
        widths = [max(len(row[i]) for row in cells) for i in range(len(self.columns))]
        lines = ["  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip() for row in cells]
        return "\n".join([lines[0], "  ".join("-" * w for w in widths), *lines[1:]])


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.6g}"
    if isinstance(value, units.Quantity):
        return f"{value.magnitude:.6g} {value.units:~}" if isinstance(value.magnitude, float) else str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return "[" + ", ".join(_text(v) for v in value) + "]"
    return str(value)
