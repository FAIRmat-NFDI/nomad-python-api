# Navigate archive data

An entry's archive is a tree of **sections** (such as `run`, `system`, `calculation`)
and **quantities** (such as `energy`, `positions`, `labels`). With the data objects you
walk that tree with attributes, exactly as the names appear in NOMAD's schemas and in
the archive browser of the web interface:

```python
entry.run[0].system[-1].atoms.positions.angstrom
```

Each step returns an object you can keep, inspect, and continue from. Values with a
unit come back as [quantities](units.md) you can convert, and references between
sections, entries, and projects resolve to the section they point to. This is the
core of the SDK: you write the path you see in NOMAD and get typed values back,
without building `required` queries or walking JSON by hand.

The examples read entry `E_relax`, a VASP geometry optimisation of silicon. Its
archive, shortened, is:

??? example "Archive of `E_relax` (shortened)"

    ```json
    --8<-- "tests/snippets/data/fixtures/si_vasp/archive_E_relax.json"
    ```

| Action | Required scope |
| --- | --- |
| Read archive data | `entries:read` |

## Before you start { #setup }

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_archive_objects.py:nav_setup"
```

`Entry("E_relax", client=client)` sends no request. Any [entry form](entries.md#entry-forms)
works, for example `project["relax/vasprun.xml"].entry`.

## Read a value { #read }

All forms below read the program name, `VASP`:

=== "Attributes"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_read_attributes"
    ```

    The usual form. Tab completion in notebooks and editors lists the names present in
    each section.

=== "Path"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_read_path"
    ```

    The path as it appears in references and in the web interface's archive browser.
    Negative indices such as `calculation/-1` count from the end.

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_read_reference"
    ```

    A portable [reference](#portable-references) into the archive, for example saved by an
    earlier script.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_read_operation_rest_json"
    ```

    The operation takes an [`A` selection](archive.md#read-part) and returns NOMAD's
    plain JSON.

Steps chain, and each step is an object:

```python
--8<-- "tests/snippets/data/test_archive_objects.py:nav_chain"
```

The example prints `-10.800 eV` and `['Si', 'Si']`: the final energy of the
relaxation, and the atoms of the structure that calculation used.

## What each step returns { #types }

| You read | You get | Example |
| --- | --- | --- |
| A section | The [typed class](typed-data.md) of its definition, a `Section` | `entry.run[0].program` is a `runschema.Program` |
| A repeating section | `SectionList`: index, slice, iterate, `len()` | `entry.run[0].calculation` |
| A quantity with a unit | [`Quantity`](units.md): `.eV`, `.angstrom`, `.to(u.meV)`, `.magnitude` | `calculation.energy.total.value` |
| A reference | `ArchiveReference`: the stored text, plus `.resolve()` | `calculation.system_ref` |
| A datetime | `datetime.datetime` | `entry.data.datetime` of an ELN entry |
| Any other quantity | The plain value: `str`, `int`, `float`, `bool`, or a list | `calculation.n_scf_iterations` |
| A defined name the archive leaves out | `None`, or an empty list for repeating subsections | `calculation.stress` |

The names are NOMAD's own: `run`, `workflow2`, `results`, `m_def`, and every schema
name stay exactly as in the archive. The SDK's own helpers start with `m_`, as in
NOMAD's metainfo, so they never hide a schema name.

## Explore a section { #explore }

=== "Inspect"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_explore"
    ```

    Prints:

    ```text
    <Calculation /run/0/calculation/1: system_ref, method_ref, energy, n_scf_iterations, forces>
    ['system_ref', 'method_ref', 'energy', 'n_scf_iterations', 'forces']
    /run/0/calculation/1
    <Run /run/0: program, method, system, calculation>
    ```

=== "As plain data"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_to_dict"
    ```

    Prints `{'name': 'VASP', 'version': '6.4.2'}`. `m_to_dict()` returns a copy with the
    values exactly as stored, in the units of their definitions.

=== "A name that is not there"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_missing"
    ```

    Prints `None`, then `Program section /run/0/program has no 'versoin'. Did you mean
    version, version_internal?` The schema defines `compilation_host`, so it reads as
    `None` when the parser did not fill it; a name the schema does not define is an
    error that suggests close names.

| Helper | Returns |
| --- | --- |
| `m_keys()` | The names present in the section |
| `m_path()` | The section's path, such as `/run/0/calculation/1` |
| `m_parent` | The containing section; `None` for the archive itself |
| `m_entry` | The `Entry` the section belongs to |
| `m_resolve(path)` | The section or value at a relative path, or an absolute one starting with `/` |
| `m_reference` | A portable `nomad:` reference to this section |
| `m_to_dict()` | A plain copy of the section's data |
| `m_definition` | The NOMAD definition: quantities with types, units, shapes, descriptions; see [Typed data](typed-data.md#schema) |

## Repeating sections { #lists }

```python
--8<-- "tests/snippets/data/test_archive_objects.py:nav_lists"
```

The example prints:

```text
<SectionList /run/0/calculation: 2 sections> 2
/run/0/calculation/0 18
/run/0/calculation/1 7
/run/0/calculation/1
[18]
```

`[-1]` is the last section, which for `calculation` is the final step and for `system`
the final structure. Paths always show the position counted from the start.

## Values with units { #units }

NOMAD stores each number in the unit of its definition (SI for the built-in simulation
quantities); the unit belongs to the schema.

=== "Convert"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_units"
    ```

    Prints `<Quantity -1.7304e-18 J>`, `-10.8003 eV | -0.39690 Ha`, and `True`.
    Comparisons and arithmetic take the units into account.

=== "Arrays"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_units_arrays"
    ```

    Prints `[[0.0, 0.0, 0.0], [1.3575, 1.3575, 1.3575]]` and `[0.0, 2.715, 2.715]`.
    Nested lists convert element by element.

=== "Plain numbers"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_units_plain"
    ```

    Prints `7` and `-1.7304e-18`. Counts have no unit; `.magnitude` gives the stored
    number of a quantity.

!!! info "Which quantities carry units"
    Every quantity whose definition has a unit comes back as a quantity: 803 quantities
    across the built-in, ELN, and simulation schemas, and every quantity with a unit in a
    [custom schema](custom-schemas.md) of a project. Only sections whose definition the
    SDK cannot find, such as Oasis plugins not bundled here, return the stored number.

## Follow references { #references }

Sections point to each other: a calculation to its structure, a workflow step to its
input. A reference is the stored text, and `resolve()` returns the section it points to.

```python
--8<-- "tests/snippets/data/test_archive_objects.py:nav_reference"
```

The example prints `#/run/0/system/1` and `/run/0/system/1 ['Si', 'Si']`.

References may also point into other entries of the same project, or into other
projects. `resolve()` follows them and loads what is needed. See
[Workflows](workflows.md#reference-forms) for all forms NOMAD writes.

### Portable references { #portable-references }

`m_reference` names a section by project, entry, and path. Store it, send it to
another job, and resolve it with any client on the same deployment:

```python
--8<-- "tests/snippets/data/test_archive_objects.py:nav_reference_portable"
```

The example prints `nomad:/uploads/UP1/archive/E_relax#/run/0/system/1` and `True`.

## Who refers to what { #relationships }

References go one way in the archive: an analysis points at the sample it used. NOMAD
indexes every reference, so the SDK can also go **backward**, from the sample to every
entry that uses it, with one search:

=== "Entries that reference this one"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_referenced_by"
    ```

    Prints `E_workflow Workflow UPW`, `E_analysis ELNAnalysis UPL`,
    `E_sample LabSample UPL`, and `E_sample3 LabSample UPL`: a workflow, a lab analysis,
    and two samples, from two other projects, all use the relaxation.

=== "References to one section"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_section_referenced_by"
    ```

    Prints `['E_workflow', 'E_analysis', 'E_sample', 'E_sample3']` for the relaxed structure and
    `['E_workflow']` for the input structure.

=== "What an entry refers to"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_refers_to"
    ```

    Prints `[<Entry E_anneal>, <Entry E_relax>]` and `['E_relax', 'E_dos']`. Read from
    the entry's metadata; the targets are read only when you use them.

=== "Narrow it down"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_referenced_by_filter"
    ```

    Prints `['E_analysis'] 1`. `referenced_by()` is a [query](search.md): filter,
    count, sort, or build a table from it.

| Call | Gives | Requests |
| --- | --- | --- |
| `entry.referenced_by(owner="visible")` | An `EntryQuery` of entries that reference the entry | One search when used |
| `section.referenced_by()` | The same, only references to that section's path | One search when used |
| `entry.refers_to()` | The entries the entry's archive references | None beyond the entry's metadata |
| `reference.resolve()` | The section one stored reference points to | Reads that entry's section once |

Backward searches see only entries you may read (`owner`, as in [search](search.md#scope)).

## How data is loaded { #loading }

The archive is read in **top-level sections**: the first use of `entry.run` reads the
whole `run` section in one request, and everything inside it is then in memory.

=== "On first use"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_lazy"
    ```

    Prints `<Archive of entry E_relax: loaded nothing yet>`, then
    `<Archive of entry E_relax: loaded run>`. One request was sent.

=== "Several sections at once"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_prefetch"
    ```

    Prints `True Si2` after a single request.

=== "The whole archive"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_prefetch_all"
    ```

    Prints `['metadata', 'results', 'run', 'workflow2']`.

=== "Many entries"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_prefetch_project"
    ```

    Prints `E_dos SinglePoint` and `E_workflow Workflow`. One request reads `results`
    for a page of entries, instead of one request per entry.

=== "Sections an entry does not have"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:nav_absent"
    ```

    Prints `False` and `Entry E_relax has no 'data' section in its archive.` NOMAD is
    asked once; the answer is remembered.

| Shortcut on `Entry` | Same as | Typical content |
| --- | --- | --- |
| `entry.run` | `entry.archive.run` | Simulation runs: program, method, system, calculation |
| `entry.results` | `entry.archive.results` | NOMAD's code-independent summary |
| `entry.workflow2` | `entry.archive.workflow2` | The workflow: tasks, inputs, outputs, results |
| `entry.data` | `entry.archive.data` | ELN and custom-schema data |
| `entry.archive.<name>` | — | Any other top-level section, such as `metadata` |

`entry.metadata` is the entry's [searchable metadata](entries.md); the archive's own
`metadata` section is `entry.archive.metadata`. `entry.refresh()` forgets loaded
sections. Archive reads accept up to 32 MiB per section request; for larger archives,
select branches with [archive queries](archive.md).

## Related

- [Simulation data](simulation.md): structures, energies, forces, band gaps, and DOS
- [Typed data](typed-data.md): the classes, `isinstance`, and the schema from Python
- [Workflows](workflows.md): tasks, inputs, and outputs across entries
- [Lab data](eln.md): ELN samples, processes, and analyses
- [Custom schemas and ELN data](custom-schemas.md): `entry.data` of your own schemas
- [Python API: archive data](api.md#archive-sections)
