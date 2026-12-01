# Native typed data

The SDK does not redefine NOMAD Metainfo. With the `data` extra installed, archive
values are instances of the classes supplied by `nomad-lab` and its schema plugins.

```bash
pip install "nomad-python-api[data]"
```

This keeps identity exact: a calculation returned by the SDK is the same
`runschema.calculation.Calculation` class that a NOMAD plugin imports.

## Who owns each type? { #ownership }

The distribution name used by `pip` and the package imported by Python are not always
the same. Import scientific models from their owning NOMAD package; import REST and
resource operations from `nomad_python_api`.

| Python import | Installed distribution | Owns |
| --- | --- | --- |
| `nomad.*` | `nomad-lab` | `EntryArchive`, Metainfo, core data, results, ELN, base sections, and core workflows |
| `runschema.*` | `nomad-schema-plugin-run` | Simulation runs, systems, methods, and calculations |
| `simulationworkflowschema.*` | `nomad-schema-plugin-simulation-workflow` | Simulation workflows such as `SinglePoint` and `GeometryOptimization` |
| `nomad_simulations.*` | `nomad-simulations` | The newer simulation-domain schema |
| An institute package | The matching Oasis plugin wheel | Deployment-specific schema classes and normalizers |
| `nomad_python_api.*` | `nomad-python-api` | Authentication, REST calls, resource objects, paging, queries, caching, streaming, and errors |

```python
--8<-- "tests/snippets/data/test_typed_models.py:model_packages"
```

Import `nomad.datamodel` before standalone schema packages in application startup.
It initializes NOMAD's core Metainfo packages and avoids plugin import-order problems.

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_classes"
```

## Import classes directly { #isinstance }

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_import"
```

There is intentionally no SDK model namespace. The module path tells readers and type
checkers whether a class comes from NOMAD core, a Central schema package, or an Oasis
plugin.

## Automatic access for installed schemas { #automatic }

When a matching local schema package is installed, the simplest form is to use the
archive branch directly:

```python
--8<-- "tests/snippets/data/test_plugins.py:automatic_data"
```

`entry.data` is the native NOMAD section selected by the archive's `m_def`. The SDK
does not add a `vasp`, `custom`, or other wrapper purely because a package has that
name. Attribute access therefore follows the real archive structure. If the archive
contains a `measurement` subsection, use `data.measurement.value`; if `value` is a
direct quantity, use `data.value`.

Use `entry.data_as_model(Model)` when a notebook, application, or IDE should state the
expected concrete class explicitly:

```python
from institute_plugin.schema import VaspZeissMeasurement

data: VaspZeissMeasurement = entry.data_as_model(VaspZeissMeasurement)
print(data.theta_x)
```

`data_as_model` performs an identity check on the already-loaded native section. It does
not merge two unrelated classes, download plugin code, or create a second SDK model.
Passing a class uses strict native `isinstance` identity. A generated
`DataModelBinding` instead validates the qualified `m_def` and a stable fingerprint
of its bases, quantities, units, shapes, and subsections. This allows the deployment's
project-created native class to be returned under the structurally matching local
stub type while rejecting schema drift.
For a custom Oasis schema, the plugin may provide a model directly, generate one
from trusted local Metainfo definitions, or expose a composed adapter. The returned
model must still mirror the archive's actual `m_def` and subsection paths.

If no matching local package is installed, the SDK preserves the wire data. Use the
generic path API when the path is already known:

```python
theta_x = entry.at("#/data/instrument/theta_x")
```

This mode is useful for inspection, but it cannot provide reliable IDE completion.

## Type the complete archive { #archive-model }

Use a generated `ArchiveModelBinding` when one local type should describe both the
standard archive branches and a custom `data` section:

```python
from up1_schema import UP1_Archive

entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
archive = entry.archive_as_model(UP1_Archive)

print(archive.run[0].calculation[-1].energy.total.value)
print(archive.data.peaks[0].position)
```

Unlike branch-at-a-time `entry.archive`, this call intentionally reads the complete
archive. Static completeness must not confuse an unfetched branch with an absent
branch. The result is the cached native `EntryArchive`, not the SDK's lazy facade and
not a generated copy. Use `entry.run`, `entry.data`, and `entry.archive.project(...)`
when bounded branch or narrow-projection I/O matters more than a complete typed view.

Bindings are ordinary dependency-injection values. A pipeline may accept one without
knowing the institute schema:

```python
def peak_positions(entries, archive_binding):
    for entry in entries:
        archive = archive_binding.bind(entry)
        yield [peak.position for peak in archive.data.peaks]
```

## Definitions, inheritance, and units { #schema }

Every section uses NOMAD's `m_def`; quantities and subsections are available through
`all_quantities` and `all_sub_sections`. Values with units use NOMAD's Pint registry.

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_definition"
```

Unset quantities follow native Metainfo semantics and are `None`.

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_unset"
```

## Central and Oasis behavior

| Deployment data | Local package available | SDK result |
| --- | --- | --- |
| NOMAD core | `nomad-lab` from `[data]` | Native `nomad.datamodel` class |
| Known simulation schema | Matching plugin wheel from `[data]` | Native plugin class |
| Oasis plugin | Institution's compatible wheel installed | Native Oasis plugin class |
| Oasis plugin | Wheel absent or incompatible | Explicit wire mapping; no look-alike class |

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_unknown"
```

!!! warning "Match the deployment"

    An Oasis should publish its plugin wheel and version constraints. Install the
    version matching that deployment. The SDK never downloads and executes Python
    code from a remote server.

## Why this boundary matters

```mermaid
flowchart LR
    REST[Archive JSON from NOMAD] --> SDK[SDK loading and cache]
    SDK --> META[EntryArchive.m_from_dict]
    META --> CORE[nomad-lab native classes]
    META --> PLUGIN[Installed plugin native classes]
    META --> RAW[Mapping when class unavailable]
```

The SDK owns authenticated I/O, caching, selections, and resource identity. NOMAD and
the installed plugin distributions own schema definitions, deserialization,
inheritance, references, validation, and units.
