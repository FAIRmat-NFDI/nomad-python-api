"""Types shared by the client and the operations.

``UploadFiles`` is what multipart uploads take; ``Response`` and the ``Caller`` protocol follow
with the operations.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import IO

__all__ = ["UploadFiles"]

UploadFiles = Sequence[tuple[str, tuple[str, IO[bytes], str]]]
"""Multipart uploads: ``(field, (filename, file, content type))`` pairs; files are streamed."""
