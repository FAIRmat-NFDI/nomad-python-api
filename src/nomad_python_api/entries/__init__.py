"""REST-aligned entry, metadata, and archive operations (``client.entries``)."""

from ._models import (
    EntryArchive, EntryArchivePage, EntryEditResult, EntryMetadataResult, EntryQueryPage, EntryRawFile,
    EntryRawFiles, EntryRawFilesPage,
)
from ._operations import EntryOperations

__all__ = [
    "EntryArchive", "EntryArchivePage", "EntryEditResult", "EntryMetadataResult", "EntryOperations",
    "EntryQueryPage", "EntryRawFile", "EntryRawFiles", "EntryRawFilesPage",
]
