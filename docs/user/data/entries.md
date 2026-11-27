# Entries and metadata

Use `client.entries` to find entries and read their metadata. An entry is one
result NOMAD found in an upload: each file a parser recognises becomes one entry.
Its **metadata** is the small, searchable summary: IDs, mainfile, authors, formula,
method, and the normalised `results`. The full parsed data is the entry's
[archive](archive.md).

Each example opens its own client. Set `NOMAD_PAT` to a token from your
deployment. The examples use entry `E_relax` of upload `UP1` from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| Search, read metadata, list or download an entry's files | `entries:read` |
| Edit entry metadata | `entries:write` |

## Choose whose data to search

`owner` decides which entries a search can see. NOMAD's default is `public`:
published data without embargo. Your unpublished uploads appear only with an owner
such as `visible`, `user`, or `staging`.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner"
```

The example prints `public: 0 | visible: 1`, because `UP1` is not published yet.

NOMAD defines the values as follows:

| `owner` | Entries included |
| --- | --- |
| `public` (default) | Published entries without embargo |
| `visible` | Published entries without embargo, or unpublished entries that belong to you or are shared with you |
| `all` | Published entries (with or without embargo), or entries that belong to you or are shared with you |
| `shared` | Entries that belong to you or are shared with you |
| `user` | Entries that belong to you |
| `staging` | Unpublished entries that belong to you or are shared with you |
| `admin` | No restriction; administrators only |

## Search entries

`iter_query()` returns every matching entry, fetching pages as needed. `query` uses
NOMAD's search syntax with metadata names such as `upload_id` or
`results.material.elements`. `required` chooses the fields to return, which keeps
responses small.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_search"
```

The example prints `E_relax relax/vasprun.xml Si2`. Use `query()` instead for a
single page with its `pagination` information.

## Read one entry's metadata

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_get"
```

The example prints `relax/vasprun.xml parsers/vasp GeometryOptimization`. `include` and
`exclude` limit the returned fields.

## Count with aggregations

Aggregations summarise all matching entries, for example how often each element
occurs. `pagination={"page_size": 0}` returns statistics without entries.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_aggregate"
```

The example prints `Si 1`.

## Edit entry metadata

`edit()` changes user metadata of entries, such as `comment` and `references`.
Select the entries with `entries=[...]` or a `query`. Upload-level fields, such as
the upload name or coauthors, are edited on the
[upload](upload.md#edit-metadata-and-members).

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit"
```

The example prints `PBE, ENCUT 520 eV`.

## List an entry's raw files

An entry's raw files are its mainfile, listed first, and the auxiliary files next
to it.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_raw_files"
```

The example prints:

```text
mainfile: relax/vasprun.xml
  relax/vasprun.xml     514 B
  relax/INCAR           153 B
  relax/KPOINTS          48 B
  relax/POSCAR          135 B
```

## Download an entry's raw files

`download_raw()` saves all of an entry's files as one zip. `download_raw_file()`
saves a single file; its path is relative to the mainfile's folder.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw"
```

The example prints the zip's file names and `ENCUT  = 520`.

## Download raw files for a search

`download_raw_query()` saves the raw files of all matching entries as one zip.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw_query"
```

The example prints `['UP1/relax/vasprun.xml']`.

See the [entry operations reference](api.md#entry-operations) and the
[REST mapping](rest.md#entries-rest).
