"""Data objects: projects, entries, and their metadata, connected to one client."""

from __future__ import annotations

import builtins
from collections.abc import Iterator, Sequence
from os import PathLike
from typing import TYPE_CHECKING, Any, TypeVar
from weakref import WeakValueDictionary

from nomad.datamodel import EntryArchive
from nomad.metainfo import MSection
from nomad.metainfo.util import MSubSectionList

from .._core._ids import EntryLike, UploadLike
from ..entries._operations import entry_id as _entry_id
from ..uploads._models import Upload
from ..uploads._operations import upload_id as _upload_id
from ._references import Reference

if TYPE_CHECKING:
    from os import PathLike as _PathLike

    from .._describe import Description
    from pathlib import Path

    from .._client import NomadClient
    from ..ownership._models import OwnershipTransfer
    from ..ownership._operations import BoundOwnershipTransferOperations
    from ._admin import Dataset, Datasets, Members
    from ._bindings import ArchiveModelBinding, DataModelBinding
    from ._deployment import Deployment
    from ._workflow import WorkflowGraph
    from ._schemas import ProjectSchemas
    from ._archive import ArchiveRoot, Section, SectionList
    from ._query import EntryQuery
    from ._files import RawDir, RawFile

_EDITABLE = frozenset({"comment", "references", "external_id"})
_ModelT = TypeVar("_ModelT", bound=MSection)
_ArchiveT = TypeVar("_ArchiveT", bound=EntryArchive)


def _data_for(client: NomadClient | None, target: object, kind: str) -> Data:
    """The ``Data`` that a constructor works with: the given client's, or the target object's."""
    if client is not None:
        data = getattr(client, "data", None)
        if not isinstance(data, Data):
            raise TypeError(f"client= must be a NomadClient, not {type(client).__name__}.")
        return data
    if isinstance(target, _Bound):
        return target._data
    raise TypeError(f"Pass the client: {kind}({target!r}, client=client).")


class _Bound:
    """Base for objects that belong to one client; never picklable."""

    __slots__ = ("_data", "__weakref__")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Construction happens in ``__new__``, which returns the client's object for the ID."""

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError(f"{type(self).__name__} objects cannot be pickled. Send obj.reference and resolve it "
                        "with client.data.resolve() in the other process.")


class Data:
    """The data objects of one client: ``Data(client=client)``, the same object as ``client.data``.

    Every project and entry is reachable from here, directly by ID or by a
    portable reference. Within one client, the same ID always gives the same
    object, whether you write ``Project("UP1", client=client)`` or
    ``client.data.project("UP1")``.
    """

    def __new__(cls, *, client: NomadClient) -> Data:
        return _data_for(client, None, "Data")

    def __init__(self, *, client: NomadClient | None = None) -> None:
        """Construction happens in ``__new__``; ``client.data`` is created with the client."""

    @classmethod
    def _make(cls, client: NomadClient) -> Data:
        from ._plugins import PluginSchemas
        from ._schemas import SchemaRegistry

        data = object.__new__(cls)
        data._client = client
        data._objects: WeakValueDictionary[tuple[str, str], _Bound] = WeakValueDictionary()
        data._schemas = SchemaRegistry(data)
        data._plugins = PluginSchemas(data)
        data._deployment = None
        return data

    @property
    def endpoint(self) -> str:
        return self._client._pipeline.endpoint

    # ── projects ────────────────────────────────────────────────────────────
    def create_project(self, name: str, *, files: Sequence[str | PathLike[str]] = (),
                       embargo_months: int = 0, wait: bool = True, timeout: float = 600) -> Project:
        """Create a project from local files; by default wait until NOMAD has processed it."""
        snapshot = self._client.uploads.create(files=files, upload_name=name, embargo_length=embargo_months)
        project = self._project(snapshot.upload_id, snapshot)
        return project.wait_until_processed(timeout=timeout) if wait else project

    def project(self, project: UploadLike) -> Project:
        """Return the project (REST: upload) with this ID. Its metadata loads on first use."""
        snapshot = project if isinstance(project, Upload) else None
        return self._project(self._key(project, Project, "upload_id"), snapshot)

    def projects(self, *, published: bool | None = None, limit: int | None = None) -> Iterator[Project]:
        """Iterate your projects, optionally only published or unpublished ones."""
        filters = {} if published is None else {"is_published": published}
        for snapshot in self._client.uploads.list(limit=limit, **filters):
            yield self._project(snapshot.upload_id, snapshot)

    # ── entries ─────────────────────────────────────────────────────────────
    @property
    def entries(self) -> EntryQuery:
        """Search all entries you can see (``owner="visible"``): ``filter``, ``of_type``, ``sort_by``, …"""
        from ._query import EntryQuery

        return EntryQuery(self)

    @property
    def deployment(self) -> Deployment:
        """What the deployment offers: version, parsers, plugins, schema packages (``GET /info``, read once)."""
        from ._deployment import Deployment

        if self._deployment is None:
            self._deployment = Deployment._make(self)
        return self._deployment

    @property
    def datasets(self) -> Datasets:
        """Create datasets, and list or find yours: ``client.data.datasets.create("Si PBE")``."""
        from ._admin import Datasets

        return Datasets(self)

    def import_bundle(self, *, file: str | _PathLike[str], embargo_months: int = 0, wait: bool = True,
                      timeout: float = 600) -> Project:
        """Import a project bundle (administrators only, ``uploads:import``) and return the new project."""
        from ._admin import import_bundle

        return import_bundle(self, file=file, embargo_months=embargo_months, wait=wait, timeout=timeout)

    def generate_full_schema_local(
        self,
        output: str | _PathLike[str],
        *,
        schema_files: Sequence[str | _PathLike[str]] = (),
        stubs: bool = False,
        overwrite: bool = False,
        max_models: int = 4096,
        root_model: str | None = None,
        binding_name: str | None = None,
    ) -> tuple[Path, ...]:
        """Write imports for all locally registered models plus trusted schema files.

        This is a local operation. It neither contacts this client's deployment nor
        downloads or executes server-provided Python code.
        """
        from ..schema_tools import generate_full_schema_local

        return generate_full_schema_local(
            output,
            schema_files=schema_files,
            stubs=stubs,
            overwrite=overwrite,
            max_models=max_models,
            root_model=root_model,
            binding_name=binding_name,
        )

    def search(self, *, owner: str = "visible") -> EntryQuery:
        """Search with another ``owner``, such as ``"public"``, ``"user"``, or ``"shared"``."""
        from ._query import EntryQuery

        return EntryQuery(self, owner=owner)

    def entry(self, entry: EntryLike) -> Entry:
        """Return the entry with this ID. Its metadata loads on first use."""
        return self._entry(self._key(entry, Entry, "entry_id"))

    # ── references ──────────────────────────────────────────────────────────
    def resolve(self, reference: str | Reference | SectionLocator) -> Project | Entry | Section | SectionList | Any:
        """Return the object a reference names.

        ``nomad:/uploads/UP1`` gives a project, ``…/archive/E1`` an entry, and
        ``…/archive/E1#/run/0/system/1`` that section of the entry's archive.
        """
        from ._context import SectionLocator

        if isinstance(reference, SectionLocator):
            if reference.identity.deployment.rstrip("/") != self.endpoint.rstrip("/"):
                raise ValueError("This locator belongs to another NOMAD deployment.")
            entry = self.entry(reference.identity.entry_id)
            entry._upload_id = reference.identity.upload_id
            return entry.archive.m_resolve(reference.path)
        ref = reference if isinstance(reference, Reference) else Reference.parse(reference)
        if ref.entry_id is None:
            if ref.fragment:
                raise ValueError("Only entry references can point into an archive (…/archive/<entry_id>#/path).")
            return self.project(ref.upload_id)
        entry = self.entry(ref.entry_id)
        entry._upload_id = ref.upload_id
        return entry.archive.m_resolve(ref.fragment[1:] or "/") if ref.fragment else entry

    def locator(self, value: object) -> SectionLocator:
        """Return a safe, serializable locator for a native archive section."""
        from ._context import locator_for

        locator = locator_for(value)
        if locator.identity.deployment.rstrip("/") != self.endpoint.rstrip("/"):
            raise ValueError("This section belongs to another NOMAD deployment.")
        return locator

    def entries_referencing(self, value: object, *, owner: str = "visible") -> EntryQuery:
        """Find entries whose archives reference a native section or locator."""
        from ._context import locator_for
        from ._query import Entries, F

        locator = locator_for(value)
        if locator.identity.deployment.rstrip("/") != self.endpoint.rstrip("/"):
            raise ValueError("This section belongs to another NOMAD deployment.")
        return Entries(client=self._client, owner=owner).filter(
            F.entry_references.target_entry_id == locator.identity.entry_id,
            F.entry_references.target_path == locator.path,
        )

    def __call__(self, target: object) -> Project | Entry:
        """Resolve a reference string or rebind an object from another client."""
        if isinstance(target, Project):
            return self.project(target)
        if isinstance(target, Entry):
            return self.entry(target)
        if isinstance(target, (str, Reference)):
            if isinstance(target, str) and not target.startswith(("nomad:", "/uploads/")):
                raise ValueError(f"{target!r} could be a project or an entry ID. Use client.data.project() "
                                 "or client.data.entry(), or pass a nomad: reference.")
            return self.resolve(target)
        raise TypeError("Pass a reference string, a Project, or an Entry.")

    # ── internals ───────────────────────────────────────────────────────────
    def _key(self, target: object, kind: type, attribute: str) -> str:
        if isinstance(target, kind):
            other = target._data
            if other is not self and other.endpoint != self.endpoint:
                raise ValueError(f"This {kind.__name__.lower()} belongs to {other.endpoint}; IDs are only valid "
                                 "on the deployment that issued them.")
            return getattr(target, "id")
        if attribute == "upload_id":
            return _upload_id(target)
        return _entry_id(target)

    def _project(self, upload_id: str, snapshot: Upload | None = None) -> Project:
        project = self._objects.get(("project", upload_id))
        if project is None:
            project = Project._make(self, upload_id)
            self._objects[("project", upload_id)] = project
        if snapshot is not None:
            project._snapshot = snapshot
        return project  # type: ignore[return-value]

    def _entry(self, entry_id: str) -> Entry:
        entry = self._objects.get(("entry", entry_id))
        if entry is None:
            entry = Entry._make(self, entry_id)
            self._objects[("entry", entry_id)] = entry
        return entry  # type: ignore[return-value]


class Project(_Bound):
    """A NOMAD project (REST: upload): your files, entries, members, and publication state.

    Accessing ``metadata`` may read from NOMAD once; ``refresh()`` reads again.
    Iterating a project yields its entries.
    """

    __slots__ = ("id", "_snapshot")

    def __new__(cls, project: UploadLike, /, *, client: NomadClient | None = None) -> Project:
        """The project with this ID: ``Project("UP1", client=client)`` is ``client.data.project("UP1")``.

        ``project`` is an ID, a ``nomad:`` reference, an ``Upload`` record, or a
        ``Project`` (with ``client=``, bound to that client instead).
        """
        return _data_for(client, project, "Project").project(project)

    @classmethod
    def _make(cls, data: Data, upload_id: str) -> Project:
        project = object.__new__(cls)
        project._data, project.id, project._snapshot = data, upload_id, None
        return project

    @classmethod
    def create(cls, *, client: NomadClient, name: str, files: Sequence[str | PathLike[str]] = (),
               embargo_months: int = 0, wait: bool = True, timeout: float = 600) -> Project:
        """Create a project from local files; the same as ``client.data.create_project(...)``."""
        return client.data.create_project(name, files=files, embargo_months=embargo_months, wait=wait,
                                          timeout=timeout)

    @classmethod
    def list(cls, *, client: NomadClient, published: bool | None = None,
             limit: int | None = None) -> Iterator[Project]:
        """Your projects; the same as ``client.data.projects(...)``."""
        return client.data.projects(published=published, limit=limit)

    @property
    def metadata(self) -> Upload:
        """The project's upload record (name, members, processing state, publication). Reads once."""
        if self._snapshot is None:
            self._snapshot = self._data._client.uploads.get(self.id)
        return self._snapshot

    @property
    def upload_id(self) -> str:
        """The REST name of ``id``, so a project can be passed to any operation."""
        return self.id

    @property
    def name(self) -> str | None:
        return self.metadata.upload_name

    # ── members and ownership ───────────────────────────────────────────────
    @property
    def members(self) -> Members:
        """The project's main author, coauthors, and reviewers (users and groups), as IDs."""
        from ._admin import members_of

        return members_of(self)

    def member_users(self) -> dict[str, list]:
        """The members' user records by role: ``{"main_author": [...], "coauthor": [...], "reviewer": [...]}``."""
        from ._admin import member_users

        return member_users(self)

    def add_member(self, *members: object, role: str = "coauthor") -> Project:
        """Add users or groups as ``"coauthor"`` (can edit) or ``"reviewer"`` (can read) (``uploads:write``)."""
        from ._admin import change_members

        return change_members(self, members, role, "add")

    def remove_member(self, *members: object, role: str | None = None) -> Project:
        """Remove users or groups from a role, or from every role when ``role`` is omitted."""
        from ._admin import change_members

        return change_members(self, members, role, "remove")

    def set_embargo(self, months: int) -> Project:
        """Set the embargo applied at publication, 0 to 36 months (unpublished projects, ``uploads:write``)."""
        if type(months) is not int or not 0 <= months <= 36:
            raise ValueError("months must be a whole number from 0 to 36.")
        if self.metadata.published:
            raise ValueError(f"{self.id} is published; an embargo can only be lifted now (lift_embargo).")
        self._snapshot = self._data._client.uploads.edit(self.id, metadata={"embargo_length": months})
        return self

    @property
    def ownership_resource_type(self) -> str:
        return "upload"

    @property
    def ownership_resource_id(self) -> str:
        return self.id

    @property
    def ownership_transfers(self) -> BoundOwnershipTransferOperations:
        """Ownership transfers of this project: ``create(target=…)``, ``get()``."""
        return self._data._client.ownership_transfers.for_resource(self)

    def transfer_ownership(self, *, to: object) -> OwnershipTransfer:
        """Offer the project to another user; it moves when they accept (``uploads:write``)."""
        return self.ownership_transfers.create(target=to)

    def download_bundle(self, *, destination: str | _PathLike[str], include_raw_files: bool | None = None,
                        include_archive_files: bool | None = None, include_datasets: bool | None = None,
                        include_schemas: bool | None = None, replace_existing: bool = False) -> Path:
        """Export the project as a bundle zip for another deployment (``uploads:export``)."""
        from ._admin import download_bundle

        return download_bundle(self, destination=destination, include_raw_files=include_raw_files,
                               include_archive_files=include_archive_files, include_datasets=include_datasets,
                               include_schemas=include_schemas, replace_existing=replace_existing)

    @property
    def reference(self) -> str:
        return str(Reference(self.id))

    @property
    def entries(self) -> ProjectEntries:
        return ProjectEntries(self)

    @property
    def workflows(self) -> WorkflowOverview:
        """A lazy project-level overview of entries containing ``workflow2``."""
        from ._workflow import WorkflowOverview

        return WorkflowOverview(self)

    @property
    def calculations(self) -> Iterator[MSection]:
        """Lazily yield native calculations from the project's processed entries."""
        for entry in self.entries.prefetch("run"):
            for run in entry.run:
                yield from run.calculation

    @property
    def methods(self) -> Iterator[MSection]:
        """Lazily yield native computational methods from the project's runs."""
        for entry in self.entries.prefetch("run"):
            for run in entry.run:
                yield from run.method

    @property
    def results(self) -> Iterator[MSection]:
        """Lazily yield normalized result sections from entries that provide them."""
        for entry in self.entries.prefetch("results"):
            try:
                yield entry.results
            except AttributeError:
                continue

    def __iter__(self) -> Iterator[Entry]:
        return iter(self.entries)

    @property
    def files(self) -> RawDir:
        """The project's top folder. No request until you look inside."""
        from ._files import RawDir

        return RawDir(self)

    @property
    def schemas(self) -> ProjectSchemas:
        """The custom schemas defined in this project: list, get a class, or publish new ones."""
        from ._schemas import ProjectSchemas

        return ProjectSchemas(self)

    def create_entry(self, data: Section, *, file_name: str, folder: str = "", m_def: str | None = None,
                     wait: bool = True, timeout: float = 600) -> Entry | None:
        """Write new data (built like ``LabSample(sample_id=...)``) to an ``.archive.json`` file.

        NOMAD processes the file into an entry; with ``wait`` (default) the entry is
        returned. Built-in sections (``eln.ELNSample``) and schemas of this project work.
        """
        from ._schemas import create_entry

        return create_entry(self, data, file_name=file_name, folder=folder, m_def=m_def, wait=wait,
                            timeout=timeout)

    def __getitem__(self, path: str | tuple[str, ...]) -> RawFile | RawDir:
        """A file or folder: ``project["relax/INCAR"]`` is ``project.files["relax/INCAR"]``."""
        return self.files[path]

    def __truediv__(self, path: str | tuple[str, ...]) -> RawFile | RawDir:
        return self.files[path]

    def refresh(self) -> Project:
        """Read the project's metadata from NOMAD again."""
        self._snapshot = self._data._client.uploads.get(self.id)
        return self

    def wait_until_processed(self, *, timeout: float = 600) -> Project:
        """Wait until NOMAD has finished processing; raises ``ProcessingTimeoutError`` after ``timeout``."""
        poller = self._data._client.uploads.wait(self.id)
        self._snapshot = poller.result(timeout=timeout)
        return self

    @property
    def datasets(self) -> list[Dataset]:
        """The datasets that contain entries of this project (one aggregation request)."""
        return self.entries.query.datasets()

    def describe(self) -> Description:
        """Name, publication state, members, and how many entries of each type (two requests at most)."""
        from .._describe import Description, Row, preview
        from ._query import F

        record = self.metadata
        facts = [("name", record.upload_name or ""), ("state", "published" if record.published else "unpublished"),
                 ("entries", str(record.entries or 0)), ("processing", record.process_status or "")]
        if record.embargo_length:
            facts.append(("embargo", f"{record.embargo_length} months"))
        if record.main_author:
            facts.append(("main author", record.main_author))
        if record.coauthors:
            facts.append(("coauthors", ", ".join(record.coauthors)))
        if record.upload_create_time:
            facts.append(("created", preview(record.upload_create_time)))
        counts = self.entries.query.count_by(F.entry_type) if record.entries else {}
        rows = tuple(Row(str(name), value=str(count)) for name, count in counts.items())
        return Description(self.id, "project", text=record.description or "", facts=tuple(facts),
                           groups=(("Entry types", rows),) if rows else ())

    def reprocess(self, *, wait: bool = True, timeout: float = 600) -> Project:
        """Ask NOMAD to process the project again (``uploads:process``)."""
        poller = self._data._client.uploads.begin_process(self.id)
        self._snapshot = poller.result(timeout=timeout) if wait else poller.snapshot
        return self

    # ── changes ─────────────────────────────────────────────────────────────
    def rename(self, name: str) -> Project:
        """Change the project name shown in NOMAD (``uploads:write``)."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Give the project a nonempty name.")
        self._snapshot = self._data._client.uploads.edit(self.id, metadata={"upload_name": name})
        return self

    def publish(self, *, embargo_months: int = 0, confirm: bool = False, wait: bool = True,
                timeout: float = 600) -> Project:
        """Publish the project (``uploads:publish``). Needs ``confirm=True``: it cannot be undone.

        With ``embargo_months`` (1 to 36) only members see the data until the
        embargo ends or is lifted.
        """
        if confirm is not True:
            raise ValueError(f"Publishing {self.id} cannot be undone: its files become read-only. "
                             "Pass confirm=True.")
        poller = self._data._client.uploads.begin_publish(self.id, embargo_length=embargo_months)
        self._snapshot = poller.result(timeout=timeout) if wait else poller.snapshot
        return self

    def lift_embargo(self, *, confirm: bool = False) -> Project:
        """End the embargo now, making the data public (``uploads:publish``). Needs ``confirm=True``."""
        if confirm is not True:
            raise ValueError(f"Lifting the embargo makes {self.id} public at once and cannot be undone. "
                             "Pass confirm=True.")
        self._snapshot = self._data._client.uploads.lift_embargo(self.id)
        return self

    def delete_project(self, *, confirm: bool = False) -> None:
        """Delete the project with all its files and entries (``uploads:write``). Needs ``confirm=True``.

        NOMAD deletes only unpublished projects that are not processing.
        """
        if confirm is not True:
            raise ValueError(f"Deleting {self.id} removes all its files and entries and cannot be undone. "
                             "Pass confirm=True.")
        self._snapshot = self._data._client.uploads.delete(self.id)

    def __repr__(self) -> str:
        if self._snapshot is None:
            return f"<Project {self.id}>"
        s = self._snapshot
        published = "published" if s.published else "unpublished"
        return f"<Project {s.upload_name!r} {self.id} · {s.entries or 0} entries · {s.process_status} · {published}>"


class ProjectEntries:
    """The entries of a project: iterate them, or pick one by ID."""

    def __init__(self, project: Project) -> None:
        self._project = project

    def __iter__(self) -> Iterator[Entry]:
        data = self._project._data
        for record in data._client.uploads.list_entries(self._project.id):
            entry = data._entry(record.entry_id)
            entry._upload_id = record.upload_id
            entry._summary = record
            yield entry

    def __getitem__(self, entry_id: str) -> Entry:
        entry = self._project._data.entry(entry_id)
        if entry._upload_id is not None:
            if entry._upload_id == self._project.id:
                return entry
            raise KeyError(f"Entry {entry.id} does not belong to project {self._project.id}.")
        from ._query import F

        found = self.query.filter(F.entry_id == entry.id).first()
        if found is None:
            raise KeyError(f"Entry {entry.id} does not belong to project {self._project.id}.")
        return found

    def __len__(self) -> int:
        page = next(self._project._data._client.uploads.list_entries(self._project.id, page_size=1).pages())
        return page.pagination.total

    @property
    def query(self) -> EntryQuery:
        """A search limited to this project; the same methods as ``client.data.entries``."""
        from ._query import F

        return self._project._data.entries.filter(F.upload_id == self._project.id)

    def filter(self, *conditions, **equals) -> EntryQuery:
        return self.query.filter(*conditions, **equals)

    def of_type(self, definition) -> EntryQuery:
        return self.query.of_type(definition)

    def where(self, predicate) -> EntryQuery:
        return self.query.where(predicate)

    def sort_by(self, field, *, descending: bool = False) -> EntryQuery:
        return self.query.sort_by(field, descending=descending)

    def get_values(self, field) -> list[Any]:
        return self.query.get_values(field)

    def to_table(self, *fields, **named):
        return self.query.to_table(*fields, **named)

    def count_by(self, field, *, size: int = 20) -> dict[Any, int]:
        return self.query.count_by(field, size=size)

    def with_lowest(self, field, count: int | None = None):
        return self.query.with_lowest(field, count)

    def with_highest(self, field, count: int | None = None):
        return self.query.with_highest(field, count)

    def prefetch(self, *sections: Any, page_size: int = 20) -> Iterator[Entry]:
        """Iterate the entries with these archive sections already loaded, one request per page.

        ``project.entries.prefetch("results", "workflow2")`` replaces one request per
        entry with one per ``page_size`` entries.
        """
        yield from self.query.page_size(page_size).prefetch(*sections)


class Entry(_Bound):
    """One NOMAD entry: a result parsed from a mainfile.

    ``metadata`` is read from NOMAD on first use. ``project`` leads back to the
    entry's project.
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
        if self._archive is None:
            from ._archive import ArchiveRoot

            self._archive = ArchiveRoot(self)
        return self._archive

    @property
    def run(self) -> SectionList:
        """``archive.run``: the simulation runs (program, method, system, calculation)."""
        return self.archive.run

    @property
    def results(self) -> Section:
        """``archive.results``: NOMAD's code-independent summary (material, method, properties)."""
        return self.archive.results

    @property
    def workflow2(self) -> Section:
        """``archive.workflow2``: the workflow, its tasks, inputs, outputs, and results."""
        return self.archive.workflow2

    def workflow_view(self) -> WorkflowView:
        """Return a contextual OO view while preserving the native workflow section."""
        from ._workflow import WorkflowView

        return WorkflowView(self, self.workflow2)

    @property
    def data(self) -> Section | dict[str, Any]:
        """``archive.data``: schema-defined data, such as ELN entries and custom schemas."""
        return self.archive.data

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

    def data_as_model(self, model: type[_ModelT] | DataModelBinding[_ModelT]) -> _ModelT:
        """Return ``data`` as an explicitly expected native NOMAD model.

        Pass a native class directly or a generated :class:`DataModelBinding`.
        This validates identity for IDEs and type checkers; it never creates a
        parallel SDK model or coerces an unknown wire mapping.
        """
        from ._bindings import DataModelBinding

        binding = model if isinstance(model, DataModelBinding) else None
        expected_model = binding.model if binding is not None else model
        if not isinstance(expected_model, type) or not issubclass(expected_model, MSection):
            raise TypeError("model must be a native NOMAD MSection class.")
        try:
            value = self.data
        except AttributeError:
            value = None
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

    def archive_as_model(self, binding: ArchiveModelBinding[_ArchiveT]) -> _ArchiveT:
        """Return the complete native archive through an injected typed binding.

        Loading ``'*'`` is deliberate: a statically complete archive view must not
        represent unfetched branches as absent. The lazy ``entry.archive`` facade
        remains available when callers want branch-at-a-time I/O.
        """
        from typing import cast
        from ._bindings import ArchiveModelBinding, DataModelBinding

        if not isinstance(binding, ArchiveModelBinding):
            raise TypeError("binding must be an ArchiveModelBinding.")
        root = self.archive.m_load("*")
        expected_data = binding.data_model
        if expected_data is not None:
            self.data_as_model(
                expected_data if isinstance(expected_data, DataModelBinding) else expected_data
            )
        return cast(_ArchiveT, root.native)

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
            self.refresh()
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
        """Read the metadata again and forget the loaded archive sections."""
        if self._archive is not None:
            self._archive.invalidate()
        result = self._data._client.entries.get(self.id)
        self._metadata = EntryMetadata(self, result.data)
        self._upload_id = result.data.get("upload_id", self._upload_id)
        return self

    def __repr__(self) -> str:
        mainfile = self._summary.mainfile if self._summary is not None else (
            self._metadata["mainfile"] if self._metadata is not None else None)
        return f"<Entry {self.id}{' ' + mainfile if mainfile else ''}>"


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


NomadData = Data   # the earlier name of Data
