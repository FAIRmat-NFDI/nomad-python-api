# Entries

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.entries`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`export_entries_metadata`](#nomad_python_api.api.entries.export_entries_metadata) | `GET /entries/export` | `int` | `entries:read` |
| [`get_entries_archive_download`](#nomad_python_api.api.entries.get_entries_archive_download) | `GET /entries/archive/download` | `int` | `entries:read` |
| [`get_entries_archive_query`](#nomad_python_api.api.entries.get_entries_archive_query) | `GET /entries/archive` | `EntriesArchiveResponse` | `entries:read` |
| [`get_entries_metadata`](#nomad_python_api.api.entries.get_entries_metadata) | `GET /entries` | `MetadataResponse` | `entries:read` |
| [`get_entries_raw`](#nomad_python_api.api.entries.get_entries_raw) | `GET /entries/raw` | `int` | `entries:read` |
| [`get_entries_rawdir`](#nomad_python_api.api.entries.get_entries_rawdir) | `GET /entries/rawdir` | `EntriesRawDirResponse` | `entries:read` |
| [`get_entry_archive`](#nomad_python_api.api.entries.get_entry_archive) | `GET /entries/{entry_id}/archive` | `EntryArchiveResponse` | `entries:read` |
| [`get_entry_archive_download`](#nomad_python_api.api.entries.get_entry_archive_download) | `GET /entries/{entry_id}/archive/download` | `Any` | `entries:read` |
| [`get_entry_metadata`](#nomad_python_api.api.entries.get_entry_metadata) | `GET /entries/{entry_id}` | `EntryMetadataResponse` | `entries:read` |
| [`get_entry_raw`](#nomad_python_api.api.entries.get_entry_raw) | `GET /entries/{entry_id}/raw` | `int` | `entries:read` |
| [`get_entry_raw_file`](#nomad_python_api.api.entries.get_entry_raw_file) | `GET /entries/{entry_id}/raw/{path}` | `int` | `entries:read` |
| [`get_entry_rawdir`](#nomad_python_api.api.entries.get_entry_rawdir) | `GET /entries/{entry_id}/rawdir` | `EntryRawDirResponse` | `entries:read` |
| [`post_entries_archive_download_query`](#nomad_python_api.api.entries.post_entries_archive_download_query) | `POST /entries/archive/download/query` | `int` | `entries:read` |
| [`post_entries_archive_query`](#nomad_python_api.api.entries.post_entries_archive_query) | `POST /entries/archive/query` | `EntriesArchiveResponse` | `entries:read` |
| [`post_entries_edit`](#nomad_python_api.api.entries.post_entries_edit) | `POST /entries/edit` | `MetadataEditRequest` | `entries:write`, login |
| [`post_entries_metadata_query`](#nomad_python_api.api.entries.post_entries_metadata_query) | `POST /entries/query` | `MetadataResponse` | `entries:read` |
| [`post_entries_raw_query`](#nomad_python_api.api.entries.post_entries_raw_query) | `POST /entries/raw/query` | `int` | `entries:read` |
| [`post_entries_rawdir_query`](#nomad_python_api.api.entries.post_entries_rawdir_query) | `POST /entries/rawdir/query` | `EntriesRawDirResponse` | `entries:read` |
| [`post_entry_archive_query`](#nomad_python_api.api.entries.post_entry_archive_query) | `POST /entries/{entry_id}/archive/query` | `EntryArchiveResponse` | `entries:read` |
| [`post_entry_edit`](#nomad_python_api.api.entries.post_entry_edit) | `POST /entries/{entry_id}/edit` | `EntryEditResponse` | `entries:write` |
| [`post_entry_metadata_edit`](#nomad_python_api.api.entries.post_entry_metadata_edit) | `POST /entries/edit_v0` | `EntryMetadataEditResponse` | `entries:write` |

::: nomad_python_api.api.entries.export_entries_metadata
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entries_archive_download
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entries_archive_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entries_metadata
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entries_raw
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entries_rawdir
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_archive
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_archive_download
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_metadata
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_raw
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_raw_file
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.get_entry_rawdir
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_archive_download_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_archive_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_edit
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_metadata_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_raw_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entries_rawdir_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entry_archive_query
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entry_edit
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.entries.post_entry_metadata_edit
    options:
      members: [sync, sync_detailed]
