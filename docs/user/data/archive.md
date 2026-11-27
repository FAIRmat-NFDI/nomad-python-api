# Archive data

An entry's **archive** is its full parsed data: a tree of sections and quantities
built by NOMAD's parsers and normalisers. Common top-level sections are `results`
(a code-independent summary), `run` (simulation data), `data` (schema-defined data,
such as ELN entries), `workflow2` (what kind of calculation it was), and
`metadata`. Use `client.entries` to read the parts you need.

Each example opens its own client. Set `NOMAD_PAT` to a token from your
deployment. The examples use entry `E_relax`; its archive, shortened, is:

??? example "Archive of `E_relax` (shortened)"

    ```json
    --8<-- "tests/snippets/data/fixtures/si_vasp/archive_E_relax.json"
    ```

| Action | Required scope |
| --- | --- |
| Read or download archive data | `entries:read` |

## Read part of an archive

Archives can be large. `required` selects the branches to return: a section name
mapped to `"*"` returns everything below it, and a nested mapping narrows further.
**The SDK has no default.** NOMAD's own default is the whole archive, so pass
`required="*"` only when you need everything.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_part"
```

The example prints `Si2 Fd-3m` and `['results']`: only the requested branch came back.

## Read simulation data with units

Simulation archives keep the calculation in `run`: `program`, `method` (how it was
computed), `system` (the structures), and `calculation` (the results of each step).
Numbers are stored in SI units; wrap them in a
[`Quantity`](units.md) to read them in other units.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_run"
```

The example prints:

```text
VASP 6.4.2
GGA_X_PBE
step 0: -10.792 eV
step 1: -10.800 eV
converged: True
```

## Follow a reference

Sections point to each other with references. A calculation's `system_ref`, for
example, names the structure it was computed on, as a path inside the same archive.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_reference"
```

The example prints `#/run/0/system/1` and `['Si', 'Si'] [0.0, 2.715, 2.715]`, the
relaxed lattice vector in ångström.

## Read archives of many entries

`iter_archives()` searches entries and returns the `required` part of each archive,
one page per request, instead of one request per entry.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_many"
```

The example prints `E_relax Si2 VASP`. The `owner` and `query` options work as in
[Search entries](entries.md#search-entries).

## Download an archive

`download_archive()` saves an entry's full archive as a JSON file.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_download"
```

The example prints `['metadata', 'results', 'run', 'workflow2']`.

## Download archives for a search

`download_archives()` saves the archives of all matching entries as one zip. It is
not paged, so narrow the `query` for large searches.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_download_many"
```

The example prints `['E_relax.json']`.

## Look up a schema package

Archive sections follow schema definitions. NOMAD stores schema packages that come
from uploads, such as custom YAML schemas, and serves them by the 40-character ID of a
section definition. `get_package()` returns the package as NOMAD's JSON representation.

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_schema_package"
```

The example prints `Lab samples from upload UP7` and the `LabSample` quantities with
their units. The package shown is illustrative and shortened.

!!! note "Response size"
    Archive reads accept up to 32 MiB per response by default (`max_response_bytes`).
    Select fewer sections, or download the archive to a file, for larger data.

See the [entry operations reference](api.md#entry-operations) and the
[REST mapping](rest.md#archives-rest).
