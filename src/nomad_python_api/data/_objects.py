"""Data objects: projects, entries, and their metadata, connected to one client."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from os import PathLike
from typing import TYPE_CHECKING, Any
from weakref import WeakValueDictionary

from ..entries._operations import entry_id as _entry_id
from ..uploads._models import Upload
from ..uploads._operations import upload_id as _upload_id
from ._references import Reference

if TYPE_CHECKING:
    from .._client import NomadClient
    from ._files import RawDir, RawFile

_EDITABLE = frozenset({"comment", "references", "external_id"})


class _Bound:
    """Base for objects that belong to one client; never picklable."""

    __slots__ = ("_data", "__weakref__")

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError(f"{type(self).__name__} objects cannot be pickled. Send obj.reference and resolve it "
                        "with client.data.resolve() in the other process.")


class NomadData:
    """The data objects of one client: ``client.data``.

    Every project and entry is reachable from here, directly by ID or by a
    portable reference. Within one client, the same ID always gives the same
    object.
    """

    def __init__(self, client: NomadClient) -> None:
        self._client = client
        self._objects: WeakValueDictionary[tuple[str, str], _Bound] = WeakValueDictionary()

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

    def project(self, project: Project | Upload | str) -> Project:
        """Return the project (REST: upload) with this ID. Its metadata loads on first use."""
        snapshot = project if isinstance(project, Upload) else None
        return self._project(self._key(project, Project, "upload_id"), snapshot)

    def projects(self, *, published: bool | None = None, limit: int | None = None) -> Iterator[Project]:
        """Iterate your projects, optionally only published or unpublished ones."""
        filters = {} if published is None else {"is_published": published}
        for snapshot in self._client.uploads.list(limit=limit, **filters):
            yield self._project(snapshot.upload_id, snapshot)

    # ── entries ─────────────────────────────────────────────────────────────
    def entry(self, entry: Entry | str) -> Entry:
        """Return the entry with this ID. Its metadata loads on first use."""
        return self._entry(self._key(entry, Entry, "entry_id"))

    # ── references ──────────────────────────────────────────────────────────
    def resolve(self, reference: str | Reference) -> Project | Entry:
        """Return the object a reference names, e.g. ``nomad:/uploads/UP1/archive/E1``."""
        ref = reference if isinstance(reference, Reference) else Reference.parse(reference)
        if ref.fragment:
            raise ValueError("References into archive sections are not supported yet; resolve the entry.")
        if ref.entry_id is None:
            return self.project(ref.upload_id)
        entry = self.entry(ref.entry_id)
        entry._upload_id = ref.upload_id
        return entry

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
            project = Project(self, upload_id)
            self._objects[("project", upload_id)] = project
        if snapshot is not None:
            project._snapshot = snapshot
        return project  # type: ignore[return-value]

    def _entry(self, entry_id: str) -> Entry:
        entry = self._objects.get(("entry", entry_id))
        if entry is None:
            entry = Entry(self, entry_id)
            self._objects[("entry", entry_id)] = entry
        return entry  # type: ignore[return-value]


class Project(_Bound):
    """A NOMAD project (REST: upload): your files, entries, members, and publication state.

    Accessing ``metadata`` may read from NOMAD once; ``refresh()`` reads again.
    Iterating a project yields its entries.
    """

    __slots__ = ("id", "_snapshot")

    def __init__(self, data: NomadData, upload_id: str) -> None:
        self._data, self.id, self._snapshot = data, upload_id, None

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

    @property
    def reference(self) -> str:
        return str(Reference(self.id))

    @property
    def entries(self) -> ProjectEntries:
        return ProjectEntries(self)

    def __iter__(self) -> Iterator[Entry]:
        return iter(self.entries)

    @property
    def files(self) -> RawDir:
        """The project's top folder. No request until you look inside."""
        from ._files import RawDir

        return RawDir(self)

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

    def reprocess(self, *, wait: bool = True, timeout: float = 600) -> Project:
        """Ask NOMAD to process the project again (``uploads:process``)."""
        poller = self._data._client.uploads.begin_process(self.id)
        self._snapshot = poller.result(timeout=timeout) if wait else poller.snapshot
        return self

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
        entry._upload_id = self._project.id
        return entry

    def __len__(self) -> int:
        page = next(self._project._data._client.uploads.list_entries(self._project.id, page_size=1).pages())
        return page.pagination.total


class Entry(_Bound):
    """One NOMAD entry: a result parsed from a mainfile.

    ``metadata`` is read from NOMAD on first use. ``project`` leads back to the
    entry's project.
    """

    __slots__ = ("id", "_upload_id", "_summary", "_metadata")

    def __init__(self, data: NomadData, entry_id: str) -> None:
        self._data, self.id = data, entry_id
        self._upload_id: str | None = None
        self._summary = None
        self._metadata: EntryMetadata | None = None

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
        result = self._data._client.entries.get(self.id)
        self._metadata = EntryMetadata(self, result.data)
        self._upload_id = result.data.get("upload_id", self._upload_id)
        return self

    def __repr__(self) -> str:
        mainfile = self._summary.mainfile if self._summary is not None else (
            self._metadata["mainfile"] if self._metadata is not None else None)
        return f"<Entry {self.id}{' ' + mainfile if mainfile else ''}>"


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
        if name.startswith("_"):
            raise AttributeError(name)
        if name in self._changes:
            return self._changes[name]
        try:
            return self._values[name]
        except KeyError:
            raise AttributeError(f"Entry {self._entry.id} has no metadata field {name!r}.") from None

    def __getitem__(self, name: str) -> Any:
        return self._changes.get(name, self._values[name])

    def __contains__(self, name: str) -> bool:
        return name in self._values or name in self._changes

    def __setattr__(self, name: str, value: Any) -> None:
        if name not in _EDITABLE:
            raise AttributeError(f"{name!r} cannot be edited here; editable fields are {', '.join(sorted(_EDITABLE))}.")
        self._changes[name] = value

    def __dir__(self) -> list[str]:
        return sorted(set(self._values) | _EDITABLE | {"save_changes", "to_rest", "unsaved_changes"})

    @property
    def unsaved_changes(self) -> dict[str, Any]:
        return dict(self._changes)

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
