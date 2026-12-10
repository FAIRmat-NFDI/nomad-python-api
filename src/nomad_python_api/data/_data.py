"""Data objects: one client's ``Data``, the identity map, and the base of bound objects."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from os import PathLike
from threading import RLock
from typing import TYPE_CHECKING, Any, TypeVar, overload
from weakref import WeakKeyDictionary, WeakValueDictionary

from nomad.metainfo import MProxy, MSection

from .._core.values import EntryLike, UploadLike
from ..entries._operations import entry_id as _entry_id
from ..uploads._models import Upload
from ..uploads._operations import upload_id as _upload_id
from ._references import Reference

if TYPE_CHECKING:
    from ._context import SectionLocator
    from os import PathLike as _PathLike

    from pathlib import Path

    from ..client import NomadClient
    from ._admin import Datasets
    from ._deployment import Deployment
    from ._schema_arg import SchemaCheck
    from ._schema_input import SchemaInput
    from ._archive import Section, SectionList
    from ._query import EntryQuery
    from ._navigation import ReferenceTo, SectionContext
    from ._workflow import LinkView

_ModelT = TypeVar("_ModelT", bound=MSection)
_TargetT = TypeVar("_TargetT")
_BoundT = TypeVar("_BoundT", bound="_Bound")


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
        from ._schemas import SchemaRegistry

        data = object.__new__(cls)
        data._client = client
        data._objects: WeakValueDictionary[tuple[str, str], _Bound] = WeakValueDictionary()
        data._lock = RLock()
        data._warned: set[str] = set()
        data._schemas = SchemaRegistry(data)
        data._origins = WeakKeyDictionary()      # classes stored with project.schemas.create on this client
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
            with self._lock:
                if self._deployment is None:
                    self._deployment = Deployment._make(self)
        return self._deployment

    @property
    def plugins(self) -> Any:
        """The plugins installed here: ``plugins.zeiss_lab`` (a scope for ``schema=``), ``plugins.zeiss_lab.ZeissSample``."""
        from ._namespaces import Plugins

        return Plugins(self)

    @property
    def custom_schemas(self) -> Any:
        """Classes cached with ``nomad-api schema generate --cache`` for this deployment: ``custom_schemas.LabS``.

        A short name must be unique; otherwise ``custom_schemas.<module>.LabS`` or
        ``custom_schemas["entry_id:<schema entry>.LabS"]``. ``list()``, ``find(...)``, ``describe()``.
        """
        from ._namespaces import CustomSchemas

        return CustomSchemas(self)

    def check_schema(self, cls: type, source: SchemaInput | None = None) -> SchemaCheck:
        """Compare your class with a stored schema field by field: ``.ok`` and ``.differences`` (never raises for a mismatch).

        ``source`` is anything ``schema=`` accepts (a definition ID, an entry, a package, a reference,
        ``entry_id:<schema entry>.<Name>``, a class); omitted, the class's recorded origin or, for a
        plugin class, the deployment's definition.
        """
        from ._schema_arg import check_schema

        return check_schema(self, cls, source)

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
    @overload
    def resolve(self, reference: ReferenceTo[_TargetT]) -> _TargetT: ...

    @overload
    def resolve(self, reference: LinkView[_TargetT]) -> _TargetT: ...

    @overload
    def resolve(self, reference: str | Reference | SectionLocator) -> Project | Entry | Section | SectionList | Any: ...

    def resolve(self, reference: object) -> Project | Entry | Section | SectionList | Any:
        """Return the object a reference names.

        ``nomad:/uploads/UP1`` gives a project, ``…/archive/E1`` an entry, and
        ``…/archive/E1#/run/0/system/1`` that section of the entry's archive.
        """
        from ._context import SectionLocator
        from ._workflow import LinkView

        if isinstance(reference, MProxy):
            return reference.m_proxy_resolve()
        if isinstance(reference, LinkView):
            return reference.resolve()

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

    def context(self, value: _ModelT) -> SectionContext[_ModelT]:
        """Return friendly path, parent, ownership, and relationship context."""
        from ._navigation import SectionContext

        return SectionContext(self, value)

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

    def schema_package(self, source: Any, *, path: str | None = None) -> Any:
        """The schema package of a project's schema file, from any starting point.

        ``source`` is a definition ID, a reference (``../uploads/<id>/raw/<file>#/definitions/…``),
        a schema file (``RawFile``), an ``Entry`` (the schema file's own entry, or one whose data
        uses the schema), a class from a generated module, a ``SchemaPackage``, or a ``Project``
        (or project ID) with ``path=``. Every way gives the same ``SchemaPackage``.
        """
        from ._packages import schema_package

        return schema_package(self, source, path=path)

    def refresh(self) -> Data:
        """Forget what this client read about the deployment and schemas; the next use reads again.

        Covers ``deployment`` (``/info``), the classes read from projects' schema files,
        every ``Schema`` and ``SchemaPackage``, and the once-per-session warnings.
        Projects, entries, and datasets keep their data; they have ``refresh()`` of their
        own, so unsaved changes to entries are never discarded here.
        """
        from ._packages import Schema, SchemaPackage

        with self._lock:
            if self._deployment is not None:
                self._deployment._forget()
            self._schemas.forget()
            for obj in list(self._objects.values()):
                if isinstance(obj, (Schema, SchemaPackage)):
                    obj.refresh()
            self._warned.clear()
        return self

    def _intern(self, key: tuple[str, str], factory: Callable[[], _BoundT]) -> _BoundT:
        """The client's one object for ``key``, made by ``factory`` the first time (thread-safe)."""
        found = self._objects.get(key)
        if found is not None:
            return found  # type: ignore[return-value]
        with self._lock:
            found = self._objects.get(key)
            if found is None:
                found = factory()
                self._objects[key] = found
            return found  # type: ignore[return-value]

    def _project(self, upload_id: str, snapshot: Upload | None = None) -> Project:
        project = self._intern(("project", upload_id), lambda: Project._make(self, upload_id))
        if snapshot is not None:
            project._snapshot = snapshot
        return project  # type: ignore[return-value]

    def _entry(self, entry_id: str) -> Entry:
        return self._intern(("entry", entry_id), lambda: Entry._make(self, entry_id))



NomadData = Data   # the earlier name of Data


# Imported last: these modules import this one.
from ._entry import Entry  # noqa: E402
from ._project import Project  # noqa: E402
