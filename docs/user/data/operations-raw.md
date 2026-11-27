# Raw-file operations (advanced)

`client.raw` mirrors NOMAD's raw-file REST operations **one to one**. Raw files are your
original files inside an upload, kept unchanged. NOMAD parses some of them into entries;
the rest stay as plain files.

The examples use the silicon example from [Upload operations](operations-uploads.md#example-data):

```text
relax/
├── INCAR        153 B
├── KPOINTS       48 B
├── POSCAR       135 B
└── vasprun.xml  514 B   ← mainfile: becomes an entry
```

## Paths inside an upload

Every operation takes a path **inside the upload**. Two forms are equivalent:

=== "Path string"

    ```python
    client.raw.get_rawdir("UP1", "relax/POSCAR")
    ```

=== "Tuple of names"

    ```python
    client.raw.get_rawdir("UP1", ("relax", "POSCAR"))
    ```

```python
--8<-- "tests/snippets/data/test_raw_operations.py:raw_path_forms"
```

**Expected output:** `True 135`

The SDK normalises paths: `"/relax//POSCAR/"` becomes `relax/POSCAR`. It refuses `.`
and `..` segments, backslashes, and control characters, so a path cannot leave the
upload. In the request URL, each name is encoded and `/` stays literal, as NOMAD's
`{path}` routes expect.

## Browse a folder and read a file

**Prerequisites:** `NOMAD_PAT` set to a PAT with `uploads:read`.

```python
--8<-- "tests/snippets/data/test_raw_operations.py:raw_browse"
```

**Expected output:**

```text
INCAR        file    153 B  entry=None
KPOINTS      file     48 B  entry=None
POSCAR       file    135 B  entry=None
vasprun.xml  file    514 B  entry=E_relax
SYSTEM = Si bulk, PBE relaxatio
```

- `list_dir` iterates all pages of a folder lazily. `include_entry_info=True` asks NOMAD
  which files became entries (`entry_id`, `parser_name`).
- `get_rawdir` returns one response: `file_metadata` for a file, or `directory_metadata`
  with one page of children for a folder.
- `read_bytes` keeps the data in memory, capped at 16 MiB by default (`max_bytes`). Use
  `offset` and `length` to read a part of a large file.

## Download

```python
--8<-- "tests/snippets/data/test_raw_operations.py:raw_download"
```

**Expected output:**

```text
out/POSCAR Si2 diamond
out/POSCAR exists. Pass replace_existing=True to replace it.
```

How downloads behave:

1. The data streams in 64 KiB chunks, so memory stays small for large files.
2. It is written to a temporary `.part` file next to the destination and renamed only when
   the transfer completes. An interrupted download leaves no partial file behind.
3. An existing file is never replaced unless you pass `replace_existing=True`. The check
   happens before any request.
4. `max_bytes` and `overall_timeout` cap the size and duration of a transfer.

For a **folder**, pass `compress=True`; NOMAD sends a zip. Filter its contents with
`glob_pattern`, `re_pattern`, or `include_files`. `download_upload` fetches the stored zip
of a **published** upload's raw files.

## Create folders, upload files, delete files

**Prerequisites:** a PAT with `uploads:write`, and an unpublished upload.

```python
--8<-- "tests/snippets/data/test_raw_operations.py:raw_change"
```

**Expected output:**

```text
processing: PENDING
unsafe.zip contains an unsafe member '../outside.txt'.
```

- `upload_files(..., path="notes")` streams files into the folder `notes`.
- **Zip and tar files are extracted and merged** by NOMAD when `auto_decompress=True`
  (the default). Files with the same path are overwritten unless
  `overwrite_if_exists=False`. Before sending, the SDK refuses archives with absolute paths,
  `..` segments, links, or special files.
- Adding or deleting files **reprocesses the upload** unless `trigger_processing=False`.
  Wait with `client.uploads.wait(upload).result(...)`.
- `delete("UP1", "")` would delete **every** file. The SDK requires
  `delete_everything=True` for that.

## Operations reference

| SDK method | REST route | Scopes | Returns |
| --- | --- | --- | --- |
| `get_rawdir(upload, path="", *, include_entry_info=False, page_size=None, page_after_value=None)` | `GET /uploads/{upload_id}/rawdir/{path}` | `uploads:read` | `RawDirResponse` |
| `list_dir(upload, path="", *, include_entry_info=False, limit=None, page_size=None)` | `GET /uploads/{upload_id}/rawdir/{path}` (all pages) | `uploads:read` | Lazy `PagedList[RawDirElement]` |
| `read_bytes(upload, path, *, offset=None, length=None, decompress=None, max_bytes=16 MiB, overall_timeout=None)` | `GET /uploads/{upload_id}/raw/{path}` | `uploads:read` | `bytes` |
| `download(upload, path, *, destination, replace_existing=False, offset=None, length=None, decompress=None, compress=None, glob_pattern=None, re_pattern=None, include_files=None, max_bytes=None, overall_timeout=None)` | `GET /uploads/{upload_id}/raw/{path}` | `uploads:read` | `Path` |
| `download_upload(upload, *, destination, replace_existing=False, max_bytes=None, overall_timeout=None)` | `GET /uploads/{upload_id}/raw` | `uploads:read` | `Path` |
| `upload_files(upload, *, files, path="", overwrite_if_exists=True, auto_decompress=True, trigger_processing=True, overall_timeout=None, extra_query=None)` | `PUT /uploads/{upload_id}/raw/{path}` | `uploads:write` | `Upload` |
| `delete(upload, path, *, trigger_processing=True, delete_everything=False)` | `DELETE /uploads/{upload_id}/raw/{path}` | `uploads:write` | `Upload` |
| `create_dir(upload, path)` | `POST /uploads/{upload_id}/raw-create-dir/{path}` | `uploads:write` | `Upload` |

**Accepted inputs:** `upload` is an `Upload` or an upload ID. `path` is a path string or
a tuple of names. `files` is a list of local paths.

**Models:** `RawDirResponse` (`path`, `access`, `file_metadata`, `directory_metadata`,
`pagination`; properties `is_file`, `data`), `RawFileInfo` (`name`, `size`, `entry_id`,
`parser_name`), `RawDirElement` (the same, plus `is_file`).

**Left out on purpose:** `local_path` (server file system), `wait_for_processing` and
`include_archive` (server-side blocking), and the legacy `Upload-Token` header.
Moving or copying files inside an upload (`copy_or_move`) is not offered yet.

### Errors

| Error | When |
| --- | --- |
| `RawFileNotFoundError` (404) | The upload or the path does not exist, or you cannot see it |
| `UploadRequestError` (400/409/422) | NOMAD refused the change, e.g. on a published upload |
| `DataWriteOutcomeUnknownError` | A write may have happened; check with `get_rawdir` before retrying |
| `FileExistsError` / `IsADirectoryError` | The local destination already exists or is a folder |
| `InvalidResponseError` | The download exceeded `max_bytes`, or NOMAD's reply could not be read |
| `ValueError` | An unsafe path or archive, or an invalid option combination |
