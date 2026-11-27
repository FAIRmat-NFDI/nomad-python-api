"""Upload-relative file paths and checks for archives that NOMAD will extract."""

import stat
import tarfile
import zipfile
from collections.abc import Sequence
from pathlib import Path

_MAX_MEMBERS = 200_000
_TAR_SUFFIXES = (".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz2", ".tar.xz", ".txz")


def upload_path(value: str | Sequence[str], *, allow_root: bool = False) -> str:
    """Return a normalised upload-relative path such as ``relax/OUTCAR``.

    Accepts ``"relax/OUTCAR"``, ``"/relax//OUTCAR/"``, or ``("relax", "OUTCAR")``.
    Rejects ``.`` and ``..`` segments, backslashes, and control characters, so a
    path can never leave the upload.
    """
    if isinstance(value, str):
        segments = value.split("/")
    elif isinstance(value, Sequence) and all(isinstance(part, str) and "/" not in part for part in value):
        segments = list(value)
    else:
        raise TypeError("Use a path string like 'relax/OUTCAR' or a tuple of names like ('relax', 'OUTCAR').")
    parts = [part for part in segments if part]
    for part in parts:
        if part in (".", "..") or "\\" in part or not part.isprintable():
            raise ValueError(f"Unsafe upload path segment {part!r}: use '/' between plain names.")
    if not parts and not allow_root:
        raise ValueError("Name a file or folder inside the upload.")
    return "/".join(parts)


def _unsafe(name: str) -> bool:
    parts = name.replace("\\", "/").split("/")
    return name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":") or ".." in parts


def check_archive(path: Path) -> None:
    """Refuse zip or tar files whose members could escape their folder when extracted."""
    name = path.name.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            if len(members) > _MAX_MEMBERS:
                raise ValueError(f"{path.name} has more than {_MAX_MEMBERS} members.")
            for info in members:
                if _unsafe(info.filename) or stat.S_ISLNK(info.external_attr >> 16):
                    raise ValueError(f"{path.name} contains an unsafe member {info.filename!r}.")
    elif name.endswith(_TAR_SUFFIXES):
        with tarfile.open(path) as archive:
            for count, member in enumerate(archive, 1):
                if count > _MAX_MEMBERS:
                    raise ValueError(f"{path.name} has more than {_MAX_MEMBERS} members.")
                if _unsafe(member.name) or not (member.isfile() or member.isdir()):
                    raise ValueError(f"{path.name} contains an unsafe or special member {member.name!r}.")
