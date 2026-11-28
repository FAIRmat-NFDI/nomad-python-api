# Custom schemas and ELN data

NOMAD is not limited to simulations. Labs describe samples, processes, and analyses
with NOMAD's built-in ELN sections (see [Lab data](eln.md)), or with their own
**custom schemas**: definitions of sections and quantities in a schema file that is part
of a project. Data that follows a custom schema lives in an entry's `data` section.

The SDK treats custom schemas like built-in ones:

- **Read:** the SDK reads the schema's definitions from the project and builds a typed
  class for each section, with the schema's units, types, and built-in base sections.
  Nothing has to be installed: the schema stays in NOMAD, so it is always the current one.
- **Describe in Python:** declare the sections you use in your own `schemas.py`. Your
  classes give editor completion and `isinstance` checks, and the SDK checks them
  against NOMAD's schema when it reads data.
- **Write:** create entries from Python objects, change ELN data and save it, and
  publish your `schemas.py` classes as a NOMAD schema.

```mermaid
flowchart LR
    schemas["your schemas.py<br/>class LabSample(CustomSection, EntryData)"] -- "publish()" --> file["schema file in a project<br/>*.archive.json / *.archive.yaml"]
    file -- "NOMAD processes it" --> schema_entry["Schema entry<br/>definitions"]
    schema_entry -- "SDK builds classes" --> cls["LabSample class<br/>units, types, bases"]
    schemas -. "checked against" .-> cls
    data_entry["data entry<br/>data.m_def → schema"] --> cls
    cls -- "create_entry(), save_changes()" --> data_file["*.archive.json in the project"]
```

The examples use project `UPL` ("Si wafer samples"), whose schema and sample are:

=== "schema.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/schema.archive.yaml"
    ```

=== "sample_01.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/sample_01.archive.yaml"
    ```

The sample's `simulation` quantity references the relaxed structure of `E_relax` in
project `UP1`, so the measurement and the simulation are connected.

| Action | Required scope |
| --- | --- |
| Read custom data and schemas | `entries:read`, `uploads:read` |
| Create entries, save changes, publish schemas | `uploads:write` |

## Where schemas come from { #schema-sources }

| Source | Where the definitions live | `m_def` of the data | Typed in the SDK |
| --- | --- | --- | --- |
| A schema file in the same project | A `*.archive.yaml` or `*.archive.json` file with `definitions` | `../upload/raw/schema.archive.yaml#/definitions/section_definitions/0` | Yes, read from the project |
| A schema file in another project | That project's schema file | `../uploads/<upload_id>/raw/…#/definitions/…` | Yes, if you can read that project |
| A built-in NOMAD section | NOMAD itself | Such as `nomad.datamodel.metainfo.eln.ELNSample` | Yes, generated classes |
| An Oasis plugin | Python code installed on the Oasis | The class name, such as `my_lab_plugin.schema.Sample` | By attribute, as the parent's class |

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_setup"
```

## Read data of a custom schema { #read }

=== "Typed values"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_read"
    ```

    Prints:

    ```text
    <LabSample /data: sample_id, mass, anneal_T, simulation>
    Si-W-01 <Quantity 12.5 mg> <Quantity 1173.15 K>
    0.0125 g, annealed at 900 °C
    ```

=== "The definition"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_definition"
    ```

    Prints the section name and its `m_def`, then each quantity with its type and unit,
    as the schema defines them.

=== "References"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_reference"
    ```

    Prints `E_relax /run/0/system/1 ['Si', 'Si']` and `a = 5.43 Å`: the simulated lattice
    constant of the structure the sample is compared with.

The first read of custom data reads the schema entry's definitions once per client
(one request); further entries of the same schema reuse them. Values are stored in the
units the schema defines (here `mass` in mg) and come back as quantities.

## The schemas of a project { #project-schemas }

=== "List and get"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_project_schemas"
    ```

    Prints `['LabSample', 'XRDScan', 'Peak']`, then `True` and the `m_def` that data in `UPL` uses for it.

=== "The files behind the entries"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_files"
    ```

    Prints every file with its entry and type; the schema file is an entry of type
    `Schema`.

=== "The stored schema packages"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_package"
    ```

    Prints `Lab samples | schema.archive.yaml | ['LabSample', 'XRDScan', 'Peak']` and
    `True`: the package found by a definition ID gives the same class. See
    [Look up a schema package](archive.md#schema-package).

=== "describe()"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_custom_class"
    ```

    Prints the section's bases and quantities with types, units, and the schema's
    descriptions; see [Describe a class](discover.md#class).

## Describe the schema in your schemas.py { #schemas-py }

Keep the sections your scripts use in a file of your project, here `schemas.py`, and
import them where you work with the data. This one is complete: three sections, of
which `XRDScan` references a `LabSample` and contains a list of `Peak` subsections, with
units, allowed values, a time, and two `normalize()` methods:

```python title="schemas.py"
--8<-- "tests/snippets/data/fixtures/lab_schemas.py"
```

| Part of the file | Becomes in NOMAD |
| --- | --- |
| `class LabSample(CustomSection, data.EntryData)` | A section that can be an entry's `data`; it extends the built-in `EntryData` |
| `class Peak(CustomSection)` | A section that lives inside another one |
| `peaks: list[Peak]` | A repeating subsection of `XRDScan` |
| `sample: Ref[LabSample]`, `simulation: Ref[runschema.System]` | References to a section of your schema, or to a built-in one in any project |
| `mass: Annotated[Quantity, unit("mg")]` | A quantity stored in milligrams; any mass unit can be passed |
| `method: Literal["XRD", "GIXRD"]` | A quantity with allowed values |
| `def normalize(self)` | Nothing: it runs in your script, before upload (see [Fill derived values](#normalize)) |

| Annotation | Means |
| --- | --- |
| `str`, `int`, `float`, `bool`, `datetime` | A quantity of that type |
| `Annotated[Quantity, unit("mg")]` | A quantity with a unit |
| `Literal["XRD", "GIXRD"]` | A quantity with allowed values |
| `Ref[runschema.System]`, `Ref[LabSample]` | A reference to a section |
| `Peak`, `list[Peak]` | A subsection, or a repeating subsection |
| `list[str]`, `list[Annotated[Quantity, unit("eV")]]` | An array quantity |
| Base classes from `nomad_python_api.models` | The built-in sections the section extends, such as `data.EntryData` |

| `def normalize(self)` | Fills derived values before `create_entry()` or `save_changes()` uploads the data |

The class name is the section name; pass `name="..."` to use another one.

=== "isinstance and types"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_class"
    ```

    Prints `True schemas` and `12.5`: the data is an instance of your class, and your
    editor knows the types of its quantities.

=== "Find entries of your class"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_of_type"
    ```

    Prints `E_sample Si-W-01 12.5 mg` and `E_sample3 Si-W-03 11.8 mg`. `of_type()` takes your class like any
    [typed class](typed-data.md).

=== "Without your class"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_find"
    ```

    Prints `Si-W-01 12.5 mg` and `Si-W-03 11.8 mg`. Custom data is typed from the project's schema even
    without a `schemas.py`.

### When the schema changes { #drift }

Your classes are checked against the schema NOMAD has, the first time data of that
section is read:

=== "Mismatch"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_drift"
    ```

    Prints `LabSample does not match its schema in NOMAD: 'mass' has unit milligram in the
    schema, not a unit like kelvin; 'thickness' is not in the schema`. Units only need
    the same dimension: `unit("g")` for a schema in `mg` is fine.

=== "Warn instead"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_drift_warning"
    ```

    Prints `Si-W-01`, then the warning. `strict=False` is useful while a schema is
    being changed.

Quantities the schema has but your class leaves out are fine; declare only what your
scripts use.

## Create entries { #create }

`project.create_entry()` writes data to an `.archive.json` file in the project; NOMAD
processes it into an entry, which the call returns. The data is built by calling a
class with keyword arguments.

=== "Publish from schemas.py"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_publish"
    ```

    Prints `['LabSample', 'Peak', 'XRDScan']`. `publish()` writes your classes as NOMAD
    definitions to `lab.archive.json`; publish classes that refer to each other in one
    call.

=== "Create from your class"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create"
    ```

    Prints the new data, then `<Entry E_UP2_sample_03> | Si-W-03 <Quantity 13.1 mg> |
    E_relax`. Quantities are converted to the schema's units; a section passed as a
    reference is stored as a reference to it.

=== "Subsections and references"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_nested"
    ```

    Prints `XRD 2026-11-25 ['28.44°', '47.30°']` and `Si-W-03`. `folder=` puts the file
    into a folder, which is created if needed.

=== "With a built-in ELN section"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_builtin"
    ```

    Prints `ELNSample | Si wafer W-04 | HU-hd-20261127-W-04`. Built-in sections need no
    schema file.

`create_entry()` finds the schema of your class among the project's schemas; pass
`m_def=` to use a schema from elsewhere. Unknown names, values not allowed by the
schema, and quantities without a unit given with one raise errors before anything is
sent.

## Fill derived values: normalize() { #normalize }

A class's `normalize()` runs in your script, on every section of the data, the
subsections first: here each `Peak` checks its intensity, then `XRDScan` sets the
wavelength, computes each peak's d-spacing with Bragg's law, and counts the peaks.
`create_entry()` and `entry.save_changes()` call it before they upload anything.

=== "On create"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_normalize"
    ```

    Prints `<Quantity 1.5406 Å> 2`, then `['3.1358 Å', '1.9202 Å']`: the Si(111) and
    Si(220) spacings, stored in the entry.

=== "Rejected data"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_normalize_rejects"
    ```

    Prints `Peak at <Quantity 28.44 deg>: intensity cannot be negative.` and `False`:
    nothing was uploaded.

=== "On save"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_normalize_save"
    ```

    Prints `3.1401 Å`: the changed position gave a new d-spacing in the same upload.

NOMAD runs normalizers only from plugins installed on the deployment; a schema
file in a project holds no code. `normalize()` therefore covers values your
scripts can compute. Plugin sections compute theirs on the server; see
[Oasis plugins](plugins.md).

## Build on a schema in another module { #inherit }

A subclass inherits every quantity, subsection, reference, and `normalize()` of its
base, and adds its own. Keep shared sections in one `schemas.py` and build on them
elsewhere:

```python title="my_lab.py"
--8<-- "tests/snippets/data/fixtures/my_lab.py"
```

=== "Publish"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_inherit_publish"
    ```

    Prints `['LabSample', 'Peak', 'XRDScan', 'AnnealedSample', 'GrazingXRDScan']`, then:

    ```text
    AnnealedSample (section)
      A sample after a furnace anneal.
      extends  LabSample, EntryData, ArchiveSection
      Quantities (6)
        sample_id    str
        mass         float [mg]
        anneal_T     float [kelvin]
        simulation   reference → System
        anneal_time  float [minute]
        atmosphere   enum
    ```

    Publish the bases with the classes that extend them; NOMAD stores `AnnealedSample`
    as a section that extends `LabSample`.

=== "Create, read, search"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_inherit_use"
    ```

    Prints `True <Quantity 30.0 min> <Quantity 4.2 mg>`, `GIXRD 1 Si-F-05`, and
    `['E_UP2_film_05']`: the film is a `LabSample`, the scan set its method in
    `GrazingXRDScan.normalize()` after `XRDScan.normalize()` counted its peaks, and the
    search finds the new class.

## Upload a schema file { #upload-schema }

A schema is a raw file: a `*.archive.yaml` or `*.archive.json` file with `definitions`,
such as `schema.archive.yaml` above. Upload it like any other file, with the data that
uses it or later; NOMAD processes it into a `Schema` entry, exactly as when you drop it
into the web interface.

=== "With a new project"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_upload_files"
    ```

    Prints `['LabSample', 'XRDScan', 'Peak']`, then `sample_01.archive.yaml LabSample` and
    `schema.archive.yaml Schema`: the sample is typed from the schema uploaded with it.

=== "Into an existing project"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_add_schema_file"
    ```

    Prints the sections and the `m_def` that data in this project uses for `LabSample`.

`project.schemas` adds what a file upload cannot: it lists and builds the classes of a
project's schemas, `publish()` writes your `schemas.py` classes as such a file, and the
SDK forgets its cached classes when a schema changes.

## Change and save ELN data { #edit }

=== "Change and save"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_edit"
    ```

    Prints the pending changes, `{'/data/mass': 12.9, '/data/anneal_T': 1223.15}`, then
    `<Quantity 12.9 mg> <Quantity 1223.15 K> {}` after NOMAD has processed the file.

=== "What can be changed"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_edit_rules"
    ```

    Prints why each change is refused: parsed data is read-only, `thickness` is not in
    the schema, and `sample_01.archive.yaml` is a YAML file.

Assigning to a quantity or subsection of `entry.data` records the change;
`entry.save_changes()` reads the entry's mainfile, applies the changes, uploads it again,
and waits for processing. This works for `.archive.json` mainfiles, which the web
interface's ELN and `create_entry()` write. Change other files and upload them with
[`upload_files()`](raw-files.md#upload). Saving replaces the file as it is at that
moment; changes someone else made to the same file in between are overwritten.

## Oasis deployments { #oasis }

An Oasis reads and writes custom data the same way as NOMAD Central; only the endpoint
differs (see [Connect to an Oasis](../identity/sign-in.md#connect-to-an-oasis)).
Sections that an Oasis's plugins install are typed too, from the Oasis's own
definitions; your classes for them, and your schemas that extend them, work as above.
See [Oasis plugins](plugins.md). References are only valid on the deployment that
issued them.

## Related

- [Typed data](typed-data.md) for the built-in classes your sections extend
- [Lab data](eln.md) for the built-in ELN sections
- [Oasis plugins](plugins.md) for sections a deployment installs
- [Python API: custom schemas](api.md#custom-schemas)
