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

Short IDs in the examples are CI fixtures; NOMAD generates real resource IDs. See
[Identifiers, names, and paths](identifiers.md).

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

`owner` decides which entries a search can see. `Entries(client=client)` uses
`visible`: published data and your own. NOMAD's own default, used by the operations
when `owner` is omitted, is `public`: published data without embargo.

=== "`visible` (SDK default)"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_visible"
    ```

    Prints `visible: 1`.

=== "`public`"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_public"
    ```

    Prints `public: 0`, because `UP1` is not published yet.

=== "`user`"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_user"
    ```

    Prints `mine: 1`.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_owner_operation"
    ```

    Prints `public: 0`: without `owner`, the operation uses NOMAD's default.

NOMAD defines the values as follows:

| `owner` | Entries included |
| --- | --- |
| `public` (NOMAD's default) | Published entries without embargo |
| `visible` (the SDK's default) | Published entries without embargo, or unpublished entries that belong to you or are shared with you |
| `all` | Published entries (with or without embargo), or entries that belong to you or are shared with you |
| `shared` | Entries that belong to you or are shared with you |
| `user` | Entries that belong to you |
| `staging` | Unpublished entries that belong to you or are shared with you |
| `admin` | No restriction; administrators only |

## Search entries { #search-entries }

Describe what you look for with [`F` fields](search.md), checked against NOMAD's
definitions. See [Search entries and build tables](search.md) for every condition.

=== "By project"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search"
    ```

    Prints `E_relax relax/vasprun.xml Si2`. Each result is an `Entry`; its metadata is
    typed, so `metadata.results.material` is a section.

=== "By material and code"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_elements"
    ```

    Prints a table with `E_relax` and `E_dos`, both `Si2`: silicon from both projects.

=== "Continue with objects"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_objects"
    ```

    Prints `<Entry E_relax relax/vasprun.xml> <RawDir UP1:relax/>`.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_operation"
    ```

    Prints `total: 1 [<Entry E_relax>]`. The operation takes the same `F` condition and a
    list of fields to return, and gives NOMAD's page of JSON hits; `Entry(hit, client=…)`
    continues with an object.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_search_rest_json"
    ```

    NOMAD's query syntax and raw hits, as in NOMAD's API documentation.

## Read one entry's metadata { #get }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_get_object"
    ```

    Prints `relax/vasprun.xml parsers/vasp GeometryOptimization` and `Si2 2026-11-18`:
    nested metadata are sections and times are `datetime`.

=== "describe()"

    ```python
    definition = entry.metadata.results.material.m_def
    print(definition.qualified_name())
    print(sorted(definition.all_quantities))
    ```

    Native `m_def` provides the authoritative quantities, subsections, descriptions,
    and inheritance. See [Discover a deployment](discover.md).

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_get_rest_json"
    ```

    The raw reply. `include` returns only the named fields; `exclude` leaves fields out.

## Count with aggregations { #aggregations }

=== "Count by value"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_aggregate"
    ```

    Prints `{'Si': 3}` and the entries per `entry_type` in `UPL`. One request each,
    without transferring entries.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_aggregate_rest_json"
    ```

    NOMAD's aggregation request and reply.

## Edit entry metadata { #edit-entry-metadata }

Entries carry user metadata such as `comment`, `references`, and `datasets`.
Project-level fields, such as the name or coauthors, are edited on the
[project](admin.md#members).

=== "One entry"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_object"
    ```

    Changes `comment`, `references`, or `external_id`; see
    [Edit entry metadata](objects.md#edit-metadata).

=== "Every entry of a search"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_query"
    ```

    Prints `PBE, ENCUT 520 eV`. `set_metadata()` edits all matching entries in one
    request.

=== "Check only"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_verify"
    ```

    Prints `None`: NOMAD checked the change but stored nothing.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_entries_metadata.py:entries_edit_rest_json"
    ```

    Prints `['https://doi.org/10.1103/PhysRevB.54.11169']`. NOMAD's edit format adds to
    or removes from lists with `{"add": [...]}` and `{"remove": [...]}`.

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
