# Entries and metadata

An entry is one result NOMAD found in a project: each file a parser recognises (a
*mainfile*) becomes one entry. Its **metadata** is the small, searchable summary: IDs,
mainfile, authors, formula, method, and the normalised `results`. The full parsed data
is the entry's [archive](archive.md).

Work with one entry as an object (`Entry(id, client=client)`, see
[How data objects work](objects.md)), search with typed fields through
`Entries(client=client)` (see [Search entries and build tables](search.md)), or search and
edit many through `client.entries`, which mirrors NOMAD's `/entries` REST operations
with NOMAD's own query syntax. Most examples show the object and operation forms as
tabs.

The examples use entry `E_relax` of project `UP1` from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| Search, read metadata, list or download an entry's files | `entries:read` |
| Edit entry metadata | `entries:write` |

## Before you start { #setup }

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_setup"
```

## Name an entry { #entry-forms }

Methods that work on one entry take it as `entry=`; `edit()` takes a list as
`entries=`. All forms below name the same entry:

=== "ID"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_form_id"
    ```

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_form_reference"
    ```

    A [reference](objects.md#references), for example from `entry.reference` or
    NOMAD's `/uploads/UP1/archive/E_relax` form.

=== "Entry object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_form_object"
    ```

=== "From its mainfile"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_form_mainfile"
    ```

    See [Go between files and entries](raw-files.md#files-and-entries).

=== "Mapping"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_form_dict"
    ```

    A REST-shaped dictionary with `entry_id`, such as a search result.

## Choose whose data to search { #owner }

`owner` decides which entries a search can see. NOMAD's default is `public`:
published data without embargo. Your unpublished projects appear only with an owner
such as `visible`, `user`, or `staging`.

=== "`public` (default)"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_public"
    ```

    Prints `public: 0`, because `UP1` is not published yet.

=== "`visible`"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_visible"
    ```

    Prints `visible: 1`.

=== "`user`"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_user"
    ```

    Prints `mine: 1`.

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

## Search entries { #search-entries }

`query` uses NOMAD's search syntax with metadata names such as `upload_id` or
`results.material.elements`. `required` chooses the fields to return, which keeps
responses small.

=== "By project"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search"
    ```

    Prints `E_relax relax/vasprun.xml Si2`.

=== "By material and code"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_elements"
    ```

    Prints `E_relax Si2` and `E_dos Si2`: silicon from both projects. `{"all": [...]}` requires every listed element;
    `{"any": [...]}` accepts any of them. `limit` stops after that many entries.

=== "One page"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_page"
    ```

    Prints `total: 1 ['E_relax']`. `query()` returns a single page with its
    `pagination` information; `pagination` also sets the order.

=== "Continue with objects"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_objects"
    ```

    Prints `<Entry E_relax relax/vasprun.xml> <RawDir UP1:relax/>`. Turn search
    results into `Entry` objects to reach their files and metadata.

`iter_query()` returns every matching entry, fetching pages as needed.

## Read one entry's metadata { #get }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_get_object"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_get"
    ```

=== "Selected fields"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_get_fields"
    ```

    `include` returns only the named fields; `exclude` leaves fields out.

All print `relax/vasprun.xml parsers/vasp GeometryOptimization`.

## Count with aggregations { #aggregations }

Aggregations summarise all matching entries, for example how often each element
occurs.

=== "Statistics only"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_aggregate"
    ```

    Prints `Si 3`: three of your visible entries contain silicon. `pagination={"page_size": 0}`
    returns no entries.

=== "With the first entries"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_aggregate_with_entries"
    ```

    Prints `['E_relax', 'E_dos', 'E_workflow', 'E_analysis', 'E_anneal'] Si`: the first five
    entries, and the statistics over all of them.

## Edit entry metadata { #edit-entry-metadata }

Entries carry user metadata such as `comment`, `references`, and `datasets`.
Project-level fields, such as the name or coauthors, are edited on the
[project](upload.md#edit-metadata-and-members).

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_object"
    ```

    Changes `comment`, `references`, or `external_id`; see
    [Edit entry metadata](objects.md#edit-metadata).

=== "By ID"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit"
    ```

=== "By query"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_query"
    ```

    Edits every entry the query matches, here all entries of `UP1`.

=== "Entry objects, add to a list"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_objects"
    ```

    Prints `['https://doi.org/10.1103/PhysRevB.54.11169']`. `entries=` takes any
    [entry form](#entry-forms); `{"add": [...]}` and `{"remove": [...]}` change lists.

=== "Check only"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_verify"
    ```

    Prints `None`: NOMAD checked the change but stored nothing.

The first three print `PBE, ENCUT 520 eV`.

## List an entry's raw files { #raw-files }

An entry's raw files are its mainfile and the auxiliary files next to it.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_raw_files_object"
    ```

    Lists the files in the mainfile's folder, sorted by name.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_raw_files"
    ```

    Prints the mainfile first:

    ```text
    mainfile: relax/vasprun.xml
      relax/vasprun.xml     514 B
      relax/INCAR           153 B
      relax/KPOINTS          48 B
      relax/POSCAR          135 B
    ```

=== "For a search"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_raw_files_search"
    ```

    Prints `E_relax 4 files`, one line per matching entry.

## Download an entry's raw files { #download-raw }

=== "All files as zip"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw"
    ```

    Prints `['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']`.

=== "One file"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw_file"
    ```

    `path` is relative to the mainfile's folder.

=== "One file, object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw_object"
    ```

The last two print `ENCUT  = 520`.

## Download raw files for a search { #download-raw-query }

`download_raw_query()` saves the raw files of all matching entries as one zip.

```python
--8<-- "tests/snippets/data/test_entries_metadata.py:entries_download_raw_query"
```

The example prints `['UP1/relax/vasprun.xml']`.

See the [entry operations reference](api.md#entry-operations) and the
[REST mapping](rest.md#entries-rest).
