"""A project's raw files as a tree of folders and files, like the NOMAD file browser."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from os import PathLike
from pathlib import Path
from typing import TYPE_CHECKING

from .._core.values import upload_path
from ..raw._models import RawDirElement, RawFileInfo
from ._data import _Bound

if TYPE_CHECKING:
    from ._entry import Entry
    from ._project import Project

PathKey = str | tuple[str, ...]


class _Node(_Bound):
    __slots__ = ("_project", "path")

    def __init__(self, project: Project, path: str) -> None:
        self._data, self._project, self.path = project._data, project, path

    @property
    def project(self) -> Project:
        return self._project

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]

    @property
    def parent(self) -> RawDir | None:
        """The folder that contains this one; ``None`` for the project's top folder."""
        if not self.path:
            return None
        return RawDir(self._project, self.path.rpartition("/")[0])

    @property
    def _raw(self):
        return self._data._client.raw

    def _after_write(self, snapshot, *, wait: bool, timeout: float) -> None:
        self._project._snapshot = snapshot
        if wait:
            self._project.wait_until_processed(timeout=timeout)

    def __eq__(self, other: object) -> bool:
        return (type(other) is type(self) and other._project is self._project  # type: ignore[attr-defined]
                and other.path == self.path)  # type: ignore[attr-defined]

    def __hash__(self) -> int:
        return hash((type(self), self._project.id, self.path))


class RawDir(_Node):
    """A folder in a project. Index it with a path, iterate it, or change its content.

    ``folder["a/b"]``, ``folder["a"]["b"]``, ``folder["a", "b"]`` and
    ``folder / "a" / "b"`` all name the same file or folder. Indexing checks with
    NOMAD that the path exists, unless this folder's listing is already known.
    """

    __slots__ = ("_children",)

    def __init__(self, project: Project, path: str = "",
                 children: Sequence[RawDirElement] | None = None) -> None:
        super().__init__(project, path)
        self._children: dict[str, RawDirElement] | None = (
            None if children is None else {child.name: child for child in children})

    # ── navigation ──────────────────────────────────────────────────────────
    def __getitem__(self, key: PathKey) -> RawFile | RawDir:
        path = self._join(key)
        relative = path[len(self.path):].lstrip("/")
        if "/" not in relative and self._children is not None and relative in self._children:
            return self._child(self._children[relative])
        response = self._raw.get_rawdir(self._project.id, path, include_entry_info=True)
        if response.is_file:
            return RawFile(self._project, path, response.file_metadata)
        complete = response.next_cursor is None
        return RawDir(self._project, path, response.data if complete else None)

    def __truediv__(self, key: PathKey) -> RawFile | RawDir:
        return self[key]

    def __iter__(self) -> Iterator[RawFile | RawDir]:
        """The folder's files and subfolders, read from NOMAD page by page."""
        children = {}
        for element in self._raw.list_dir(self._project.id, self.path, include_entry_info=True):
            children[element.name] = element
            yield self._child(element)
        self._children = children

    def __contains__(self, name: str) -> bool:
        if self._children is None:
            for _ in self:
                pass
        return name in self._children  # type: ignore[operator]

    def files(self) -> list[RawFile]:
        """The files directly in this folder."""
        return [node for node in self if isinstance(node, RawFile)]

    def folders(self) -> list[RawDir]:
        """The folders directly in this folder."""
        return [node for node in self if isinstance(node, RawDir)]

    def all_files(self) -> Iterator[RawFile]:
        """Every file in this folder and its subfolders, depth first."""
        for node in self:
            if isinstance(node, RawFile):
                yield node
            else:
                yield from node.all_files()

    def refresh(self) -> RawDir:
        """Forget the known listing; the next use reads it again."""
        self._children = None
        return self

    # ── transfers ───────────────────────────────────────────────────────────
    def download_folder(self, *, destination: str | PathLike[str], replace_existing: bool = False,
                        glob_pattern: str | None = None, max_bytes: int | None = None) -> Path:
        """Download this folder as one zip file to ``destination``.

        The project's top folder can be downloaded only once the project is
        published; download its subfolders before that.
        """
        if not self.path:
            if glob_pattern is not None:
                raise ValueError("glob_pattern applies to subfolders; the whole project is one stored zip.")
            if not self._project.metadata.published:
                raise ValueError("NOMAD offers the whole project as one zip only after publishing. "
                                 "Download its folders one by one instead.")
            return self._raw.download_upload(self._project.id, destination=destination,
                                             replace_existing=replace_existing, max_bytes=max_bytes)
        return self._raw.download(self._project.id, self.path, destination=destination, compress=True,
                                  glob_pattern=glob_pattern, replace_existing=replace_existing,
                                  max_bytes=max_bytes)

    def upload_files(self, *, files: Sequence[str | PathLike[str]], replace_existing: bool = True,
                     extract_archives: bool = True, process: bool = True, wait: bool = True,
                     timeout: float = 600) -> RawDir:
        """Add local files to this folder. NOMAD extracts zip and tar files unless told not to.

        With ``process`` (default) NOMAD processes the project afterwards; ``wait``
        waits for that. Returns this folder.
        """
        snapshot = self._raw.upload_files(self._project.id, files=files, path=self.path,
                                          overwrite_if_exists=replace_existing,
                                          auto_decompress=extract_archives, trigger_processing=process)
        self._children = None
        self._after_write(snapshot, wait=wait and process, timeout=timeout)
        return self

    def create_folder(self, name: PathKey) -> RawDir:
        """Create a folder (with any missing parents) inside this one and return it."""
        path = self._join(name)
        self._project._snapshot = self._raw.create_dir(self._project.id, path)
        self._children = None
        return RawDir(self._project, path, ())

    def delete_folder(self, *, confirm: bool = False, process: bool = True, wait: bool = True,
                      timeout: float = 600) -> None:
        """Delete this folder and everything in it. Needs ``confirm=True``; cannot be undone."""
        if confirm is not True:
            target = "every file in the project" if not self.path else f"the folder {self.path!r}"
            raise ValueError(f"Deleting {target} cannot be undone. Pass confirm=True.")
        snapshot = self._raw.delete(self._project.id, self.path, trigger_processing=process,
                                    delete_everything=not self.path)
        self._children = None
        self._after_write(snapshot, wait=wait and process, timeout=timeout)

    # ── internals ───────────────────────────────────────────────────────────
    def _join(self, key: PathKey) -> str:
        if not isinstance(key, (str, tuple)):
            raise TypeError("Use a path string like 'relax/INCAR' or names like ('relax', 'INCAR').")
        relative = upload_path(key)
        return f"{self.path}/{relative}" if self.path else relative

    def _child(self, element: RawDirElement) -> RawFile | RawDir:
        path = f"{self.path}/{element.name}" if self.path else element.name
        return RawFile(self._project, path, element) if element.is_file else RawDir(self._project, path)

    def __repr__(self) -> str:
        return f"<RawDir {self._project.id}:{self.path}/>"


class RawFile(_Node):
    """One file in a project: read it, download it, or open the entry parsed from it."""

    __slots__ = ("_info",)

    def __init__(self, project: Project, path: str, info: RawFileInfo | None = None) -> None:
        super().__init__(project, path)
        self._info = info

    @property
    def size(self) -> int | None:
        """Size in bytes, as listed by NOMAD."""
        return self._info.size if self._info else None

    @property
    def entry(self) -> Entry | None:
        """The entry NOMAD parsed from this file, or ``None`` if it is not a mainfile."""
        if self._info is None or self._info.entry_id is None:
            return None
        entry = self._data.entry(self._info.entry_id)
        entry._upload_id = self._project.id
        return entry

    def read_bytes(self, *, offset: int | None = None, length: int | None = None,
                   max_bytes: int = 16 * 1024 * 1024) -> bytes:
        """The file's content (or ``length`` bytes from ``offset``), up to ``max_bytes`` in memory."""
        return self._raw.read_bytes(self._project.id, self.path, offset=offset, length=length,
                                    max_bytes=max_bytes)

    def read_text(self, *, encoding: str = "utf-8", errors: str = "strict",
                  max_bytes: int = 16 * 1024 * 1024) -> str:
        """The file's content decoded as text."""
        return self.read_bytes(max_bytes=max_bytes).decode(encoding, errors)

    def download_file(self, *, destination: str | PathLike[str], replace_existing: bool = False,
                      max_bytes: int | None = None) -> Path:
        """Stream the file to ``destination``; an existing file is kept unless ``replace_existing``."""
        return self._raw.download(self._project.id, self.path, destination=destination,
                                  replace_existing=replace_existing, max_bytes=max_bytes)

    def delete_file(self, *, confirm: bool = False, process: bool = True, wait: bool = True,
                    timeout: float = 600) -> None:
        """Delete this file. Needs ``confirm=True``; cannot be undone."""
        if confirm is not True:
            raise ValueError(f"Deleting {self.path!r} cannot be undone. Pass confirm=True.")
        snapshot = self._raw.delete(self._project.id, self.path, trigger_processing=process)
        self._after_write(snapshot, wait=wait and process, timeout=timeout)

    def __repr__(self) -> str:
        size = f" {self.size} B" if self.size is not None else ""
        return f"<RawFile {self._project.id}:{self.path}{size}>"
