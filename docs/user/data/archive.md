# Archive queries

An entry's **archive** is its full parsed data: a tree of sections and quantities
built by NOMAD's parsers and normalisers. Common top-level sections are `results`
(a code-independent summary), `run` (simulation data), `data` (schema-defined data,
such as ELN entries), `workflow2` (what kind of calculation it was), and
`metadata`. This page uses `client.entries` to send archive queries: you choose
exactly which branches NOMAD returns, for one entry or for many, as plain JSON. To walk
an archive as objects (`entry.run[0].calculation[-1]`), see
[Navigate archive data](archive-objects.md).

The examples use entry `E_relax`; its archive, shortened, is:

??? example "Archive of `E_relax` (shortened)"

    ```json
    --8<-- "tests/snippets/data/fixtures/si_vasp/archive_E_relax.json"
    ```

| Action | Required scope |
| --- | --- |
| Read or download archive data | `entries:read` |
| Look up a schema package | `metainfo:read` |

## Before you start { #setup }

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_setup"
```

`entry=` takes any [entry form](entries.md#entry-forms): an ID, an `Entry` object, a
reference, or a mapping with `entry_id`.

## Read part of an archive { #read-part }

Archives can be large. `required` selects the branches to return: a section name
mapped to `"*"` returns everything below it, and a nested mapping narrows further.
**The SDK has no default.** NOMAD's own default is the whole archive, so pass
`required="*"` only when you need everything.

=== "One branch"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part"
    ```

    Prints `Si2 Fd-3m` and `['results']`: only the requested branch came back.

=== "Several branches"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_several"
    ```

    Prints `['results', 'workflow2'] ['material', 'method']`.

=== "Whole archive"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_all"
    ```

    Prints `['metadata', 'results', 'run', 'workflow2']`.

=== "From an Entry object"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_object"
    ```

    Prints `Si2`.

## Read simulation data with units { #units }

Simulation archives keep the calculation in `run`: `program`, `method` (how it was
computed), `system` (the structures), and `calculation` (the results of each step).
Numbers are stored in SI units; wrap them in a [`Quantity`](units.md) to read them in
other units.

=== "In eV"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_run"
    ```

    Prints:

    ```text
    VASP 6.4.2
    GGA_X_PBE
    step 0: -10.792 eV
    step 1: -10.800 eV
    converged: True
    ```

=== "Other units"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_run_units"
    ```

    Prints `-10.800 eV | -0.3969 Ha | -0.7938 Ry`. `to()` takes any unit name pint
    knows; attributes such as `.eV` are shortcuts.

=== "Stored SI value"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_run_si"
    ```

    Prints `-1.7304e-18 J`, the number exactly as NOMAD stores it.

## Follow a reference { #references }

Sections point to each other with references. A calculation's `system_ref`, for
example, names the structure it was computed on, as a path inside the same archive.

=== "Read the index"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_reference"
    ```

    Prints `#/run/0/system/1` and `['Si', 'Si'] [0.0, 2.715, 2.715]`, the relaxed
    lattice vector in ångström.

=== "Walk any path"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_reference_path"
    ```

    Prints `['Si', 'Si']`. Works for every reference of the form `#/a/0/b/…`.

## Read archives of many entries { #many }

The search options `owner` and `query` work as in
[Search entries](entries.md#search-entries).

=== "Iterate"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_many"
    ```

    Prints `E_relax Si2 VASP`. `iter_archives()` returns the `required` part of each
    archive, one page per request, instead of one request per entry.

=== "One page"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_many_page"
    ```

    Prints `total: 1 ['E_relax']`.

## Download an archive { #download }

`download_archive()` saves an entry's full archive as a JSON file.

=== "Entry ID"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download"
    ```

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download_reference"
    ```

Both print `['metadata', 'results', 'run', 'workflow2']`.

## Download archives for a search { #download-many }

`download_archives()` saves the archives of all matching entries as one zip. It is
not paged, so narrow the `query` for large searches.

=== "Whole archives"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download_many"
    ```

=== "Selected sections"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download_many_sections"
    ```

    `required` keeps only the named sections in each file.

Both print `['E_relax.json']`.

## Look up a schema package { #schema-package }

Archive sections follow schema definitions. NOMAD stores schema packages that come
from uploads, such as custom YAML schemas, and serves them by the 40-character ID of a
section definition. The package shown is illustrative and shortened.

=== "Sections and units"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package"
    ```

    Prints `Lab samples from upload UPL` and the `LabSample` quantities with their
    units.

=== "Where it is defined"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package_record"
    ```

    Prints the defining entry and upload, then `<Project UPL>`.

!!! note "Response size"
    Archive reads accept up to 32 MiB per response by default (`max_response_bytes`).
    Select fewer sections, or download the archive to a file, for larger data.

See the [entry operations reference](api.md#entry-operations) and the
[REST mapping](rest.md#archives-rest).
