"""Network-bound archives backed by NOMAD's native Metainfo objects.

The SDK owns fetching and caching. ``nomad-lab`` owns section definitions,
deserialization, units, references, inheritance, and validation.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from threading import RLock

from nomad.datamodel import EntryArchive
from nomad.datamodel.context import Context
from nomad.metainfo import MProxy, MSection, Section as SectionDefinition
from nomad.metainfo.metainfo import MetainfoError
from nomad.metainfo.util import MSubSectionList

from ._compat import warn_untyped, warn_version
from ._metainfo import section_class

if TYPE_CHECKING:
    from .._describe import Description
    from ._entry import Entry

Section = MSection
SectionList = MSubSectionList
ArchiveReference = MProxy

def archive_slots() -> dict[str, Any]:
    """The archive's top-level slots as the *installed* model defines them, read at call time.

    nomad-lab declares the core slots (``data``, ``results``, ``workflow2``…), adds ``run`` only
    when ``runschema`` is installed, and a plugin may add its own (``WKlogic``) at import.
    """
    return dict(EntryArchive.m_def.all_sub_sections)


class SdkContext(Context):
    """Resolve native Metainfo references through the SDK's authenticated client."""

    def __init__(self, entry: Entry) -> None:
        self._entry = entry
        self._local: dict[str, type | None] = {}
        self._prefer: tuple[type, ...] = ()          # classes passed as schema=, which settle a tie
        super().__init__(installation_url=str(entry._data._client._pipeline.endpoint))

    def prefer(self, cls: type) -> bool:
        """Read stored data as ``cls`` when it is one of several local classes for that schema (the latest
        ``schema=`` wins); True if this changed the choice."""
        if self._prefer[-1:] == (cls,):
            return False
        self._prefer = (*(c for c in self._prefer if c is not cls), cls)
        self._local.clear()
        return True

    def fetch_section(self, def_ref: str | None, def_id: str) -> Any:
        """NOMAD's hook for a section's definition: your local class when it stands for the stored schema."""
        if def_ref:
            if def_ref not in self._local:
                from ._namespaces import local_class_for

                self._local[def_ref] = local_class_for(self._entry._data, def_ref, self.upload_id, self._prefer)
            local = self._local[def_ref]
            if local is not None:
                return local.m_def
        return None if def_id == _LOCAL_MARK else super().fetch_section(def_ref, def_id)

    @property
    def upload_id(self) -> str | None:
        return self._entry._upload_id

    def load_archive(self, entry_id: str, upload_id: str, installation_url: str) -> EntryArchive:
        expected = str(self._entry._data._client._pipeline.endpoint).rstrip("/")
        if installation_url.rstrip("/") != expected:
            raise ValueError(
                "A native archive reference points to another NOMAD deployment. "
                "Bind a client for that deployment explicitly before resolving it."
            )
        target = self._entry._data.entry(entry_id)
        target._upload_id = upload_id or target._upload_id
        return _LazyArchive(target.archive)            # loads only the slot a reference points into

    def cache_archive(self, url: str, archive: Any) -> None:
        super().cache_archive(url, archive)
        if isinstance(archive, _LazyArchive):
            # References are written back by looking up the target's real archive object.
            self.urls[archive._root.native] = url

    def load_raw_file(
        self, path: str, upload_id: str, installation_url: str, url: str | None = None
    ) -> MSection:
        """Resolve a stored schema file through its entry on the same deployment."""
        expected = str(self._entry._data._client._pipeline.endpoint).rstrip("/")
        if installation_url.rstrip("/") != expected:
            raise ValueError("A schema reference points to another NOMAD deployment.")
        node = self._entry._data.project(upload_id)[path]
        target = getattr(node, "entry", None)
        if target is None:
            raise LookupError(f"{path!r} is not a processed schema entry in project {upload_id}.")
        target.archive.m_load("*")
        native = target.archive.native
        definitions = getattr(native, "definitions", None)
        if definitions is not None:
            from ._metainfo import resolve_definition_proxies

            resolve_definition_proxies(definitions)     # classes of the file refer to each other, not to copies
        return native


_LOCAL_MARK = "nomad-python-api:local-class"


def _marked(value: Any) -> Any:
    """A copy of ``value`` where each section using a stored schema asks the context for its class.

    nomad-lab calls ``Context.fetch_section`` only for sections that carry ``m_def_id``; the
    marker (an ``m_`` key, which deserialization ignores) lets ``SdkContext.fetch_section`` hand
    over your local class. Without a matching local class, nomad-lab resolves ``m_def`` as usual.
    """
    from ._schemas import is_custom_reference

    if isinstance(value, list):
        if not value or not isinstance(value[0], (dict, list)):
            return value                    # values (numbers, strings), not sections: nothing to mark
        items = [_marked(item) for item in value]
        return items if any(new is not old for new, old in zip(items, value)) else value
    if not isinstance(value, dict):
        return value
    changed = {name: new for name, item in value.items()
               if isinstance(item, (dict, list)) and (new := _marked(item)) is not item}
    mark = "m_def_id" not in value and is_custom_reference(value.get("m_def"))
    if not changed and not mark:
        return value                        # shared, not copied: only the path to a marked section is new
    copy = {**value, **changed}
    if mark:
        copy["m_def_id"] = _LOCAL_MARK
    return copy


def _section(entry: Entry, path: tuple, values: dict[str, Any], hint: str | None = None) -> MSection:
    """Deserialize a mapping with the installed native class for its definition."""
    name = values.get("m_def") if isinstance(values.get("m_def"), str) else hint
    cls = section_class(name) if name else None
    context = entry.archive._context
    if cls is not None:
        return cls.m_from_dict(values, m_context=context)
    return MSection.from_dict(values, m_context=context)


class ArchiveRoot:
    """``entry.archive``: a lazy network facade over one native ``EntryArchive``.

    Accessing a top-level name loads that complete branch. Narrow REST projections
    are returned explicitly by :meth:`project` and never merged into this connected
    archive, so native ``None`` values always mean absent data rather than unfetched
    data.
    """

    __slots__ = ("_entry", "_context", "_native", "_loaded", "_absent", "_raw", "_baseline", "_complete", "_load_lock")

    def __init__(self, entry: Entry) -> None:
        self._entry = entry
        self._context = SdkContext(entry)
        self._native = EntryArchive(m_context=self._context)
        self._loaded: set[str] = set()
        self._absent: set[str] = set()
        self._raw: dict[str, Any] = {}
        self._baseline: dict[str, int] = {}
        self._complete = False
        self._load_lock = RLock()

    @property
    def native(self) -> EntryArchive:
        """The cached native archive; call ``m_load('*')`` first when completeness matters."""
        return self._native

    @property
    def m_definition(self) -> SectionDefinition:
        """The canonical NOMAD definition of ``EntryArchive``."""
        return EntryArchive.m_def

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        self.m_load(name)
        if name in self._absent:
            raise AttributeError(f"Entry {self._entry.id} has no {name!r} section in its archive.")
        if name in self._raw:
            from ._untyped import untyped

            return untyped(self._raw[name], f"/{name}", self._entry._data)
        return getattr(self._native, name)

    def __getitem__(self, name: str) -> Any:
        try:
            return getattr(self, name)
        except AttributeError:
            raise KeyError(name) from None

    def __contains__(self, name: object) -> bool:
        if not isinstance(name, str):
            return False
        if name.startswith(("m_", "a_")) and name not in archive_slots():
            return False                    # NOMAD's bookkeeping and annotations are not archive sections
        self.m_load(name)
        return name not in self._absent

    def __dir__(self) -> list[str]:
        return sorted({*super().__dir__(), *archive_slots(), "m_load", "m_to_dict", "m_resolve", "native", "project"})

    def m_load(self, *items: Any) -> ArchiveRoot:
        """Load complete top-level branches, or ``'*'`` for the complete archive."""
        from ._select import prefetch_plan

        with self._load_lock:
            return self._m_load_locked(*items)

    def _m_load_locked(self, *items: Any) -> ArchiveRoot:
        """Load under the entry-local single-flight lock."""
        from ._select import prefetch_plan

        if self._complete or not items:
            return self
        required, full, partial = prefetch_plan(items)
        if partial:
            names = ", ".join(sorted(partial))
            raise ValueError(
                f"Connected native archives only cache complete top-level branches ({names} is partial). "
                "Use entry.archive.project(...) for a detached narrow projection."
            )
        everything = required == "*"
        wanted = set(archive_slots() if everything else full)
        if "data" in wanted and "definitions" in archive_slots():
            wanted.add("definitions")      # data may use classes defined in the same file (#/definitions/...)
        wanted.difference_update(self._loaded | self._absent)
        if not everything and not wanted:
            return self
        request = "*" if everything else {name: "*" for name in sorted(wanted)}
        result = self._entry._data._client.entries.get_archive(self._entry.id, required=request)
        if getattr(result, "upload_id", None) and self._entry._upload_id is None:
            self._entry._upload_id = result.upload_id
        self._store(result.archive, wanted=wanted, complete=everything)
        return self

    def project(self, *items: Any) -> EntryArchive:
        """Return a detached native archive containing only the requested projection."""
        from ._select import prefetch_plan

        if not items:
            raise ValueError("Name at least one archive path to project.")
        required, _, _ = prefetch_plan(items)
        result = self._entry._data._client.entries.get_archive(self._entry.id, required=required)
        return EntryArchive.m_from_dict(result.archive, m_context=SdkContext(self._entry))

    def _store(self, archive: dict[str, Any], *, wanted: set[str], complete: bool) -> None:
        data = self._entry._data
        warn_version(data)
        slots = archive_slots()
        from ._namespaces import has_local_classes

        local = has_local_classes(data)
        # Definitions first: data in the same file may refer to them (``m_def: "#/definitions/..."``).
        for name, value in sorted(archive.items(), key=lambda item: item[0] != "definitions"):
            if name.startswith(("m_", "a_")) and name not in slots:
                # NOMAD's own bookkeeping (``m_ref_archives``: archives the data refers to) and annotations,
                # never data; nomad-lab skips them too. Not untyped data, so no warning.
                continue
            if name not in slots:
                # nomad-lab silently drops keys its model lacks; keep them, and say which plugin is missing.
                self._raw[name] = value
                warn_untyped(data, name, slot=True)
                continue
            try:
                self._native.m_update_from_dict({name: _marked(value) if local and name == "data" else value})
            except (LookupError, MetainfoError, NotImplementedError):
                # A deployment-only plugin without its matching local wheel cannot
                # be represented as its original Python class. Preserve its wire
                # mapping explicitly instead of synthesizing a look-alike class.
                self._raw[name] = value
                m_def = value.get("m_def") if isinstance(value, dict) else None
                if isinstance(m_def, str):
                    warn_untyped(data, m_def)
        present = {name for name in archive if name in slots or not name.startswith(("m_", "a_"))}
        self._loaded.update(present)
        for name in present:
            value = getattr(self._native, name, None)
            if isinstance(value, MSection):
                self._baseline[name] = value.m_mod_count
        self._absent.update(wanted - present)
        if complete:
            self._complete = True

    def changed(self, name: str) -> bool:
        """Whether a loaded native top-level section changed after deserialization."""
        value = getattr(self._native, name, None)
        return isinstance(value, MSection) and value.m_mod_count != self._baseline.get(name, value.m_mod_count)

    def invalidate(self) -> None:
        """Discard all connected branch state; the next access reads from NOMAD."""
        with self._load_lock:
            self._loaded.clear()
            self._absent.clear()
            self._raw.clear()
            self._baseline.clear()
            self._native = EntryArchive(m_context=self._context)
            self._context._local.clear()        # local classes may have changed (a module cached since)
            self._complete = False

    def m_to_dict(self) -> dict[str, Any]:
        """Serialize the branches currently cached in the connected archive."""
        return {**self._native.m_to_dict(), **self._raw}

    def m_resolve(self, path: str) -> Any:
        """Resolve an archive path, loading its complete top-level branch first."""
        parts = [part for part in path.split("/") if part]
        if not parts:
            return self._native
        self.m_load(parts[0])
        raw = parts[0] in self._raw
        if raw:
            from ._untyped import untyped

            node: Any = untyped(self._raw[parts[0]], f"/{parts[0]}", self._entry._data)
        else:
            node = self._native
        for part in parts[1:] if raw else parts:
            if part.lstrip("-").isdigit():
                if not isinstance(node, (list, tuple, MSubSectionList)):
                    raise ValueError(f"Archive path {path!r} indexes a value that is not a list.")
                node = node[int(part)]
            else:
                if isinstance(node, (list, tuple, MSubSectionList)):
                    raise ValueError(f"Archive path {path!r} must index a list before reading {part!r}.")
                if isinstance(node, dict):
                    try:
                        node = node[part]
                    except KeyError:
                        raise AttributeError(f"Archive path {path!r} has no field {part!r}.") from None
                    continue
                if not isinstance(node, MSection):
                    raise ValueError(f"Archive path {path!r} cannot read {part!r} below a value.")
                node = getattr(node, part)
        return node

    def describe(self) -> Description:
        """Describe which top-level branches are loaded and the native root type."""
        from .._describe import Description

        loaded = ", ".join(sorted(self._loaded)) or "nothing yet"
        return Description("EntryArchive", "data", name=self._entry.id, facts=(("loaded", loaded),))

    def __repr__(self) -> str:
        loaded = ", ".join(sorted(self._loaded)) or "nothing yet"
        return f"<Archive of entry {self._entry.id}: loaded {loaded}>"


class _LazyArchive:
    """What a reference resolves against: another entry's archive, loading only the slot it points into.

    nomad-lab resolves ``…/archive/<entry>#/run/0/calculation/-1`` by calling ``m_resolve`` on the
    loaded root; here that loads ``run`` alone instead of the whole archive.
    """

    __slots__ = ("_root",)

    def __init__(self, root: ArchiveRoot) -> None:
        self._root = root

    @property
    def definitions(self) -> Any:
        # Read by nomad-lab before resolving; only report what is already loaded (never a request).
        return self._root._native.definitions if "definitions" in self._root._loaded else None

    def m_resolve(self, path: str, *args: Any, **kwargs: Any) -> Any:
        return self._root.m_resolve(path)

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._root, name)


def describe_data(section: MSection, *, inherited: bool = True, depth: int = 0) -> Description:
    """Describe a native section using its canonical NOMAD definition."""
    from .._describe import Description, Row, preview

    if type(depth) is not int or depth < 0:
        raise ValueError("depth must be 0 or a positive whole number.")
    definition = section.m_def
    quantities = definition.all_quantities if inherited else {q.name: q for q in definition.quantities}
    subsections = definition.all_sub_sections if inherited else {s.name: s for s in definition.sub_sections}
    values: list[Row] = []
    children: list[Description] = []
    for name, quantity in quantities.items():
        value = section.m_get(quantity)
        if value is not None:
            values.append(Row(name, str(quantity.type), preview(value), quantity.description or ""))
    for name, subsection in subsections.items():
        value = getattr(section, name)
        if value and depth:
            child = value[0] if subsection.repeats else value
            children.append(describe_data(child, inherited=inherited, depth=depth - 1))
    groups = (("Values", tuple(values)),) if values else ()
    return Description(definition.name, "data", name=section.m_path(), text=definition.description or "",
                       groups=groups, children=tuple(children))


__all__ = ["ArchiveReference", "ArchiveRoot", "SdkContext", "Section", "SectionList", "describe_data"]
