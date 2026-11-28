"""Administration through objects: project members, datasets, and bundles."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from os import PathLike
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ._objects import _Bound

if TYPE_CHECKING:
    from .._describe import Description
    from ..datasets._models import Dataset as DatasetRecord
    from ..identity._user import User
    from .._client import NomadClient
    from ._objects import Data, Entry, Project
    from ._query import EntryQuery

ROLES = ("coauthor", "reviewer")


# ── members ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Members:
    """A project's members by role, as user and group IDs.

    ``main_author`` owns the project (change it with ``transfer_ownership``);
    coauthors can edit, reviewers can read. ``writers`` and ``viewers`` are the
    resulting access lists NOMAD computes.
    """

    main_author: str | None
    coauthors: tuple[str, ...]
    reviewers: tuple[str, ...]
    coauthor_groups: tuple[str, ...]
    reviewer_groups: tuple[str, ...]
    writers: tuple[str, ...]
    viewers: tuple[str, ...]

    def role_of(self, member: object) -> str | None:
        """``"main_author"``, ``"coauthor"``, ``"reviewer"``, or ``None`` for a user or group."""
        kind, member_id = member_ref(member)
        if kind == "user" and member_id == self.main_author:
            return "main_author"
        if member_id in (self.coauthors if kind == "user" else self.coauthor_groups):
            return "coauthor"
        if member_id in (self.reviewers if kind == "user" else self.reviewer_groups):
            return "reviewer"
        return None


def members_of(project: Project) -> Members:
    s = project.metadata
    return Members(s.main_author, tuple(s.coauthors), tuple(s.reviewers), tuple(s.coauthor_groups),
                   tuple(s.reviewer_groups), tuple(s.writers), tuple(s.viewers))


def member_ref(member: object) -> tuple[str, str]:
    """``("user", id)`` or ``("group", id)`` for a User, Account, Group, ID, or mapping."""
    from ..identity._account import Account
    from ..identity._group_models import Group
    from ..identity._user import User

    if isinstance(member, Group):
        return "group", member.group_id
    if isinstance(member, (User, Account)):
        return "user", member.user_id
    if isinstance(member, Mapping):
        if member.get("group_id"):
            return "group", str(member["group_id"])
        if member.get("user_id"):
            return "user", str(member["user_id"])
    if isinstance(member, str) and member.strip():
        return "user", member
    raise TypeError("Pass a User, Account, Group, a user ID, or {'user_id': …} / {'group_id': …}. "
                    "Find users with client.identity.users.get_by_username().")


def change_members(project: Project, members: Iterable[object], role: str | None, action: str) -> Project:
    if role is not None and role not in ROLES:
        raise ValueError(f"role must be one of {', '.join(ROLES)}; the main author changes with transfer_ownership().")
    roles = ROLES if role is None else (role,)
    metadata: dict[str, Any] = {}
    for member in members:
        kind, member_id = member_ref(member)
        if action == "add" and kind == "user" and member_id == project.metadata.main_author:
            raise ValueError(f"{member_id} is the main author of {project.id} already.")
        for each in roles:
            field = f"{each}s" if kind == "user" else f"{each}_groups"
            metadata.setdefault(field, {action: []})[action].append(member_id)
    if not metadata:
        raise ValueError("Name at least one member.")
    project._snapshot = project._data._client.uploads.edit(project.id, metadata=metadata)
    return project


# ── datasets ───────────────────────────────────────────────────────────────────
class Dataset(_Bound):
    """A named collection of entries that can get a DOI (REST record: ``dataset.record``)."""

    __slots__ = ("id", "_record")

    def __new__(cls, dataset: object, /, *, client: NomadClient | None = None) -> Dataset:
        """The dataset with this ID: ``Dataset("DS1", client=client)`` is ``client.data.datasets["DS1"]``."""
        from ._objects import _data_for

        return _data_for(client, dataset, "Dataset").datasets[dataset]

    @classmethod
    def _make(cls, data: Data, dataset_id: str, record: DatasetRecord | None = None) -> Dataset:
        dataset = object.__new__(cls)
        dataset._data, dataset.id, dataset._record = data, dataset_id, record
        return dataset

    @classmethod
    def create(cls, *, client: NomadClient, name: str, entries: Iterable[object] = (),
               query: object = None) -> Dataset:
        """A new dataset; the same as ``client.data.datasets.create(...)``."""
        return client.data.datasets.create(name, entries=entries, query=query)

    @property
    def record(self) -> DatasetRecord:
        """The dataset's REST record; reads once, ``refresh()`` reads again."""
        if self._record is None:
            self._record = self._data._client.datasets.get(self.id)
        return self._record

    @property
    def dataset_id(self) -> str:
        return self.id

    @property
    def name(self) -> str | None:
        return self.record.dataset_name

    @property
    def doi(self) -> str | None:
        return self.record.doi

    @property
    def entries(self) -> EntryQuery:
        """The dataset's entries, as a query (``filter``, ``to_table``, ``count``, …)."""
        from ._query import Condition

        return self._data.entries.filter(Condition({"datasets.dataset_id": self.id}))

    @property
    def projects(self) -> list[Project]:
        """The projects the dataset's entries come from (one aggregation request)."""
        return self.entries.projects()

    def add_entries(self, *entries: object, query: object = None) -> Dataset:
        """Add entries (``Entry`` objects, IDs, references) or every entry of a query (``entries:write``)."""
        return self._edit("add", entries, query)

    def remove_entries(self, *entries: object, query: object = None) -> Dataset:
        return self._edit("remove", entries, query)

    def _edit(self, action: str, entries: tuple[object, ...], query: object) -> Dataset:
        from ._query import Condition, EntryQuery

        if bool(entries) == (query is not None):
            raise ValueError("Pass entries, or query=, but not both.")
        metadata = {"datasets": {action: [self.id]}}
        operations = self._data._client.entries
        if entries:
            operations.edit(metadata=metadata, entries=list(entries))
        elif isinstance(query, EntryQuery):
            operations.edit(metadata=metadata, owner=query._owner, query=query.query)
        else:
            body = query.query if isinstance(query, Condition) else dict(query)  # type: ignore[call-overload]
            operations.edit(metadata=metadata, owner="visible", query=body)
        self._record = None
        return self

    def assign_doi(self, *, confirm: bool = False) -> Dataset:
        """Register a DOI at DataCite (``datasets:assign_doi``). Needs ``confirm=True``: a DOI is permanent."""
        if confirm is not True:
            raise ValueError(f"A DOI for {self.id} is permanent and public, and the dataset cannot be deleted "
                             "afterwards. Pass confirm=True.")
        self._record = self._data._client.datasets.assign_doi(self.id)
        return self

    def delete(self, *, confirm: bool = False) -> None:
        """Delete the dataset, not its entries (``datasets:delete``). Needs ``confirm=True``."""
        if confirm is not True:
            raise ValueError(f"Deleting {self.id} cannot be undone. Pass confirm=True.")
        self._record = self._data._client.datasets.delete(self.id)

    def refresh(self) -> Dataset:
        self._record = self._data._client.datasets.get(self.id)
        return self

    def describe(self) -> Description:
        """Name, DOI, owner, size, and the projects the entries come from (up to three requests)."""
        from .._describe import Description, Row, preview

        record = self.record
        facts = [("name", record.dataset_name or ""), ("DOI", record.doi or "none"),
                 ("type", record.dataset_type or ""), ("owner", record.user_id or "")]
        if record.dataset_create_time:
            facts.append(("created", preview(record.dataset_create_time)))
        entries = self.entries
        facts.append(("entries", str(entries.count())))
        rows = tuple(Row(project.id) for project in entries.projects())
        return Description(self.id, "dataset", facts=tuple(fact for fact in facts if fact[1]),
                           groups=(("Projects", rows),) if rows else ())

    def __repr__(self) -> str:
        if self._record is None:
            return f"<Dataset {self.id}>"
        doi = f" · DOI {self._record.doi}" if self._record.doi else ""
        return f"<Dataset {self._record.dataset_name!r} {self.id}{doi}>"


class Datasets:
    """``client.data.datasets``: create datasets, and list or find yours."""

    def __init__(self, _data: Data | None = None, /, *, client: NomadClient | None = None) -> None:
        """``Datasets(client=client)`` is ``client.data.datasets``."""
        if _data is None:
            from ._objects import _data_for

            _data = _data_for(client, None, "Datasets")
        self._data = _data

    def create(self, name: str, *, entries: Iterable[object] = (), query: object = None) -> Dataset:
        """A new dataset with these entries, or with the entries of a query (``datasets:write``)."""
        from ._query import Condition, EntryQuery

        selected = list(entries)
        if isinstance(query, EntryQuery):
            query = query.query
        elif isinstance(query, Condition):
            query = query.query
        record = self._data._client.datasets.create(dataset_name=name, entries=selected or None, query=query)
        return self._dataset(record.dataset_id, record)

    def __getitem__(self, dataset: object) -> Dataset:
        from ..datasets._operations import dataset_id

        return self._dataset(dataset_id(getattr(dataset, "id", dataset) if isinstance(dataset, Dataset) else dataset))

    def find(self, **filters: object) -> Iterator[Dataset]:
        """Datasets matching NOMAD's dataset filters (``dataset_name``, ``prefix``, ``doi``, ``user_id``, …)."""
        for record in self._data._client.datasets.list(**filters):
            yield self._dataset(record.dataset_id, record)

    def __iter__(self) -> Iterator[Dataset]:
        """Your datasets."""
        me = self._data._client.identity.me().user_id
        return self.find(user_id=me)

    def _dataset(self, dataset_id: str, record: DatasetRecord | None = None) -> Dataset:
        dataset = self._data._objects.get(("dataset", dataset_id))
        if dataset is None:
            dataset = Dataset._make(self._data, dataset_id)
            self._data._objects[("dataset", dataset_id)] = dataset
        if record is not None:
            dataset._record = record
        return dataset  # type: ignore[return-value]

    def __repr__(self) -> str:
        return "<Datasets>"


def datasets_of(entry: Entry) -> list[Dataset]:
    values = entry.metadata["datasets"] if "datasets" in entry.metadata else []
    ids = [v.get("dataset_id") if isinstance(v, Mapping) else v for v in values or []]
    return [entry._data.datasets[dataset_id] for dataset_id in ids if dataset_id]


# ── bundles ────────────────────────────────────────────────────────────────────
def download_bundle(project: Project, *, destination: str | PathLike[str], include_raw_files: bool | None = None,
                    include_archive_files: bool | None = None, include_datasets: bool | None = None,
                    include_schemas: bool | None = None, replace_existing: bool = False) -> Path:
    return project._data._client.uploads.download_bundle(
        project.id, destination=destination, include_raw_files=include_raw_files,
        include_archive_files=include_archive_files, include_datasets=include_datasets,
        include_schemas=include_schemas, replace_existing=replace_existing)


def import_bundle(data: Data, *, file: str | PathLike[str], embargo_months: int = 0, wait: bool = True,
                  timeout: float = 600) -> Project:
    snapshot = data._client.uploads.import_bundle(file=file, embargo_length=embargo_months)
    project = data._project(snapshot.upload_id, snapshot)
    return project.wait_until_processed(timeout=timeout) if wait else project


def member_users(project: Project) -> dict[str, list[User]]:
    """The members' user records by role (one directory lookup per user)."""
    members = project.members
    ids = {"main_author": [members.main_author] if members.main_author else [],
           "coauthor": list(members.coauthors), "reviewer": list(members.reviewers)}
    wanted = sorted({i for values in ids.values() for i in values})
    users = {u.user_id: u for u in project._data._client.identity.users.get_many(
        [{"user_id": i} for i in wanted])} if wanted else {}
    return {role: [users[i] for i in values if i in users] for role, values in ids.items()}
