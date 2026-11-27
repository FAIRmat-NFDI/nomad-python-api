# Custom schemas and ELN data

NOMAD is not limited to simulations. Labs describe samples, processes, and analyses
with NOMAD's built-in ELN sections (see [Lab data](eln.md)), or with their own
**custom schemas**, and fill them in the web interface's electronic
lab notebook (ELN) or with YAML and JSON files. The data lives in the entry's `data`
section, and the SDK reads it like any other archive section: attribute by attribute,
with references followed across projects.

The examples use project `UPL` ("Si wafer samples"):

??? example "schema.archive.yaml: the custom schema"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/schema.archive.yaml"
    ```

??? example "sample_01.archive.yaml: one sample, entry `E_sample`"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/sample_01.archive.yaml"
    ```

The sample's `simulation` quantity references the relaxed structure of `E_relax` in
project `UP1`, so the measurement and the simulation are connected.

## Where schemas come from { #schema-sources }

| Source | Where the definitions live | `m_def` of the data looks like |
| --- | --- | --- |
| A schema file in a project | A `*.schema.archive.yaml` or `*.archive.yaml` file you upload | `../upload/raw/schema.archive.yaml#/definitions/section_definitions/0` |
| A schema published in another project | That project's schema file | `../uploads/<upload_id>/raw/…#/definitions/…` |
| An Oasis plugin | Python code installed on the NOMAD Oasis | The class name, such as `my_lab_plugin.schema.Sample` |
| A built-in NOMAD schema | NOMAD itself | Such as `nomad.datamodel.metainfo.eln.ElnBaseSection` |

In every case the SDK reads `entry.data` the same way. Custom schemas never need to be
installed on your computer: their definitions stay in NOMAD, together with the data.

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_setup"
```

## Read ELN data { #read }

=== "Attributes"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_read"
    ```

    Prints `<EntryData /data: sample_id, mass, anneal_T, simulation>` and
    `Si-W-01 1173.15`. The names are the ones your schema defines; the SDK knows the
    section only as `EntryData` until custom schemas are typed.

=== "Plain data"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_read_keys"
    ```

    Prints `Si-W-01 ['anneal_T', 'm_def', 'mass', 'sample_id', 'simulation']`.

## Units of custom quantities { #units }

NOMAD stores custom quantities in SI units too: the schema's `mass` is in `mg`, so the
archive holds `1.25e-05` kg. Until typed custom schemas are available, wrap such values
with the SI unit:

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_units"
```

The example prints `12.5 mg, annealed at 900 °C`.

## Find the definition { #definition }

=== "The schema file"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_definition"
    ```

    Prints the `m_def` reference, then
    `<RawFile UPL:schema.archive.yaml 536 B> | definitions:`.

=== "The stored schema package"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_package"
    ```

    Prints each quantity with its unit (`mass       milligram`, `anneal_T   kelvin`).
    NOMAD serves processed schemas by the ID of a section definition; see
    [Look up a schema package](archive.md#schema-package).

## Follow references to other data { #references }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_reference"
```

The example prints `E_relax /run/0/system/1 ['Si', 'Si']` and `a = 5.43 Å`: the
simulated lattice constant of the structure the sample is compared with.

## Find all samples of a schema { #find }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_find"
```

The example prints `Si-W-01 12.5 mg`. `entry_type` is the section name of the data.

## The files behind the entries { #files }

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_files"
```

The example prints one line per file: each `*.archive.yaml` with data is an entry
(`sample_01.archive.yaml → E_sample`, …), and `schema.archive.yaml → schema file`.

## Oasis deployments { #oasis }

An Oasis reads data the same way as NOMAD Central; only the endpoint differs (see
[Connect to an Oasis](../identity/sign-in.md#connect-to-an-oasis)). Oasis plugins add
schemas as Python classes on the server. Their data appears under `entry.data` with the
plugin's names, and `m_def` names the class. References between Oasis entries resolve
on that Oasis; references are only valid on the deployment that issued them.

!!! info "Typed custom schemas are coming"
    Today, custom data is read by attribute without type checks, and units come back
    as stored SI numbers. Next, you will be able to describe a schema once in a
    `schemas.py` file of your project (or use a plugin's classes) and read entries as
    typed objects, with the schema's units, validation, and editor completion:
    `project.schemas`, `entries.of_type(LabSample)`, `create_entry(...)`, and
    `save_changes()` for ELN data.
