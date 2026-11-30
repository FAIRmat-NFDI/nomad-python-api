"""Safe local file writes for downloads."""

import os
import tempfile
from collections.abc import Callable
from contextlib import suppress
from os import PathLike
from pathlib import Path
from typing import TypeVar

_T = TypeVar("_T")


def write_file(
    destination: str | PathLike[str],
    writer: Callable[[Callable[[bytes], object]], _T],
    *,
    replace_existing: bool,
) -> tuple[Path, _T]:
    """Write a download atomically and return the final path and the writer's result.

    The data goes to a temporary file in the destination folder and is moved into
    place only after ``writer`` finishes. An existing file is kept unless
    ``replace_existing`` is true. Partial files are always removed on failure.
    """
    path = Path(destination)
    if path.is_dir():
        raise IsADirectoryError(f"{path} is a folder. Choose a file path for the download.")
    if not replace_existing and path.exists():
        raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.")
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".part")
    try:
        with os.fdopen(handle, "wb") as file:
            result = writer(file.write)
        if replace_existing:
            os.replace(temporary, path)
        else:
            _move_without_replacing(temporary, path)
    except BaseException:
        with suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
    return path, result


def _move_without_replacing(temporary: str, path: Path) -> None:
    try:
        os.link(temporary, path)          # atomic: fails if the target appeared meanwhile
    except FileExistsError:
        raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.") from None
    except OSError:
        try:
            reservation = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.") from None
        os.close(reservation)
        try:
            os.replace(temporary, path)
        except BaseException:
            with suppress(FileNotFoundError):
                os.unlink(path)
            raise
        return
    os.unlink(temporary)
