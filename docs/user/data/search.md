# Search entries and build tables

`Entries(client=client)` searches every entry you can see and gives back `Entry` objects,
values, tables, and counts. You describe what you want with **fields** that follow
NOMAD's data model:

```python
from nomad_python_api.data import Entries, F

silicon_gaps = Entries(client=client).filter(
    F.results.material.elements.contains("Si"),
    F.results.properties.electronic.band_gap.value > 0.5 * u.eV,
)
```

Fields are checked against NOMAD's definitions as you type them, so a misspelled
name or an invalid value fails at once, with a suggestion. Values with units are
converted to the units NOMAD stores. The search runs on the NOMAD server; only the
entries you ask for are transferred.

A query is a description, not a result: `filter`, `of_type`, `sort_by`, and `limit`
return new queries and send nothing. Iterating, `count()`, `get_values()`, and
`to_table()` run the search.

The examples search the three example projects: the relaxation `E_relax` (`UP1`), the
DOS calculation and workflow (`UPW`), and the lab entries (`UPL`).

| Action | Required scope |
| --- | --- |
| Search, count, read values | `entries:read` |

## Before you start { #setup }

Short IDs in the examples are CI fixtures; NOMAD generates real resource IDs. See
[Identifiers, names, and paths](identifiers.md).

```python
--8<-- "tests/snippets/data/test_search.py:search_setup"
```

## Name a field { #fields }

`F.describe()` lists the top-level fields, `F.results.material.describe()` the fields
below a section, and `F.results.material.elements.describe()` one field's type and
allowed values; see [Describe search fields](discover.md#fields).

All forms below find the VASP entries:

=== "Attributes"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_field_attributes"
    ```

    Tab completion lists the searchable names at each level.

=== "Dotted name"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_field_string"
    ```

    The name as NOMAD's search and the web interface's filter menus show it. It is
    checked the same way.

=== "Keyword"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_field_keyword"
    ```

    Equality on a top-level metadata field such as `upload_id` or `mainfile`; this one
    prints `['E_dos', 'E_workflow']`, the entries of `UPW`.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_field_operation"
    ```

    The REST-aligned search takes the same `F` condition and a list of fields to return;
    its hits are NOMAD's JSON, and `Entry(hit, client=client)` turns one into an object.

The first two tabs and the operation give `['E_relax', 'E_dos']`.

Fields know their definition:

```python
--8<-- "tests/snippets/data/test_search.py:search_field_checks"
```

The example prints:

```text
<Field results.properties.electronic.band_gap.value (float, joule)>
results.material has no searchable field 'chemical_formula_hil'. Did you mean chemical_formula_hill, chemical_formula_iupac, chemical_formula_reduced?
'DTF' is not an allowed value of results.method.method_name. Did you mean DFT?
```

Searchable fields are the entry metadata (`entry_type`, `upload_id`, `mainfile`,
`upload_create_time`, `authors`, `datasets`, …) and everything under `results`.
Quantities deeper in the archive, such as `run[0].calculation[-1]`, are not in the
search index; filter on them [after the search](#local).

## Conditions { #conditions }

=== "Contains"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_contains"
    ```

    Prints `['E_relax', 'E_dos', 'E_wafer']`. `contains_all([...])`,
    `contains_any([...])`, and `excludes([...])` work on lists too.

=== "One of"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_isin"
    ```

    Prints `['E_relax', 'E_dos']`.

=== "Ranges with units"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_range"
    ```

    Prints `['E_dos']` (its gap is 0.60 eV) and `[]`. `>`, `>=`, `<`, `<=`, and
    `between()` take quantities in any unit; plain numbers are taken in the unit of the field's
    definition.

=== "And, or, not"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_combine"
    ```

    Prints `['E_dos']` and `['E_relax', 'E_wafer']`. Several conditions in one
    `filter()`, or several `filter()` calls, must all hold.

=== "Dates"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_dates"
    ```

    Prints `['E_dos', 'E_wafer']`: silicon entries uploaded since 19 November.

| Write | Means |
| --- | --- |
| `F.x == v`, `F.x != v` | Equal, not equal |
| `F.x > v`, `>=`, `<`, `<=`, `F.x.between(a, b)` | Ranges; quantities are converted |
| `F.x.isin([a, b])`, `F.x.contains_any([a, b])` | Any of the values |
| `F.x.contains(a)`, `F.x.contains_all([a, b])` | A list field contains the values |
| `F.x.excludes([a, b])` | None of the values |
| `c1 & c2`, `c1 \| c2`, `~c` | And, or, not |

## Entries of a kind { #of-type }

`of_type()` keeps entries that contain a section of a definition, **including its
subclasses**, using the [typed classes](typed-data.md):

```python
--8<-- "tests/snippets/data/test_search.py:search_of_type"
```

The example prints:

```text
['E_analysis', 'E_anneal']
['E_wafer']
['E_dos']
['E_relax', 'E_dos', 'E_workflow']
```

`basesections.Activity` finds the analysis and the process; `Workflow` finds the
single-entry workflows of both calculations and the custom workflow. NOMAD records
every definition an entry uses together with its base definitions, so this runs on
the server.

## Order and pick { #order }

=== "Sort and limit"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_sort"
    ```

    Prints the query, then `['E_xrd3', 'E_wafer']`: the two newest data entries.

=== "Lowest, highest, first"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_lowest"
    ```

    Prints `<Entry E_relax>`, `[<Entry E_dos>, <Entry E_relax>]`, and `<Entry E_relax>`.
    `with_lowest(field)` returns one entry or `None`; with `count=` a list.

## Values and tables { #values }

=== "Values of one field"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_values"
    ```

    Prints `[[<Quantity 9.6e-20 J>]]`, `[['0.599']]`, and a `datetime`. Each entry gives
    one value, or a list for repeating sections such as `band_gap`.
    `field.to(u.eV)` returns plain numbers in that unit.

=== "A table"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_table"
    ```

    Prints:

    ```text
    entry_id  entry_type            results.material.chemical_formula_hill  results.method.simulation.program_name  gap_eV
    --------  --------------------  --------------------------------------  --------------------------------------  ----------
    E_relax   GeometryOptimization  Si2                                     VASP
    E_dos     SinglePoint           Si2                                     VASP                                    [0.599185]
    E_wafer   ELNSample
    ```

    Keyword arguments name columns. Empty cells are values the entry does not have.

=== "Export"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_table_export"
    ```

    Prints the `entry_type` column, the first row as a dictionary, and the CSV header.
    `table.to_pandas()` returns a `pandas.DataFrame` when pandas is installed.

## Suggest values { #suggest }

Before you search, NOMAD can complete what you type (`suggestions:read`), as the web
interface's search fields do:

=== "From a field"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_suggest"
    ```

    Prints `['Si']` and `['Si2']`: elements that start with `S`, and Hill formulas that
    start with `si` (case does not matter).

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_suggest_operation"
    ```

    Prints `{'results.material.elements': [], 'results.eln.lab_ids': ['HU-hd-20261120-W-02',
    'HU-hd-20261126-W-03', 'HU-hd-20261121-ANN-02']}`: several fields in one request.

## Count { #count }

```python
--8<-- "tests/snippets/data/test_search.py:search_counts"
```

The example prints `3`, then how many entries have each `entry_type`:
`{'LabSample': 2, 'ELNAnalysis': 1, …, 'XRDScan': 1}`. Both run as one request each, without
transferring entries.

## Beyond the search index { #local }

=== "Filter on archive data"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_where"
    ```

    Prints `['E_relax']`. `where()` runs your function on each entry after the search;
    narrow the search first, because each entry reads its archive sections.

=== "Read sections for many entries"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_prefetch"
    ```

    Prints `E_relax -10.8003 eV` and `E_dos -10.8012 eV` after one archive request.

## Scope { #scope }

=== "One project"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_project"
    ```

    Prints `['E_wafer']` and the counts per `entry_type` in `UPL`. `project.entries`
    has the same methods as `Entries(client=client)`.

=== "Whose data"

    ```python
    --8<-- "tests/snippets/data/test_search.py:search_owner"
    ```

    Prints `1` and `0`. `Entries(client=client)` searches `owner="visible"`: published
    data and your own. `Entries(client=client, owner=...)` takes the other
    [owner values](entries.md#owner).

## The REST request { #rest }

```python
--8<-- "tests/snippets/data/test_search.py:search_rest"
```

The example prints `POST /entries/query` and the JSON body, ready for `curl` or
another tool. `query.query` is only the NOMAD query part.

## Related

- [Typed data](typed-data.md) for the classes used by `of_type()` and the definitions
  behind fields
- [Entries and metadata](entries.md) for NOMAD's query syntax and owner values
- [Python API: queries](api.md#queries)
