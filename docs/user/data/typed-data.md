# Typed data: NOMAD's data model

Everything in an archive follows a **definition** from NOMAD's data model: built-in
sections such as `EntryArchive` and `Results`, the base sections of experiments and lab
work (`Entity`, `Activity`, `Process`, `Measurement`, `Analysis`,
`ReadableIdentifiers`, …), the ELN sections (`ELNSample`, `ELNProcess`,
`ELNAnalysis`, …), workflows (`Workflow`, `Task`, `TaskReference`, `Link`), and the
simulation schemas (`runschema`, `simulationworkflowschema`, `nomad_simulations`).

The SDK ships a Python class for each of these definitions, generated from the NOMAD
release. Every archive section you read is an instance of its class. That gives you:

- **Types:** units become [quantities](units.md), datetimes become `datetime`,
  references become resolvable `ArchiveReference` objects.
- **Inheritance:** `isinstance(entry.data, basesections.Activity)` is true for every
  activity, whatever ELN or plugin section it is.
- **NOMAD's semantics:** a quantity the definition has but the archive leaves out
  reads as `None`; a name the definition does not have is a typo and raises an error
  that suggests close names.
- **Documentation:** each class and quantity carries NOMAD's description, unit, type,
  and shape, so you can inspect the schema from Python.

| Module | NOMAD source | Examples |
| --- | --- | --- |
| `models.datamodel` | `nomad.datamodel.datamodel` | `EntryArchive`, `EntryMetadata` |
| `models.data` | `nomad.datamodel.data` | `ArchiveSection`, `EntryData`, `Schema` |
| `models.results` | `nomad.datamodel.results` | `Results`, `Material`, `Properties`, `BandGap` |
| `models.basesections` | `nomad.datamodel.metainfo.basesections.v1` | `Entity`, `Activity`, `Process`, `Measurement`, `Analysis`, `CompositeSystem`, `ReadableIdentifiers` |
| `models.basesections_v2` | `nomad.datamodel.metainfo.basesections.v2` | The v2 base sections |
| `models.eln` | `nomad.datamodel.metainfo.eln` | `ELNSample`, `ELNProcess`, `ELNMeasurement`, `ELNAnalysis`, `ELNInstrument` |
| `models.workflow` | `nomad.datamodel.metainfo.workflow` | `Workflow`, `Task`, `TaskReference`, `Link` |
| `models.metainfo_common` | other `nomad.datamodel.metainfo` modules | plots, measurements, downloads, tabular trees |
| `models.runschema` | `runschema` (plugin 1.0.5) | `Run`, `Program`, `Method`, `System`, `Atoms`, `Calculation` |
| `models.simulationworkflowschema` | `simulationworkflowschema` (plugin 1.0.12) | `SinglePoint`, `GeometryOptimization`, `MolecularDynamics` |
| `models.nomad_simulations` | `nomad_simulations` (0.10.0) | The newer simulation schema |
| `models.simulation_legacy` | `nomad.datamodel.metainfo.simulation` | The earlier built-in simulation schema |

The classes were generated from NOMAD 2.0.1 with 892 section definitions.
`models.nomad_version()` reports the release.

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_setup"
```

## Every section has a class { #classes }

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_classes"
```

The example prints:

```text
Run                    runschema.run.Run
Atoms                  runschema.system.Atoms
GeometryOptimization   simulationworkflowschema.geometry_optimization.GeometryOptimization
Material               nomad.datamodel.results.Material
```

The class comes from the section's `m_def` when the archive names one (as for
`workflow2` and `data`), and otherwise from the definition of the parent's subsection.

## Check what a section is { #isinstance }

=== "With `isinstance`"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_isinstance"
    ```

    Prints `True`, `True`, `True`, `False`, and `True True`. An `ELNAnalysis` is an
    `Analysis` and an `Activity`, but not an `Entity`; a `GeometryOptimization` is a
    `Workflow`.

=== "The inheritance chain"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_mro"
    ```

    Prints `['ELNSample', 'CompositeSystem', 'System', 'Entity', 'BaseSection', 'EntryData']`.

=== "By the name in `m_def`"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_get"
    ```

    Prints `GeometryOptimization simulationworkflowschema 2.0.1`. `models.get()` accepts
    the qualified name, the Python path, and the short plugin form archives use.

```mermaid
flowchart BT
    ELNSample --> CompositeSystem --> System --> Entity --> BaseSection
    ELNProcess --> Process --> Activity --> BaseSection
    ELNAnalysis --> Analysis --> Activity
    ELNMeasurement --> Measurement --> Activity
    BaseSection --> ArchiveSection
```

## Read the schema from Python { #schema }

=== "Types, units, shapes"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_definition"
    ```

    Prints:

    ```text
    labels           str    -        shape=('n_atoms',)
    positions        float  meter    shape=('n_atoms', 3)
    lattice_vectors  float  meter    shape=(3, 3)
    periodic         bool   -        shape=(3,)
    ```

=== "Descriptions"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_describe"
    ```

    Prints NOMAD's description of `ReadableIdentifiers` and of its `institute`
    quantity: `Alias/short name of the home institute of the owner, i.e. *HZB*.`

=== "describe()"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_class"
    ```

    Prints the class's description, the sections it extends, and its quantities and
    subsections with types, units, and descriptions; see
    [Describe a class](discover.md#class).

`section.m_definition` is the definition of that section: `all_quantities` and
`all_sub_sections` include inherited members, `quantities` and `sub_sections` only the
section's own. The same information is on each class: `eln.ELNSample._m_definition`.

## Values and absent values { #values }

=== "Typed values"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_values"
    ```

    Prints `datetime 2026-11-21T08:00:00+00:00`, `2:30:00`, and
    `['10 min', '60 min', '80 min']`: datetimes subtract to a `timedelta`, and step
    durations (stored in seconds) convert to minutes.

=== "Defined but not set"

    ```python
    --8<-- "tests/snippets/data/test_typed_models.py:typed_unset"
    ```

    Prints `None`, `None`, and `0`. A parser fills only what the code reported;
    everything else the schema defines reads as `None`, or as an empty list for
    repeating subsections.

| You read | Result |
| --- | --- |
| A quantity or subsection that is in the archive | Its typed value |
| A quantity the definition has, not in the archive | `None` |
| A repeating subsection the definition has, not in the archive | An empty `SectionList` |
| A name the definition does not have | `AttributeError` with suggestions, such as `Did you mean version?` |
| `name in section` | `True` only if the archive contains it |

## Custom schemas and plugins you do not have { #unknown }

A custom schema from a schema file in a project has no generated class, but NOMAD
keeps its definitions with the project. The SDK reads them on first use and builds the
class, with the schema's units and its built-in base sections:

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_custom"
```

The example prints `LabSample` with its `m_def`, then `<Quantity 12.5 mg>` and the
bases `['EntryData', 'ArchiveSection']`. See
[Custom schemas and ELN data](custom-schemas.md) for your own `schemas.py`, creating
entries, and editing.

Sections that an Oasis plugin installs are typed from the deployment's definitions
(`GET /schemas`, read once per class); see [Oasis plugins](plugins.md). Definitions the
SDK cannot read, such as a schema you have no access to, still read by attribute: the
section gets the class its parent defines (often `EntryData`), and its own quantities
come back as stored.

## How the classes are made { #codegen }

The classes are generated from NOMAD itself: a script reads every section definition
of NOMAD 2.0.1 and the three simulation schema plugins and records them in a snapshot
that is part of the SDK's sources; a second script writes the classes from it. The SDK
does not need NOMAD installed. The tests check that the classes match the snapshot.
See `tools/codegen/README.md` for regenerating them for a new NOMAD release.
