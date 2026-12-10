"""Entries as objects: ``Entry`` and its ``EntryMetadata``."""

from __future__ import annotations

import builtins
import difflib
import warnings
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Generic, TypeVar, overload

from nomad.datamodel import EntryArchive
from nomad.metainfo import MSection
from nomad.metainfo.util import MSubSectionList

from .._core.values import EntryLike
from ..uploads import upload_id as _upload_id
from .._core.values import Reference

if TYPE_CHECKING:
    from ._workflow import WorkflowView
    from .._describe import Description

    from ..client import NomadClient
    from ._admin import Dataset
    from nomad.datamodel.metainfo.measurements import Measurement
    from nomad.datamodel.metainfo.tabulartree import TabularTree
    from nomad.datamodel.metainfo.workflow import Workflow
    from nomad.datamodel.results import Results
    from nomad.metainfo import Package

    from ._schema_arg import DataModelBinding
    from ._schema_arg import SchemaInput
    from ._navigation import SectionContext
    from ._project import Project
    from ._workflow import WorkflowGraph
    from ._archive import ArchiveRoot, Section, SectionList
    from ._query import EntryQuery
    from ._files import RawDir

from ._data import Data, _Bound, _data_for

_EDITABLE = frozenset({"comment", "references", "external_id"})
_ModelT = TypeVar("_ModelT", bound=MSection)
_DataT = TypeVar("_DataT")
_SectionT = TypeVar("_SectionT", bound=MSection)
_collisions_warned = False


class Entry(_Bound, Generic[_DataT]):
    """One NOMAD entry: a result parsed from a mainfile.

    ``metadata`` is read from NOMAD on first use. ``project`` leads back to the
    entry's project. Archive sections are attributes: the core slots (``results``,
    ``data``, ``workflow2``…) are documented properties, and any slot a plugin adds is
    reached the same way (``entry.WKlogic``). ``Entry.get(id, client=, schema=X)``
    returns an ``Entry[X]`` whose ``data`` is checked to be an ``X``.
    """

    __slots__ = ("id", "_upload_id", "_summary", "_metadata", "_archive", "_changes")

    def __new__(cls, entry: EntryLike, /, *, client: NomadClient | None = None) -> Entry:
        """The entry with this ID: ``Entry("E1", client=client)`` is ``client.data.entry("E1")``.

        ``entry`` is an ID, a ``nomad:`` reference, a mapping with ``entry_id``, or an
        ``Entry`` (with ``client=``, bound to that client instead).
        """
        data = _data_for(client, entry, "Entry")
        if isinstance(entry, str) and entry.startswith(("nomad:", "/uploads/")):
            found = data.resolve(entry)
            if not isinstance(found, Entry):
                raise ValueError(f"{entry!r} does not name an entry.")
            return found
        return data.entry(entry)

    @overload
    @classmethod
    def get(cls, entry: EntryLike, /, *, client: NomadClient | None = None,
            schema: type[_ModelT] | DataModelBinding[_ModelT], prefetch: Sequence[Any] | str = ()) -> Entry[_ModelT]: ...
    @overload
    @classmethod
    def get(cls, entry: EntryLike, /, *, client: NomadClient | None = None,
            schema: None = None, prefetch: Sequence[Any] | str = ()) -> Entry[Any]: ...
    @overload
    @classmethod
    def get(cls, entry: EntryLike, /, *, client: NomadClient | None = None,
            schema: SchemaInput, prefetch: Sequence[Any] | str = ()) -> Entry[Any]: ...
    @classmethod
    def get(cls, entry: EntryLike, /, *, client: NomadClient | None = None, schema: SchemaInput | None = None,
            prefetch: Sequence[Any] | str = ()) -> Entry[Any]:
        """The entry, with ``data`` checked against an injected schema: ``Entry.get("E1", client=c, schema=ELNSample)``.

        Returns the same object as ``Entry("E1", client=c)`` (one per ID). ``schema`` is
        optional (data is typed from its stored schema anyway) and accepts anything that names
        a model: a class (typed ``Entry[ELNSample]`` for the editor and mypy), a
        ``DataModelBinding``, a ``SchemaPackage``, an ``Entry``, a definition ID, a schema
        reference, ``entry_id:<schema entry>.<Name>``, a class name, or ``plugins.<name>``
        (these give ``Entry[Any]``). A mismatch raises ``DataModelMismatchError`` (or
        ``SchemaMismatchError`` when a class of the same name has other fields).
        ``prefetch`` loads archive sections first (``"*"`` for all), in one request.
        Other slots are checked with ``entry.section(name, schema=...)``.
        """
        found = cls(entry, client=client)
        if prefetch:
            found.prefetch(*((prefetch,) if isinstance(prefetch, str) else tuple(prefetch)))
        if schema is not None:
            found.data_as_model(schema)
        return found

    @classmethod
    def create(cls, *, project: Any, data: Any, file_name: str, schema: SchemaInput | None = None, format: Any = None,
               folder: str = "", m_def: str | None = None, strict: bool = True,
               replace_existing: bool = False, check_deployment: bool = True, wait: bool = True,
               timeout: float = 600) -> Entry[Any] | None:
        """Write new data into ``project`` as an archive file and return the entry NOMAD made from it.

        ``data``: a section (``LabSample(...)``) or a dict checked against ``schema``.
        ``schema``: anything that names a model — a section class (installed, generated, or
        written with ``project.schemas.create``), a ``SchemaPackage``, an ``Entry``, a
        definition ID, a schema reference, ``entry_id:<schema entry>.<Name>``,
        ``plugins.<name>``, a ``DataModelBinding``, or ``"embed"`` (the class is written into
        the same file). ``check_deployment``: compare a plugin class with the deployment's. ``file_name`` may be bare; ``format``
        is ``ArchiveFormat.JSON`` (default) or ``ArchiveFormat.YAML``. Unknown fields,
        and with ``strict`` (default) converted types, raise ``SchemaMismatchError``
        before anything is uploaded; failed processing raises ``ProcessingFailedError``.
        """
        from ._project import Project
        from ._schemas import create_entry

        if not isinstance(project, Project):
            raise TypeError("project= must be a Project, such as Project('UP1', client=client).")
        return create_entry(project, data, file_name=file_name, schema=schema, format=format, folder=folder,
                            m_def=m_def, strict=strict, replace_existing=replace_existing,
                            check_deployment=check_deployment, wait=wait, timeout=timeout)

    @classmethod
    def _make(cls, data: Data, entry_id: str) -> Entry:
        entry = object.__new__(cls)
        entry._data, entry.id = data, entry_id
        entry._upload_id = None
        entry._summary = None
        entry._metadata = None
        entry._archive = None
        entry._changes = {}
        return entry

    # ── changes to data ─────────────────────────────────────────────────────
    @property
    def unsaved_changes(self) -> dict[str, Any]:
        """The native data section when it has changed since loading, otherwise empty."""
        if self._archive is not None and self._archive.changed("data"):
            return {"/data": self.data.m_to_dict(with_meta=True)}
        return {}

    def save_changes(self, *, wait: bool = True, timeout: float = 600) -> Entry:
        """Write changes to ``entry.data`` into the entry's ``.archive.json`` file; NOMAD reprocesses it."""
        from ._schemas import save_entry_changes

        return save_entry_changes(self, wait=wait, timeout=timeout)

    # ── archive data ────────────────────────────────────────────────────────
    @property
    def archive(self) -> ArchiveRoot:
        """The entry's archive. Each top-level section is read on first use."""
        archive = self._archive
        if archive is None:
            from ._archive import ArchiveRoot

            with self._data._lock:                  # one archive per entry, also when threads race
                if self._archive is None:
                    self._archive = ArchiveRoot(self)
                archive = self._archive
        return archive

    @property
    def results(self) -> Results:
        """``archive.results``: NOMAD's code-independent summary (material, method, properties)."""
        return self._slot("results")

    @property
    def data(self) -> _DataT:
        """``archive.data``: schema-defined data (ELN, custom schemas, plugin data); an ``EntryData``."""
        value = self._slot("data")
        from ._namespaces import warn_if_stale

        warn_if_stale(self._data, value)
        return value  # type: ignore[no-any-return]

    @property
    def workflow2(self) -> Workflow:
        """``archive.workflow2``: the workflow, its tasks, inputs, outputs, and results."""
        return self._slot("workflow2")

    @property
    def measurement(self) -> Sequence[Measurement]:
        """``archive.measurement``: NOMAD's measurement sections."""
        return self._slot("measurement")

    @property
    def tabular_tree(self) -> TabularTree:
        """``archive.tabular_tree``: tabular data parsed into sections."""
        return self._slot("tabular_tree")

    @property
    def definitions(self) -> Package:
        """``archive.definitions``: the schema package of a schema file's entry."""
        return self._slot("definitions")

    @property
    def run(self) -> Sequence[Any]:
        """``archive.run``: simulation runs (program, method, system, calculation).

        The ``run`` slot exists only with Central's ``runschema`` plugin installed
        (``nomad-python-api[data]``); its sections are ``runschema.run.Run``.
        """
        return self._slot("run")  # type: ignore[no-any-return]

    def workflow_view(self) -> WorkflowView:
        """Return a contextual OO view while preserving the native workflow section."""
        from ._workflow import WorkflowView

        return WorkflowView(self, self.workflow2)

    # ── any archive slot, explicit or added by a plugin ─────────────────────
    def _slot(self, name: str) -> Any:
        from ._archive import archive_slots

        slots = archive_slots()
        _warn_collisions(slots)
        if name not in slots:
            if name == "run":
                raise AttributeError(
                    "This entry's archive has no 'run' slot here: it comes with Central's runschema plugin. "
                    'Install it with pip install "nomad-python-api[data]" (or nomad-schema-plugin-run).')
            close = difflib.get_close_matches(name, list(slots), n=3)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            raise AttributeError(f"Entry has no {name!r}. Archive sections defined here: "
                                 f"{', '.join(sorted(slots))}.{hint}")
        return getattr(self.archive, name)

    def __getattr__(self, name: str) -> Any:
        # Only called for names Entry itself does not define: SDK members always win.
        if name.startswith("_"):
            raise AttributeError(name)
        return self._slot(name)

    def __dir__(self) -> list[str]:
        from ._archive import archive_slots

        return sorted({*super().__dir__(), *archive_slots()})

    @overload
    def section(self, name: str, *, schema: type[_SectionT]) -> _SectionT: ...
    @overload
    def section(self, name: str, *, schema: None = None) -> Any: ...
    @overload
    def section(self, name: str, *, schema: SchemaInput) -> Any: ...
    def section(self, name: str, *, schema: SchemaInput | None = None) -> Any:
        """One archive slot by name, checked against an injected class: ``entry.section("WKlogic", schema=WKlogic)``.

        For repeating slots (``run``) use :meth:`sections`.
        """
        value = self._slot(name)
        if isinstance(value, (list, tuple, MSubSectionList)):
            raise TypeError(f"{name!r} repeats; use entry.sections({name!r}, schema=...).")
        return _checked(value, schema, name, self)

    @overload
    def sections(self, name: str, *, schema: type[_SectionT]) -> list[_SectionT]: ...
    @overload
    def sections(self, name: str, *, schema: None = None) -> list[Any]: ...
    @overload
    def sections(self, name: str, *, schema: SchemaInput) -> list[Any]: ...
    def sections(self, name: str, *, schema: SchemaInput | None = None) -> list[Any]:
        """A repeating archive slot by name, every item checked: ``entry.sections("run", schema=Run2)``."""
        value = self._slot(name)
        items = list(value) if isinstance(value, (list, tuple, MSubSectionList)) else [value]
        return [_checked(item, schema, f"{name}[{index}]", self) for index, item in enumerate(items)]

    def context(self, section: Any) -> SectionContext[Any]:
        """The section's place in the archive (path, parent, entry, reference): ``entry.context(entry.data)``."""
        return self._data.context(section)

    def show_path(self, section: Any, *, resolve: bool = False) -> str:
        """Where ``section`` sits, each step's class, and where its references point (see ``show_path``)."""
        from ._navigation import show_path

        return show_path(section, resolve=resolve)

    def at(self, path: str) -> Any:
        """Resolve one archive path, loading only its complete top-level branch.

        Accepts ``/run/0/system/0`` and the equivalent local fragment
        ``#/run/0/system/0``. The returned value is the native NOMAD section or
        terminal value; repeated access reuses this entry's archive cache.
        """
        if not isinstance(path, str) or not path:
            raise ValueError("path must be a non-empty archive path.")
        if path.startswith("#"):
            path = path[1:]
        if not path.startswith("/"):
            raise ValueError("path must start with '/' or '#/'.")
        return self.archive.m_resolve(path)

    def find(self, name: str | None = None, *, branches: Sequence[str] = (),
             type: type[MSection] | str | None = None) -> list[Any]:
        """Find populated native sections by subsection name in loaded branches.

        ``branches`` is explicit to keep network cost predictable; for example,
        ``entry.find("dos_electronic", branches=("run",))`` loads only ``run``.
        The result preserves native NOMAD objects and their archive context.
        """
        if name is not None and (not isinstance(name, str) or not name.isidentifier()):
            raise ValueError("name must be a native archive field name.")
        if name is None and type is None:
            raise ValueError("Pass name= or type=.")
        if type is not None and not isinstance(type, (str, builtins.type)):
            raise TypeError("type must be a native MSection class or qualified definition name.")
        if not branches:
            raise ValueError("Pass at least one branch explicitly, for example branches=('run',).")
        found: list[Any] = []

        def visit(section: MSection) -> None:
            for definition in section.m_def.all_sub_sections.values():
                value = getattr(section, definition.name, None)
                children = value if isinstance(value, (list, tuple, MSubSectionList)) else (value,)
                for child in children:
                    if not isinstance(child, MSection):
                        continue
                    definition_name = child.m_def.qualified_name()
                    type_match = (type is None or
                                  (isinstance(type, str) and definition_name == type) or
                                  (isinstance(type, builtins.type) and isinstance(child, type)))
                    if (name is None or definition.name == name) and type_match:
                        found.append(child)
                    visit(child)

        for branch in branches:
            value = getattr(self.archive, branch)
            if isinstance(value, MSection):
                visit(value)
            elif isinstance(value, (list, tuple, MSubSectionList)):
                for section in value:
                    if isinstance(section, MSection):
                        visit(section)
        return found

    def _read_as(self, model: Any) -> None:
        """Let ``schema=YourClass`` decide which local class stored data is read as (see ``local_class_for``).

        Unchanged data read before without a choice (NOMAD's class, or the one local class found) is
        read again as yours. Data read as another class chosen with an earlier ``schema=``, or with
        unsaved changes, raises ``SchemaBindingConflictError``: switching would detach the object
        you hold or lose the changes.
        """
        from ._schema_arg import origin_for

        if not isinstance(model, type) or not issubclass(model, MSection) or origin_for(self._data, model) is None:
            return
        archive = self.archive
        current = getattr(archive.native, "data", None) if "data" in archive._loaded else None
        if isinstance(current, MSection) and not isinstance(current, model) and _same_schema(self._data, current, model):
            unsaved = archive.changed("data")
            if unsaved or type(current) in archive._context._prefer:     # chosen with an earlier schema=
                raise _binding_conflict(self, current, model, unsaved)
            archive._context.prefer(model)
            archive.invalidate()
            return
        archive._context.prefer(model)

    def data_as_model(self, model: type[_ModelT] | DataModelBinding[_ModelT]) -> _ModelT:
        """Return ``data`` as an explicitly expected native NOMAD model (advanced; supported).

        The main way is ``Entry.get(entry, client=..., schema=Model)``, which calls this. Use it
        directly for an entry you already hold: one typed ``Entry[Any]`` (from a query or a
        project listing), to check it against a model before using it.

        Pass a native class directly or a generated :class:`DataModelBinding`.
        This validates identity for IDEs and type checkers; it never creates a
        parallel SDK model or coerces an unknown wire mapping.

        Choosing the class, checking for a conflicting binding, reading again, and checking the
        result run as one step per entry: of two threads binding one entry to two classes, one
        wins and the other gets ``SchemaBindingConflictError``.
        """
        with self.archive._load_lock:
            return self._data_as_model(model)

    def _data_as_model(self, model: Any) -> Any:
        from ._schema_arg import DataModelBinding

        binding = model if isinstance(model, DataModelBinding) else None
        expected_model = binding.model if binding is not None else model
        self._read_as(expected_model)
        try:
            value = self.data
        except AttributeError:
            value = None
        _refuse_untyped(value, "/data")
        if binding is None:
            from ._schema_arg import check_read

            check_read(value, expected_model, "/data", self._data, self)
            from typing import cast

            return cast(_ModelT, value)
        if not isinstance(expected_model, type) or not issubclass(expected_model, MSection):
            raise TypeError("model must be a native NOMAD MSection class.")
        if isinstance(value, MSection) and _matches_origin(value, expected_model, self._data):
            from typing import cast

            return cast(_ModelT, value)
        expected = expected_model.m_def.qualified_name()
        if isinstance(value, expected_model):
            return value
        if isinstance(value, dict):
            actual_value = value.get("m_def")
            actual = actual_value if isinstance(actual_value, str) else None
        elif isinstance(value, MSection):
            actual = value.m_def.qualified_name()
            if binding is not None and actual == binding.definition_name:
                if not binding.matches_definition(type(value)):
                    from ..exceptions import SchemaMismatchError

                    raise SchemaMismatchError(
                        expected,
                        ["the local binding and deployment definition have different fields"],
                    )
                from typing import cast

                return cast(_ModelT, value)
        else:
            actual = type(value).__name__ if value is not None else None
        from ..exceptions import DataModelMismatchError

        raise DataModelMismatchError(expected, actual)

    @property
    def datasets(self) -> list[Dataset]:
        """The datasets this entry belongs to."""
        from ._admin import datasets_of

        return datasets_of(self)

    def referenced_by(self, *, path: str | None = None, owner: str = "visible") -> EntryQuery:
        """The entries whose archives reference this entry, as a query (one search).

        NOMAD indexes every reference an archive makes (``entry_references``), so
        this finds, for example, every analysis or workflow that uses a sample or a
        calculation, also in other projects. Pass an archive ``path`` to match one
        section within this entry. ``owner`` limits whose entries are searched.
        """
        from ._query import Entries, F

        query = Entries(client=self._data._client, owner=owner)
        target = F.entry_references.target_entry_id == self.id
        if path is not None:
            if not isinstance(path, str) or not path.startswith("/"):
                raise ValueError("path must be an absolute archive path such as '/run/0/system/1'.")
            target = target & (F.entry_references.target_path == path)
        return query.filter(target)

    def refers_to(self) -> list[Entry]:
        """The other entries this entry's archive references, in order (from its metadata).

        Nothing is read from the targets until you use them.
        """
        targets: dict[str, Entry] = {}
        for reference in self.metadata.to_rest().get("entry_references") or []:
            target = reference.get("target_entry_id")
            if target and target != self.id and target not in targets:
                entry = self._data.entry(target)
                entry._upload_id = entry._upload_id or reference.get("target_upload_id")
                targets[target] = entry
        return list(targets.values())

    def describe(self) -> Description:
        """Where the entry is, its type and parser, the definitions its archive uses, and what it references.

        Reads only the entry's metadata (one request, once); ``entry.data.describe()``
        describes the data itself.
        """
        from .._describe import Description, Row, preview
        from ._metainfo import definition_of

        metadata = self.metadata
        values = metadata._values
        facts = [("project", values.get("upload_id") or ""), ("mainfile", values.get("mainfile") or ""),
                 ("type", values.get("entry_type") or ""), ("parser", values.get("parser_name") or "")]
        if values.get("entry_create_time"):
            facts.append(("created", preview(metadata.entry_create_time)))
        if "published" in values:
            facts.append(("state", "published" if values["published"] else "unpublished"))
        used = [d.get("definition_qualified_name") for d in values.get("section_defs") or []
                if d.get("used_directly", True) and d.get("definition_qualified_name")]
        definitions = []
        for name in sorted(set(used)):
            known = definition_of(name)
            definitions.append(Row(known.name if known else name.rsplit(".", 1)[-1], name))
        references = [Row(r.get("target_entry_id", ""), r.get("source_path", ""), r.get("target_path", ""))
                      for r in values.get("entry_references") or [] if r.get("target_entry_id") != self.id]
        groups = tuple(group for group in (("Definitions", tuple(definitions)), ("References", tuple(references)))
                       if group[1])
        return Description(self.id, "entry", facts=tuple(fact for fact in facts if fact[1]), groups=groups)

    def workflow_graph(self, *, max_depth: int = 10, max_nodes: int = 1_000) -> WorkflowGraph:
        """The bounded task graph below ``workflow2``, followed across entries and projects."""
        from ._workflow import build

        return build(self, max_depth=max_depth, max_nodes=max_nodes)

    def prefetch(self, *sections: Any) -> Entry:
        """Read complete top-level archive branches now, or ``"*"`` for everything.

        Use :meth:`ArchiveRoot.project` for a detached narrow projection.
        """
        self.archive.m_load(*sections)
        return self

    @property
    def metadata(self) -> EntryMetadata:
        """The entry's searchable metadata. Reads once; ``refresh()`` reads again."""
        if self._metadata is None:
            self._read_metadata()                 # first read: keep loaded archive data and unsaved changes
        return self._metadata  # type: ignore[return-value]

    @property
    def entry_id(self) -> str:
        """The REST name of ``id``, so an entry can be passed to any operation."""
        return self.id

    @property
    def project(self) -> Project:
        if self._upload_id is None:
            self._upload_id = self.metadata["upload_id"]
        return self._data.project(self._upload_id)

    @property
    def mainfile(self) -> str:
        return self._summary.mainfile if self._summary is not None else self.metadata["mainfile"]

    @property
    def folder(self) -> RawDir:
        """The project folder that holds the mainfile, e.g. to read files next to it."""
        from ._files import RawDir

        parent = self.mainfile.rpartition("/")[0]
        return RawDir(self.project, parent)

    @property
    def reference(self) -> str:
        upload_id = self._upload_id or self.metadata["upload_id"]
        return str(Reference(upload_id, self.id))

    def refresh(self) -> Entry:
        """Read the metadata again and forget the loaded archive sections (and unsaved changes to them)."""
        if self._archive is not None:
            self._archive.invalidate()
        return self._read_metadata()

    def _read_metadata(self) -> Entry:
        result = self._data._client.entries.get(self.id)
        self._metadata = EntryMetadata(self, result.data)
        self._upload_id = result.data.get("upload_id", self._upload_id)
        return self

    def __repr__(self) -> str:
        mainfile = self._summary.mainfile if self._summary is not None else (
            self._metadata["mainfile"] if self._metadata is not None else None)
        return f"<Entry {self.id}{' ' + mainfile if mainfile else ''}>"


def _checked(value: Any, schema: Any, where: str, entry: Entry | None = None) -> Any:
    """``value`` when it is what the injected ``schema`` names (or no schema was given)."""
    if schema is None:
        return value
    _refuse_untyped(value, where)
    from ._schema_arg import DataModelBinding
    from ._schema_arg import check_read

    if isinstance(schema, DataModelBinding):
        schema = schema.model
    check_read(value, schema, where, entry._data if entry is not None else None, entry)
    return value


def _matches_origin(value: MSection, model: type, data: Any) -> bool:
    """For a class from a generated module: is ``value`` that schema (same file), with the same fields?

    The runtime object is NOMAD's class built from the project's schema file; the generated class
    is its local copy. Same file, different fields → ``SchemaMismatchError`` (regenerate).
    """
    from ._schema_arg import origin_for

    root = value.m_root()
    context = getattr(root, "m_context", None)
    owner = getattr(context, "_entry", None)
    client_data = owner._data if owner is not None else data
    origin = origin_for(client_data, model)
    if origin is None:
        return False
    reference = client_data._schemas.reference_for(type(value)) if client_data is not None else None
    from ._schemas import CUSTOM_REF, _field_differences

    match = CUSTOM_REF.match(reference or "")
    same_file = bool(match) and match["path"] == origin.path and (match["upload"] in (None, origin.upload_id))
    if not same_file or value.m_def.name != origin.name:
        return False
    problems = _field_differences(model, type(value))
    if not problems:
        from ._identity import definition_fingerprint, structure_differences

        if definition_fingerprint(model) != definition_fingerprint(type(value)):
            problems = structure_differences(model, type(value))   # enum values, defaults, bases, targets…
    if problems:
        from ..exceptions import SchemaMismatchError

        raise SchemaMismatchError(origin.name, [*problems, "the schema changed since the module was generated; "
                                                           "generate it again (nomad-api schema generate ...)"])
    return True


def _same_schema(data: Any, value: MSection, model: type) -> bool:
    """Is ``model`` (a class with an origin) another class for the stored schema ``value`` was read with?"""
    from ._identity import definition_fingerprint
    from ._schema_arg import origin_for
    from ._schemas import CUSTOM_REF

    origin = origin_for(data, model)
    match = CUSTOM_REF.match(data._schemas.reference_for(type(value)) or "")
    return (origin is not None and match is not None and match["upload"] == origin.upload_id
            and match["path"] == origin.path and value.m_def.name == origin.name
            and definition_fingerprint(model) == definition_fingerprint(type(value)))


def _binding_conflict(entry: Entry, value: MSection, model: type, unsaved: bool) -> Exception:
    from ..exceptions import SchemaBindingConflictError
    from ._schema_arg import stored_qualified

    from ._namespaces import cached_schemas
    from ._schema_arg import origin_for

    def name(cls: type) -> str:
        if origin_for(entry._data, cls) is None:
            return f"NOMAD's {cls.__name__} from the stored file"
        if cls.__module__.startswith("nomad.metainfo"):        # a cached module's class
            found = next((item for item in cached_schemas(entry._data.endpoint) if item.cls is cls), None)
            if found is not None:
                return f"nomad_schemas.{found.module}.{cls.__name__}"
        return f"{cls.__module__}.{cls.__qualname__}"

    bound, requested = name(type(value)), name(model)
    again = f"Entry.get({entry.id!r}, client=client, schema={model.__name__})"
    options = [f"keep the class it is read as: schema={bound}" if origin_for(entry._data, type(value)) is not None
               else "keep it as it is: Entry.get(...) without schema="]
    if unsaved:
        options += [f"keep your changes: entry.save_changes(), then entry.refresh() and {again}",
                    f"discard them: entry.refresh(), then {again}"]
    else:
        options += [f"read it again as {requested}: entry.refresh(), then {again} "
                    f"(objects you read before stay {bound}, no longer connected to the entry)"]
    return SchemaBindingConflictError(entry.id, bound, requested, stored_qualified(entry._data, value), unsaved,
                                      options)


def _refuse_untyped(value: Any, where: str) -> None:
    """A schema check cannot run on data whose model is not available: say why, and how to fix it."""
    from ._untyped import UntypedSection, _fix

    if isinstance(value, UntypedSection):
        from ..exceptions import ModelNotInstalledError

        raise ModelNotInstalledError(value._where, value.model, None, _fix(value._data, value.model, value._where))


def _warn_collisions(slots: dict[str, Any]) -> None:
    """Once per process: archive slots shadowed by Entry's own members stay at ``entry.archive.<name>``."""
    global _collisions_warned
    if _collisions_warned:
        return
    _collisions_warned = True
    shadowed = sorted(name for name in slots if name not in _EXPLICIT_SLOTS and hasattr(Entry, name))
    if shadowed:
        warnings.warn(f"Archive sections {', '.join(shadowed)} share a name with Entry's own members; "
                      f"read them as entry.archive.<name>.", UserWarning, stacklevel=4)


_EXPLICIT_SLOTS = frozenset({"results", "data", "workflow2", "measurement", "tabular_tree", "definitions", "run",
                             "metadata"})   # entry.metadata is the search metadata, by design (documented)


def _typed_metadata(entry: Entry, name: str, value: Any) -> Any:
    """Sections for nested metadata (``results``, ``optimade``, …), converted quantities otherwise."""
    from ._metainfo import convert_value, section_class, sub_definition
    from ._archive import _section

    metadata = section_class("nomad.datamodel.datamodel.EntryMetadata")
    definition = metadata.m_def if metadata is not None else None
    hint = "nomad.datamodel.results.Results" if name == "results" else (
        sub_definition(definition.all_sub_sections[name]).qualified_name()
        if definition and name in definition.all_sub_sections and sub_definition(definition.all_sub_sections[name])
        else None)
    if isinstance(value, dict):
        return _section(entry, (name,), value, hint)
    if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
        return [_section(entry, (name, index), item, hint) for index, item in enumerate(value)]
    quantity = definition.all_quantities.get(name) if definition else None
    if quantity is not None:
        return convert_value(quantity, value)
    return value


class EntryMetadata:
    """An entry's metadata, readable by attribute or key, as NOMAD returns it.

    ``comment``, ``references``, and ``external_id`` can be changed; call
    :meth:`save_changes` to send them (``entries:write``).
    """

    __slots__ = ("_entry", "_values", "_changes")

    def __init__(self, entry: Entry, values: dict[str, Any]) -> None:
        object.__setattr__(self, "_entry", entry)
        object.__setattr__(self, "_values", dict(values))
        object.__setattr__(self, "_changes", {})

    def __getattr__(self, name: str) -> Any:
        """A metadata field, typed by NOMAD's ``EntryMetadata`` definition: ``metadata.results.material``
        is a section, times are ``datetime``; ``metadata["name"]`` gives the raw value."""
        if name.startswith("_"):
            raise AttributeError(name)
        if name in self._changes:
            return self._changes[name]
        try:
            value = self._values[name]
        except KeyError:
            raise AttributeError(f"Entry {self._entry.id} has no metadata field {name!r}.") from None
        return _typed_metadata(self._entry, name, value)

    def __getitem__(self, name: str) -> Any:
        return self._changes.get(name, self._values[name])

    def __contains__(self, name: str) -> bool:
        return name in self._values or name in self._changes

    def __setattr__(self, name: str, value: Any) -> None:
        if name not in _EDITABLE:
            raise AttributeError(f"{name!r} cannot be edited here; editable fields are {', '.join(sorted(_EDITABLE))}.")
        self._changes[name] = value

    def __dir__(self) -> list[str]:
        return sorted(set(self._values) | _EDITABLE | {"describe", "save_changes", "to_rest", "unsaved_changes"})

    @property
    def unsaved_changes(self) -> dict[str, Any]:
        return dict(self._changes)

    def describe(self, *, depth: int = 0) -> Description:
        """The metadata fields this entry has, typed by NOMAD's ``EntryMetadata``, with values.

        ``depth=1`` also describes the nested sections, such as ``results``.
        """
        from .._describe import Description, Row, preview, quantity_kind
        from ._metainfo import section_class, sub_kind
        from ._archive import Section, SectionList, describe_data

        cls = section_class("nomad.datamodel.datamodel.EntryMetadata")
        definition = cls.m_def if cls is not None else None
        rows, children = [], []
        for name in self._values:
            value = getattr(self, name)
            quantity = definition.all_quantities.get(name) if definition else None
            sub = definition.all_sub_sections.get(name) if definition else None
            if isinstance(value, Section) or (isinstance(value, list) and value and isinstance(value[0], Section)):
                kind = sub_kind(sub) if sub else type(value).__name__
                names = list(value.m_to_dict()) if isinstance(value, Section) else [
                    f"{len(value)} section{'' if len(value) == 1 else 's'}"
                ]
                rows.append(Row(name, kind, ", ".join(n for n in names if n != "m_def")))
                if depth and isinstance(value, Section):
                    children.append(describe_data(value, depth=depth - 1))
            else:
                rows.append(Row(name, quantity_kind(quantity) if quantity else type(value).__name__, preview(value),
                                quantity.description if quantity else ""))
        return Description("EntryMetadata", "metadata", name=self._entry.id,
                           text=definition.description if definition else "",
                           groups=(("Fields", tuple(rows)),), children=tuple(children))

    def save_changes(self, *, verify_only: bool = False) -> EntryMetadata:
        """Send the changed fields to NOMAD, then read the metadata again."""
        if not self._changes:
            return self
        client = self._entry._data._client
        client.entries.edit(metadata=dict(self._changes), entries=[self._entry.id], verify_only=verify_only)
        if verify_only:
            return self
        self._changes.clear()
        return self._entry.refresh().metadata

    def to_rest(self) -> dict[str, Any]:
        """The metadata exactly as NOMAD returned it."""
        return dict(self._values)

    def __repr__(self) -> str:
        return f"<EntryMetadata {self._entry.id} mainfile={self._values.get('mainfile')!r}>"


# Imported last: these modules import this one.
from ._project import Project  # noqa: E402
