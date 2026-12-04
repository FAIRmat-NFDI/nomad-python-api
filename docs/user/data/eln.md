# ELN data

## Summary

ELN entries store samples, instruments, processes, measurements, and related
laboratory information. They use the same archive, schema, subsection, reference,
unit, and navigation mechanisms as simulation data.

| ELN source | Local representation |
| --- | --- |
| NOMAD built-in ELN schema | Native `nomad.datamodel.metainfo.eln` class |
| Installed Central/Oasis plugin | Native plugin class |
| Processed project schema | Project-created native class when resolvable |
| Unavailable deployment schema | Explicit mapping fallback |

## Examples { #examples }

### Construct built-in ELN data

```python
--8<-- "tests/snippets/data/test_eln.py:eln_builtin"
```

This constructs data locally. It does not create an entry until it is passed to
`Entry.create(...)` (or `project.create_entry(...)`). The ELN classes are NOMAD concepts,
installed with nomad-lab (`[core]` or `[data]`).

### Read an ELN entry in different ways

=== "Automatic native data (recommended)"

    ```python
    entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
    sample = entry.data

    print(sample.name)
    print(sample.lab_id)
    ```

    Best when the matching schema is installed or loaded.

=== "Expected class"

    ```python
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_python_api.data import Entry

    entry = Entry.get("ENTRY_ID_FROM_NOMAD", client=client, schema=ELNSample)
    sample = entry.data          # an ELNSample, also for the editor and mypy
    ```

    Best when reusable analysis requires a specific schema and exact IDE type; a
    different class raises `DataModelMismatchError`.

=== "Known path"

    ```python
    entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
    lab_id = entry.at("#/data/lab_id")
    ```

    Best for dynamic deployment schemas and mapping fallback.

=== "Raw archive (advanced)"

    ```python
    response = client.entries.get_archive(
        "ENTRY_ID_FROM_NOMAD",
        required={"data": {"lab_id": "*"}},
    )
    lab_id = response.archive["data"]["lab_id"]
    ```

    Best only when an integration needs the wire representation.

The tested deployment-aware form handles both native and mapping results:

```python
--8<-- "tests/snippets/data/test_eln.py:eln_entry"
```

### Create an ELN entry

=== "From a section"

    ```python
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_python_api.data import Entry, Project

    project = Project("UPLOAD_ID_FROM_NOMAD", client=client)
    entry = Entry.create(
        project=project,
        data=ELNSample(name="Silicon wafer", lab_id="sample-001"),
        file_name="sample_001",               # → sample_001.archive.json
    )
    print(entry.id)
    ```

=== "From plain values"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_create_dict"
    ```

    Every key is checked against `ELNSample` before upload; a misspelled key or a wrong
    type raises `SchemaMismatchError`.

For a custom ELN model, write its schema into the project and inject it
(`schema=lab`), or use a class from an installed plugin; see
[Custom schemas and ELN data](custom-schemas.md#create-entry).

### Traverse an ELN relationship

```python
measurement = entry.data
sample = client.data.resolve(measurement.sample)

print(sample.lab_id)
print(entry.context(sample).reference)
```

| Direction | Operation |
| --- | --- |
| Measurement to contained peak | `measurement.peaks[0]` |
| Peak back to measurement | `entry.context(peak).parent.value` |
| Measurement to referenced sample | `measurement.sample` (loads only the sample's `data`) |
| Entries referencing the sample | `entry.context(sample).referenced_by()` |
| Portable identity for HPC | `entry.context(sample).reference` |
| Where a section sits | `show_path(peak)` |

## Choose the right schema workflow

| Situation | What to do |
| --- | --- |
| Built-in ELN is sufficient | Import from `nomad.datamodel.metainfo.eln` |
| Central/Oasis plugin defines the ELN | Install the matching wheel and import its class |
| Project owns a YAML/JSON schema | Process it in that project and use `project.schemas` |
| Schema is not available locally | Use mapping/path access until the trusted package is installed |
| Need editor completion | Use explicit native model or trusted local `.pyi` generation |

## Editing and normalization

- An SDK-created `.archive.json` entry can be changed through its native `data`
  section and saved with `entry.save_changes()`.
- A parser-produced file remains the source of truth; edit and upload that file.
- A YAML archive must be edited and re-uploaded; `save_changes()` intentionally
  handles JSON archives only.
- Local/plugin normalizers are explicit. NOMAD processing remains authoritative.

See [Custom schemas and ELN data](custom-schemas.md) for publishing, creating,
normalizing, inheriting, editing, errors, and Central/Oasis cases.

## Related

- [Navigate relationships and references](navigation.md)
- [Custom schemas and ELN data](custom-schemas.md)
- [Central and Oasis plugins](plugins.md)
- [Units](units.md)
