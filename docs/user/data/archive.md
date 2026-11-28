# Archive queries

An entry's **archive** is its full parsed data: a tree of sections and quantities.
Archives can be large, so NOMAD lets you ask for **branches** only. With the SDK you
name those branches with `A`, a path through NOMAD's definitions that is checked as you
type it:

```python
A.results.material                      # one branch
A.results.material | A.run.program      # several branches
A.run[0].calculation[-1].energy         # one item of repeating sections
```

Use `A` with objects (`entry.prefetch(...)`, `Entries(...).prefetch(...)`) to read the
branches as [typed sections](archive-objects.md), or with the operations of
`client.entries` to get NOMAD's JSON. This page covers selecting, many entries at once,
downloads, and stored schema packages. To walk a loaded archive, see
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

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_setup"
```

## Select branches { #read-part }

=== "One branch"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part"
    ```

    Prints `Si2 Fd-3m` and `<Archive of entry E_relax: loaded results>`: one request,
    for `results.material` only.

=== "Several branches"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_several"
    ```

    Prints `VASP True` and the combined selection NOMAD receives. `|` joins branches;
    a branch inside another is covered by it.

=== "Whole archive"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_all"
    ```

    Prints `['metadata', 'results', 'run', 'workflow2']`.

=== "Reading beyond the selection"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_more"
    ```

    Prints `2`. A name outside the selected branch is not treated as missing: the SDK
    reads the rest of that top-level section once, then answers.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_operation"
    ```

    Prints `E_relax ['results']`. The operation takes the same `A` selection and returns
    NOMAD's JSON.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_part_rest_json"
    ```

    The raw `required` dict and reply, as in NOMAD's API documentation.

`A` knows NOMAD's definitions, including those of subclasses (`A.workflow2.results` of a
geometry optimisation) and any name under `data` for custom schemas:

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_part_checks"
```

The example prints `results has no 'materal'. Did you mean material?` and
`run[0].calculation[-1].energy.total`.

### Items of repeating sections { #items }

`A.run[0].calculation[-1]` selects single items. NOMAD then returns only those items,
so the positions in the reply no longer match the archive. Operations send the indices
as they are:

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_items_operation"
```

The example prints `{'run[0]': {'calculation[-1]': {'energy': '*'}}}`. Objects
(`prefetch`) load whole lists instead, so `calculation[-1]` stays the last calculation
when you read it.

## Archives of many entries { #many }

=== "Objects"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_many"
    ```

    Prints `E_relax Si2 VASP`. One archive request per page of entries, instead of one
    per entry.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_many_operation"
    ```

    Prints `total: 1 ['E_relax']`. `query=` takes [`F` conditions](search.md#conditions).

## Download archives { #download }

=== "One entry"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download"
    ```

    Prints `['metadata', 'results', 'run', 'workflow2']`: the full archive as a JSON
    file.

=== "For a search"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_download_many"
    ```

    Prints `['E_relax.json']`: one zip with the selected sections of every matching
    entry. It is not paged, so narrow the query for large searches.

## Look up a schema package { #schema-package }

NOMAD stores the schema packages that come from projects, such as custom schemas, and
serves them by the 40-character ID of one of their section definitions.

=== "SchemaPackage(...)"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package_object"
    ```

    Prints:

    ```text
    Lab samples (schema package)
      project        UPL
      file           schema.archive.yaml
      definition ID  9f1e2d3c4b5a69788776655443322110ffeeddcc
      Sections (3)
        LabSample  EntryData       5 quantities
        XRDScan    EntryData       5 quantities  An X-ray diffraction scan of a sample.
        Peak       ArchiveSection  3 quantities  One fitted diffraction peak.
    <SchemaPackage 'Lab samples' in <Project UPL>>
    ```

    One request (`metainfo:read`), read once.

=== "Use its classes"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package_use"
    ```

    Prints `['E_sample', 'E_sample3']` and the quantities `LabSample` defines. The classes
    are the ones the SDK reads the package's data with.

=== "Where it is defined"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package_record"
    ```

    Prints `<Entry E_schema schema.archive.yaml> in <Project UPL> schema.archive.yaml`,
    then the IDs of the package's three section definitions.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package"
    ```

    Prints `Lab samples from upload UPL` and the quantities of `LabSample`, `XRDScan`, and
    `Peak` with their units: `client.metainfo.get_package()` returns NOMAD's
    `PackageDefinitionResponse`.

## Look up an installed definition { #schema }

`Schema` is one section definition installed on the deployment: built into NOMAD, or
added by a plugin ([Oasis plugins](plugins.md)).

=== "Schema(...)"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema"
    ```

    Prints `<Schema nomad.datamodel.metainfo.eln.ELNSample> True`, then `True` and the
    definition's ID: `section` is the SDK's class; the ID needs one request
    (`schemas:read`).

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_archive_data.py:archive_schema_rest_json"
    ```

    Prints `ELNSample` with its two bases, then its own properties and the sections in
    `$defs`: NOMAD's JSON Schema (`GET /schemas/{name}`).

!!! note "Response size"
    Archive reads accept up to 32 MiB per response by default (`max_response_bytes`).
    Select fewer branches, or download the archive to a file, for larger data.

See the [entry operations reference](api.md#entry-operations) and the
[REST mapping](rest.md#archives-rest).
