# Custom schemas and ELN data

## Summary

Custom schemas describe institute, instrument, sample, and ELN data that NOMAD's core
does not define. You define them as ordinary NOMAD classes, write them into a project
as a **schema file**, and **inject** them when you create or read entries. The SDK
checks every write against the injected schema before anything is uploaded, and reports
NOMAD's own message if processing fails. It never executes Python received from a
deployment. Background: [Foundation and your models](typed-data.md). Every way to pass a
schema — a class, an ID, an entry, a plugin — and when to use which:
[Using schemas: every case](using-schemas.md).

| Task | Call |
| --- | --- |
| Write a schema file from Python classes | `lab = project.schemas.create(LabSample, file_name="lab_schema", format=ArchiveFormat.YAML)` |
| Upload an existing schema file | `lab = project.schemas.upload("lab_schema.archive.yaml")` |
| Check how NOMAD processed it | `lab.status()` |
| Create an entry with your schema | `Entry.create(project=project, data=LabSample(...), schema=lab, file_name="s5")` |
| Create an entry from plain values | `Entry.create(project=project, data={...}, schema=ELNSample, file_name="w5")` |
| Schema and data in one file | `Entry.create(..., schema="embed", file_name="s6")` |
| Read with an expected class | `Entry.get(entry_id, client=client, schema=LabSample)` |
| Change data and save | `entry.data.mass = 11.0`, then `entry.save_changes()` |
| Find a schema from anywhere | `client.data.schema_package(definition_id / entry / project + path / reference)` |
| Use someone else's schema | `package.to_module("lab_zeiss.py")`, then `schema=LabZeiss` |
| Re-run a script on purpose | `Entry.create(..., replace_existing=True)` |

```bash
pip install "nomad-python-api[core]"     # or [data] for Central's simulation schemas
```

## Define a schema class { #define }

Use NOMAD's Metainfo building blocks. The file name is arbitrary; NOMAD stores the
class definition.

```python
from nomad.datamodel.data import EntryData
from nomad.metainfo import Quantity, Section

--8<-- "tests/snippets/data/test_custom_schemas.py:custom_definition"
```

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_native"
```

Classes that go into an entry's `data` must derive from `EntryData` — directly, or
through a NOMAD concept such as `CompositeSystem` or `Measurement`
([build on NOMAD's concepts](typed-data.md#concepts)).

## Write the schema into the project { #create-schema }

=== "From Python classes"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_schema"
    ```

    Output:

    ```text
    ProcessingStatus(status='SUCCESS', errors=())
    ['LabSample']
    ```

    `file_name` may be bare: the SDK adds `.archive.yaml` for `ArchiveFormat.YAML` and
    `.archive.json` otherwise (the default). A full name such as
    `"laboratory_schema.archive.yaml"` works too.

=== "Upload an existing schema file"

    ```python
    lab = project.schemas.upload("laboratory_schema.archive.yaml")
    print(lab.status())
    ```

    Use this when the schema is maintained as NOMAD YAML/JSON. NOMAD reads files named
    `*.archive.yaml` or `*.archive.json`.

`create()` and `upload()` wait for NOMAD and raise `ProcessingFailedError` if it cannot
process the file. The returned package lists the classes NOMAD stored.

## Create entries { #create-entry }

=== "Your class, your schema"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_entry"
    ```

    Output:

    ```text
    sample_003.archive.json
    sample-003 10.2 milligram
    ```

    `schema=lab` checks your local `LabSample` against the class NOMAD stored (field by
    field) and writes a reference to the schema file, so NOMAD types the entry.

=== "Plain values"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_dict"
    ```

    Output:

    ```text
    ELNSample W-05
    ```

    Every key is checked against the schema before upload — useful for rows from a CSV
    or a spreadsheet.

=== "Schema in the same file"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_embed"
    ```

    Output:

    ```text
    sample_006.archive.yaml
    sample-006
    ```

    The class definition is written next to the data (`definitions:` + `data:`). Good
    for a one-off entry; for many entries, write the schema once with
    `schemas.create()`.

=== "Chained form"

    ```python
    entry = project.create_entry(
        LabSample(sample_id="sample-003", mass=10.2),
        schema=lab,
        file_name="sample_003",
    )
    ```

    The same call as `Entry.create(project=project, ...)`.

Classes from nomad-lab (`ELNSample`) or an installed plugin need no schema file: NOMAD
finds them by name. A class defined only in your script needs `schema=` (a schema
package or `"embed"`); otherwise `create_entry` raises before uploading.

## Read entries { #read }

=== "Expected class"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_get"
    ```

    Output:

    ```text
    W-07
    ```

=== "Any class"

    ```python
    entry = Entry("ENTRY_ID", client=client)
    print(entry.data.m_def.qualified_name())
    ```

=== "Known path"

    ```python
    sample_id = entry.at("#/data/sample_id")
    ```

    Works even when the schema is not installed locally (then `data` is a mapping).

If the schema is not available locally, `data` is a plain mapping and an
`UntypedDataWarning` says what to install:

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_unknown"
```

## Schemas from other users and projects { #other-schemas }

Any schema file you can read can type your entries — a published project's (readable by
everyone) or one shared with you. Prefer published schemas for anything shared: an
unpublished schema file can still be changed or deleted by its owner.

### Find the schema, from wherever you start { #find-schema }

`client.data.schema_package(...)` accepts every way to a schema and always gives the same
schema package:

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_resolve"
```

Output:

```text
UP1 lab_zeiss.archive.json ['LabZeiss']
UP1 lab_zeiss.archive.json ['LabZeiss']
UP1 lab_zeiss.archive.json ['LabZeiss']
UP1 lab_zeiss.archive.json ['LabZeiss']
UP1 lab_zeiss.archive.json ['LabZeiss']
UP1 lab_zeiss.archive.json ['LabZeiss']
```

A definition ID is found through NOMAD's search index (`/metainfo` does not serve every
schema file's IDs). Starting from an entry you are looking at is often the easiest: it
gives the schema that entry's data uses.

### Generate a module once, then pass the class { #schema-module }

=== "Python"

    ```python
    --8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_module"
    ```

=== "Command line"

    ```bash
    export NOMAD_PAT=...        # never on the command line
    nomad-api schema generate --definition-id 9f1e2d3c… --output lab_zeiss_module.py
    nomad-api schema generate --entry E_xrd --output lab_zeiss_module.py
    nomad-api schema generate --project UP1 --path lab_zeiss.archive.json --output lab_zeiss_module.py
    nomad-api schema generate --reference "../uploads/UP1/raw/lab_zeiss.archive.json#/definitions/section_definitions/0" \
        --output lab_zeiss_module.py
    ```

=== "Per-user cache"

    ```bash
    nomad-api schema generate --definition-id 9f1e2d3c… --cache      # → nomad_schemas.<name>
    ```

    Writes to your per-user schema cache and, after asking, makes `nomad_schemas`
    importable in every new Python process of the environment
    (`nomad_python_api.schema_tools.enable_schema_cache(permanent=True)` in Python):
    `from nomad_schemas.lab_zeiss import LabZeiss`.

The module contains only the schema's definitions — no code from the deployment — and
records where each class came from. Pass the class; the SDK finds the stored schema:

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_inject"
```

Output:

```text
UP1 lab_zeiss.archive.json
C-1 95.0 nanometer
['UP1', 'UPL']
```

The new entry in your project `UPL` references the schema file in `UP1`
(`../uploads/UP1/raw/lab_zeiss.archive.json#/definitions/section_definitions/0`). If the
schema has changed since the module was generated, `Entry.get(..., schema=LabZeiss)` raises
`SchemaMismatchError` listing the differences and asking you to generate the module again.

### The same class name in two projects { #same-name }

Two users can both call their class `LabZeiss`; entries never mix them up, because each
entry references its schema *file*. Search by class, not by name: NOMAD indexes a schema
file's class as `entry_id:<schema entry>.LabZeiss`, so `of_type` finds only that schema's
entries, while a search for the name `LabZeiss` would match both users'.

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_two_users"
```

Output:

```text
['UP1']
```

Within one project, two schema files defining the same name make
`project.schemas["LabZeiss"]` raise `LookupError` naming both files.

## Re-running a script { #rerun }

Writing a file that already exists raises `FileExistsError` instead of replacing someone's
work (for example edits made in NOMAD's ELN). Pass `replace_existing=True` to replace it on
purpose; NOMAD then reprocesses it as the same entry.

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_replace"
```

Output:

```text
wafer_w11.archive.json already exists in project UP1. Pass replace_existing=True to replace it (NOMAD then reprocesses it as the same entry).
Wafer W-11 (rerun)
```

`schemas.create()` and `schemas.upload()` behave the same way.

## Checks before writing { #errors }

The schema is the contract. These all raise before anything is uploaded.

=== "Misspelled field"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_errors_typo"
    ```

    Output:

    ```text
    ELNSample does not match its schema in NOMAD: ELNSample.lab_idd: no such field (did you mean 'lab_id'?)
    ```

=== "Wrong type"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_errors_type"
    ```

    Output:

    ```text
    LabSample does not match its schema in NOMAD: LabSample.mass: expects float, got str 'heavy'
    ```

    Values in a dict are checked strictly: `"12.5"` for a number or `42` for text also
    raise. Pass `strict=False` to accept NOMAD's conversions, for example for CSV text.

=== "Misspelled attribute"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_errors_attribute"
    ```

    Output:

    ```text
    LabSample does not match its schema in NOMAD: LabSample.masss: no such field in LabSample (did you mean 'mass'?)
    ```

    nomad-lab would silently leave `masss` out of the file. Misspelled *constructor*
    arguments (`LabSample(masss=2)`) are dropped by nomad-lab before the SDK sees them;
    pass a dict with `schema=` to have those checked too.

=== "NOMAD cannot process it"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_errors_processing"
    ```

    Output:

    ```text
    NOMAD could not process drafts/broken.archive.json: Archive contains definitions that have validation errors
    ```

| Situation | Result |
| --- | --- |
| Unknown field (dict key or attribute) | `SchemaMismatchError` with a suggestion |
| Wrong type in a dict (strict) | `SchemaMismatchError` |
| Incompatible unit (`3 * u.kelvin` for a length) | `SchemaMismatchError` |
| Class not derived from `EntryData` for `data` | `SchemaMismatchError` |
| Local class differs from the stored schema | `SchemaMismatchError` listing the differing fields |
| Class NOMAD cannot find (script-only, no `schema=`) | `ValueError` before upload |
| Two schema files define the same class name | `LookupError` naming both files |
| The file already exists | `FileExistsError`; pass `replace_existing=True` to replace it |
| A generated module's schema has changed | `SchemaMismatchError` asking to generate it again |
| NOMAD's processing failed | `ProcessingFailedError` with NOMAD's messages; the file stays |
| Reading with the wrong expected class | `DataModelMismatchError` |

## Edit data { #edit }

=== "Archive files (`.archive.json`, `.archive.yaml`)"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_edit"
    ```

    `save_changes()` checks the data, rewrites the file in its own format, keeps its
    `m_def`, and waits for NOMAD to reprocess it.

=== "Parser-produced files"

    Edit the original scientific file, upload it again, and let the parser rebuild the
    archive. Parsed values are outputs, not an editable source.

## Inspect stored schema packages { #stored-package }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_package"
```

| Starting point | Call | Useful when |
| --- | --- | --- |
| Project | `project.schemas.names()` | List the classes its schema files define |
| Project | `project.schemas.packages` | The schema files, with `status()`, `sections`, `describe()` |
| Known name | `project.schemas["LabSample"]` | The class NOMAD stored |
| Known class or name | `project.schemas.reference(...)` | The `m_def` reference to it |
| Definition ID | `SchemaPackage(id, client=client)` | Open a package from indexed metadata |

Entries whose file holds both `definitions:` and `data:` (`schema="embed"`) are typed by
their data class; their schema is that entry's `entry.definitions`.

## Normalize and inherit { #normalize-inherit }

Inheritance is ordinary NOMAD inheritance:

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_inheritance"
```

Run normalizers locally when you want their results before uploading:

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_inherit_normalize"
```

NOMAD runs normalizers on the server only for plugins installed there; a schema file
carries definitions, not code.

## Relationships { #relationships }

| Direction | Example | SDK help |
| --- | --- | --- |
| Down to a subsection | `measurement.peaks[0]` | Attribute and index access |
| Up to the container | `entry.context(peak).parent.value` | Keeps the native object |
| Forward reference | `measurement.sample.name` | Loads only the target's section |
| Backward reference | `entry.context(sample).referenced_by()` | An indexed, lazy query |
| Show where it sits | `show_path(peak)` | Path, classes, references |

A reference to another entry's section (`sample=sample_entry.data`) is written as
`../upload/archive/<id>#/data`. See [Navigate relationships and references](navigation.md).

## Central and Oasis { #deployment-cases }

| Case | On your machine | Result |
| --- | --- | --- |
| NOMAD classes (ELN, base sections) | `[core]` | Native classes |
| Central simulation schemas | `[data]` | Native classes |
| Project schema file | Nothing extra; read from the project | Native classes built from the file |
| Oasis plugin | The plugin, in the deployment's version | Native plugin classes |
| Plugin missing locally | — | Mapping and `UntypedDataWarning` |

Continue with [Central and Oasis plugins](plugins.md) for plugin installation and
version checks.

!!! danger "Remote code is never executed"

    Archive JSON and schema metadata are data. Reading them never downloads or imports
    Python from Central or an Oasis.

## Related

- [Foundation and your models](typed-data.md)
- [Schemas, parsers, and Python imports](schemas-parsers.md)
- [Central and Oasis plugins](plugins.md)
- [Data Python API](api.md#custom-schemas)
