"""Projects (REST: uploads) as objects: ``Project`` and ``ProjectEntries``."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from os import PathLike
from typing import TYPE_CHECKING, Any

from nomad.metainfo import MSection

from .._core._ids import UploadLike
from ..uploads._models import Upload
from ._references import Reference

if TYPE_CHECKING:
    from ._workflow import WorkflowOverview
    from os import PathLike as _PathLike

    from .._describe import Description
    from pathlib import Path

    from .._client import NomadClient
    from ..ownership._models import OwnershipTransfer
    from ..ownership._operations import BoundOwnershipTransferOperations
    from ._admin import Dataset, Members
    from ._schemas import ProjectSchemas
    from ._schema_input import SchemaInput
    from ._archive import Section
    from ._query import EntryQuery
    from ._files import RawDir, RawFile

from ._data import Data, _Bound, _data_for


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

    def create_entry(self, data: Any, *, file_name: str, schema: SchemaInput | None = None, format: Any = None,
                     folder: str = "", m_def: str | None = None, strict: bool = True,
                     replace_existing: bool = False, check_deployment: bool = True, wait: bool = True,
                     timeout: float = 600) -> Entry | None:
        """Write new data as an archive file; the same as ``Entry.create(project=project, ...)``.

        ``data`` is a section (``LabSample(...)``) or a dict checked against ``schema``;
        ``file_name`` may be bare (``"sample_03"``) with ``format=ArchiveFormat.JSON|YAML``.
        NOMAD processes the file into an entry; with ``wait`` (default) the entry is returned,
        and ``ProcessingFailedError`` is raised if processing failed.
        """
        from ._schemas import create_entry

        return create_entry(self, data, file_name=file_name, schema=schema, format=format, folder=folder,
                            m_def=m_def, strict=strict, replace_existing=replace_existing,
                            check_deployment=check_deployment, wait=wait, timeout=timeout)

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


# Imported last: these modules import this one.
from ._entry import Entry  # noqa: E402
