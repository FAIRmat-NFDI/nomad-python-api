# Raw files

Use `client.raw` to work with the files inside an upload. Raw files are your
original files, kept unchanged. NOMAD parses the files it recognises into entries
and keeps every other file as it is.

Each example opens its own client. Set `NOMAD_PAT` to a token from your
deployment. The examples use the upload `UP1` from
[Upload and process data](upload.md#example-data):

```text
UP1
└── relax/
    ├── INCAR        153 B
    ├── KPOINTS       48 B
    ├── POSCAR       135 B
    └── vasprun.xml  514 B   ← mainfile of entry E_relax
```

| Action | Required scope |
| --- | --- |
| List folders, read and download files | `uploads:read` |
| Upload files, create folders, delete files | `uploads:write` |

## Paths inside an upload

Every method takes a path inside the upload. The two forms are equivalent:

=== "Path string"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:raw_path_string"
    ```

=== "Tuple of names"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:raw_path_tuple"
    ```

The SDK normalises paths: `"/relax//POSCAR/"` becomes `relax/POSCAR`. It refuses
`.` and `..` segments, backslashes, and control characters, so a path cannot leave
the upload. The tuple form is convenient when the names come from variables.

## List a folder

`list_dir()` iterates every child of a folder, fetching pages as needed.
`include_entry_info=True` also reports which files became entries.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_list"
```

The example prints:

```text
INCAR         153 B  entry=None
KPOINTS        48 B  entry=None
POSCAR        135 B  entry=None
vasprun.xml   514 B  entry=E_relax
```

## Describe a file or folder

`get_rawdir()` returns one response: `file_metadata` for a file, or
`directory_metadata` with the children for a folder. `is_file` tells them apart.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_describe"
```

The example prints `True POSCAR 135` and
`False ['INCAR', 'KPOINTS', 'POSCAR', 'vasprun.xml']`.

## Read a file

`read_bytes()` returns the content in memory, capped at 16 MiB by default
(`max_bytes`). Use `offset` and `length` to read part of a large file.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_read"
```

The example prints `Si2 diamond` and `SYSTEM = Si bulk, PBE relaxatio`.

## Download a file

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_download_file"
```

The example prints `out/POSCAR 135 bytes`, then
`out/POSCAR exists. Pass replace_existing=True to replace it.`

Downloads stream in chunks and are written to a temporary file that is renamed only
when the transfer completes, so an interrupted download leaves nothing behind. An
existing file is replaced only with `replace_existing=True`. `max_bytes` and
`overall_timeout` cap the size and duration of a transfer.

## Download a folder

Pass `compress=True` to download a folder; NOMAD sends it as a zip. Filter its
contents with `glob_pattern`, `re_pattern`, or `include_files`.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_download_folder"
```

The example prints `['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']`.

## Download all files of an upload

`download_upload()` fetches the zip that NOMAD keeps for a published upload.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_download_upload"
```

The example prints `4 files`.

## Upload files into a folder

`upload_files()` streams files into the folder `path`. NOMAD reprocesses the upload
afterwards unless you pass `trigger_processing=False`.

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_upload"
```

The example prints `processing: PENDING` and `['notes.md']`. Wait for processing
with [`client.uploads.wait()`](upload.md#wait-for-processing).

Zip and tar files are extracted and merged by NOMAD when `auto_decompress=True`, the
default. Files with the same path are replaced unless `overwrite_if_exists=False`.
Before sending, the SDK refuses archives with absolute paths, `..` segments, links,
or special files:

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_unsafe_archive"
```

The example prints `unsafe.zip contains an unsafe member '../outside.txt'.`

## Create a folder

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_create_dir"
```

The example prints `['plots']`. Parent folders are created as needed.

## Delete a file or folder

```python
--8<-- "tests/snippets/data/test_raw_files.py:raw_delete"
```

The example prints `['INCAR', 'POSCAR', 'vasprun.xml']`. Deleting files reprocesses
the upload, as uploading does.

!!! warning "Deleting every file"
    An empty path means every file in the upload. The SDK requires
    `delete_everything=True` for that: `client.raw.delete("UP1", "", delete_everything=True)`.

See the [raw-file operations reference](api.md#raw-operations) and the
[REST mapping](rest.md#raw-rest).
