# Raw files

Raw files are your original files, kept unchanged inside a project. NOMAD parses
the files it recognises (mainfiles) into entries and keeps every other file as it is.
The SDK shows them as a tree of **folders** (`RawDir`) and **files** (`RawFile`),
like the file browser of the NOMAD web interface: open a folder, look inside, read a
file, or jump to the entry parsed from it.

The examples use project `UP1` from [Upload and process data](upload.md#example-data):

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
| Browse folders, read and download files | `uploads:read` |
| Upload files, create folders, delete files and folders | `uploads:write` |

## Before you start { #setup }

Short IDs in the examples are readable CI fixtures. NOMAD generates real project and
entry IDs; see [Identifiers, names, and paths](identifiers.md).

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_raw_files.py:files_setup"
```

`Project(project_id, client=client)` sends no request. Close the client with `client.close()`
when you are done, or use `with NomadClient(...) as client:`.

Most examples show several tabs. The tabs are **equivalent ways** to do the same
thing; pick the one that reads best in your code. The last tab, **Operation**, is the
REST-aligned call on `client.raw` that the objects use underneath. It takes the
project as an ID (`"UP1"`), an `Upload` record, or `project.metadata`, and returns
NOMAD's response as a typed model.

## Name a file or folder { #paths }

A path names a file or folder inside the project. All forms below give the same
`RawFile`:

=== "Path string"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_string"
    ```

=== "Folder by folder"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_chain"
    ```

=== "Names as a tuple"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_tuple"
    ```

=== "`/` operator"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_slash"
    ```

=== "From `project.files`"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_files"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_path_operation"
    ```

    Prints `POSCAR 135`. The operation returns NOMAD's `rawdir` response, not a
    file object.

Printing `poscar` shows `<RawFile UP1:relax/POSCAR 135 B>`.

| Form | Use it when |
| --- | --- |
| `project["relax/POSCAR"]` | You have the whole path, for example copied from the web interface |
| `project["relax"]["POSCAR"]` | You walk the tree step by step, or keep the folder to reuse it |
| `project["relax", "POSCAR"]` | The names come from variables; no `/` joining needed |
| `project / "relax" / "POSCAR"` | You like `pathlib` style |
| `project.files[...]` | You want to be explicit; `project[...]` is a shortcut for it |

### Why folders are objects { #folder-objects }

`project["relax"]` is a `RawDir` you can keep. Looking it up reads the folder and its
listing in one request; looking up its children afterwards needs no further
request:

```python
--8<-- "tests/snippets/data/test_raw_files.py:files_reuse_folder"
```

The example prints `INCAR 153`, `KPOINTS 48`, and `POSCAR 135` after a single
request. The same holds for chains: `project["relax"]["POSCAR"]` costs one request,
like `project["relax/POSCAR"]`. A folder object keeps its listing until you change
the folder through it or call `folder.refresh()`.

Names from variables work in all forms. The tuple form avoids building strings:

```python
--8<-- "tests/snippets/data/test_raw_files.py:files_path_variables"
```

### Paths the SDK refuses { #path-rules }

The SDK normalises paths (`"/relax//POSCAR/"` is `relax/POSCAR`) and refuses `.` and
`..` segments, backslashes, and control characters, so a path can never leave the
project. Looking up a path that does not exist raises `RawFileNotFoundError` at once:

```python
--8<-- "tests/snippets/data/test_raw_files.py:files_missing"
```

## Look inside a folder { #browse }

=== "Iterate"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_browse_iterate"
    ```

    Prints one line per child:

    ```text
    <RawFile UP1:relax/INCAR 153 B>
    <RawFile UP1:relax/KPOINTS 48 B>
    <RawFile UP1:relax/POSCAR 135 B>
    <RawFile UP1:relax/vasprun.xml 514 B>
    ```

=== "Files and folders"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_browse_split"
    ```

    Prints `['relax']`, `['INCAR', 'KPOINTS', 'POSCAR', 'vasprun.xml']`, and `True`.

=== "Every file, recursively"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_browse_all"
    ```

    Prints `relax/INCAR 153` through `relax/vasprun.xml 514`, walking all subfolders.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_browse_operation"
    ```

    Prints `name size entry_id` per child; `vasprun.xml` shows `E_relax`.

Iterating reads the listing page by page. Children are `RawFile` or `RawDir` objects,
so you can go on from any of them.

## Go between files and entries { #files-and-entries }

A mainfile knows the entry NOMAD parsed from it, and an entry knows the folder its
mainfile is in, so you can read the input files next to a result.

=== "From a file to its entry"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_to_entry"
    ```

    Prints `<Entry E_relax>` and `None`.

=== "From an entry to its folder"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_from_entry"
    ```

    Prints `<RawDir UP1:relax/>` and `SYSTEM = Si bulk, PBE relaxation`.

## Read a file { #read }

`read_text()` and `read_bytes()` return the content in memory, capped at 16 MiB by
default (`max_bytes`). Use a [download](#download-file) for larger files.

=== "Text"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_read_text"
    ```

    Prints `Si2 diamond`. Pass `encoding=` for files that are not UTF-8.

=== "Part of a file"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_read_range"
    ```

    Prints `SYSTEM = Si bulk, PBE relaxatio`. `offset` and `length` read a byte
    range, useful for the head of a large output file.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_read_operation"
    ```

    Prints `Si2 diamond`.

## Download a file { #download-file }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_file"
    ```

    Prints `out/POSCAR 135 bytes`.

=== "Replace an existing file"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_existing"
    ```

    Prints `out/POSCAR exists. Pass replace_existing=True to replace it.`, then
    replaces the file.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_file_operation"
    ```

    Prints `out/POSCAR 135 bytes`.

Downloads stream in chunks into a temporary file that is renamed only when the
transfer completes, so an interrupted download leaves nothing behind. Missing
folders in `destination` are created. `max_bytes` caps the size.

## Download a folder { #download-folder }

NOMAD sends a folder as one zip file. `glob_pattern="*CAR"` keeps only matching files.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_folder"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_folder_operation"
    ```

    The operation needs `compress=True` for a folder.

Both print `['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']`.

### Download the whole project { #download-project }

NOMAD keeps one zip of all files once a project is published.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_project"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_project_operation"
    ```

=== "Before publishing"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_download_project_unpublished"
    ```

    Prints `NOMAD offers the whole project as one zip only after publishing.
    Download its folders one by one instead.`

The first two print `4 files`.

## Upload files { #upload }

`upload_files()` sends local files into a folder. Afterwards NOMAD processes the
project again, so new mainfiles become entries; by default the call waits for that.

=== "Into a folder"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_upload_folder"
    ```

    Prints `SUCCESS` and `['INCAR', 'KPOINTS', 'POSCAR', 'notes.md', 'vasprun.xml']`.

=== "Into the top folder"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_upload_top"
    ```

    Prints `['notes.md', 'relax']`.

=== "Without processing"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_upload_no_processing"
    ```

    Useful when you upload several batches: pass `process=False` for all but the
    last, or call `project.reprocess()` at the end.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_upload_operation"
    ```

    Prints `PENDING` and `SUCCESS`. The operation returns at once; wait with
    `client.uploads.wait()`.

| Argument | Default | Meaning |
| --- | --- | --- |
| `files` | — | Local files to send |
| `replace_existing` | `True` | Replace files with the same path in the project |
| `extract_archives` | `True` | NOMAD extracts `.zip` and `.tar` files and merges their content |
| `process` | `True` | NOMAD processes the project afterwards |
| `wait` | `True` | Wait for processing; raises `ProcessingTimeoutError` after `timeout` seconds |

Before sending an archive that NOMAD will extract, the SDK refuses members with
absolute paths, `..` segments, links, or special files:

```python
--8<-- "tests/snippets/data/test_raw_files.py:files_unsafe_archive"
```

The example prints `unsafe.zip contains an unsafe member '../outside.txt'.`

## Create a folder { #create-folder }

=== "Path"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_create_folder"
    ```

    Prints `<RawDir UP1:analysis/plots/> ['plots']`. Missing parents are created.

=== "Step by step"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_create_folder_chain"
    ```

    `create_folder()` returns the new folder, so calls chain.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_create_folder_operation"
    ```

    Prints `['plots']`.

## Delete files and folders { #delete }

Deleting cannot be undone, so the object methods need `confirm=True`. NOMAD
processes the project again afterwards, as after an upload.

=== "A file"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_delete_file"
    ```

    Prints `['INCAR', 'POSCAR', 'vasprun.xml']`.

=== "A folder"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_delete_folder"
    ```

    Prints `['relax']`.

=== "Without `confirm`"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_delete_confirm"
    ```

    Prints `Deleting every file in the project cannot be undone. Pass confirm=True.`
    `project.files.delete_folder(confirm=True)` deletes every file.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_raw_files.py:files_delete_operation"
    ```

    Prints `['INCAR', 'POSCAR', 'vasprun.xml']`. The operation asks for
    `delete_everything=True` instead of `confirm` when the path is empty.

## Related

- [Python API: files](api.md#raw-dir) and [raw-file operations](api.md#raw-operations)
- [REST mapping](rest.md#raw-rest)
- [How data objects work](objects.md) for projects and entries
