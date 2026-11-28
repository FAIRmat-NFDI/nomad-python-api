# Oasis plugins

An Oasis runs NOMAD with **plugins**: Python packages that the operator installs on the
server and that add parsers, normalizers, apps, and **schema packages**. A schema
package defines sections, such as a lab's XPS measurement, that the lab's entries use.
The SDK has no generated classes for them, so it reads their definitions from the
deployment the first time data needs them, and types the data exactly like NOMAD's own:
quantities with units, subsections, references, and the built-in sections they extend.

## What is defined where { #where }

| Part of an entry | Defined by | Can a plugin change it? | In the SDK |
| --- | --- | --- | --- |
| Metadata and `results` (`entry.metadata.results.material.chemical_formula_hill`) | NOMAD itself, per release | No; parsers and normalizers fill it | Generated classes |
| Built-in sections (ELN, `basesections`, workflows) | NOMAD itself | No | Generated classes |
| `runschema`, `simulationworkflowschema`, `nomad_simulations` | Plugins installed on Central and most Oases | Yes, with a new plugin version | Generated classes |
| A lab's plugin sections, at any depth of the archive | Plugins installed on that Oasis | Yes | Typed from `GET /schemas`, read once per class |
| Schema files in a project (`*.archive.yaml`) | Users, per project | — | Typed from the project ([Custom schemas](custom-schemas.md)) |

A plugin's **normalizer** runs on the server whenever an entry of its sections is
processed: values it computes are in the archive the SDK reads. A schema file in a
project holds no code; its derived values come from your
[`normalize()`](custom-schemas.md#normalize), which runs in your script.

| Task | Permission |
| --- | --- |
| List plugins and schema packages | `info:read` |
| Read a plugin section's definition | `schemas:read` |
| Read and search plugin data | `entries:read` |
| Create entries, publish schemas that extend a plugin | `uploads:write` |

Without `schemas:read`, plugin data still reads by attribute, with the class its parent
defines and its values as stored.

## Before you start { #setup }

The examples run against a lab's Oasis with the plugin `hu_lab`, whose schema package
defines `XPSMeasurement` (a `Measurement` with `Region` subsections, each with `Peak`
subsections) and `AngleResolvedXPS`, which extends it. Its project `UPX` has a wafer,
an XPS measurement, and an angle-resolved one:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_setup"
```

=== "xps_03.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/hu_oasis/project/xps_03.archive.yaml"
    ```

=== "arxps_03.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/hu_oasis/project/arxps_03.archive.yaml"
    ```

=== "wafer_03.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/hu_oasis/project/wafer_03.archive.yaml"
    ```

## Find the plugin's sections { #find }

=== "The plugin"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_deployment"
    ```

    Prints:

    ```text
    True ['hu_lab']
    hu_lab (plugin)
      Schemas and parsers of the surface lab.
      version   0.3.0
      homepage  https://example.org/hu-lab-plugin
      Entry points (2)
        SurfaceLabXPS  schema_package  XPS measurements of the surface lab: regions, fitted peaks, oxid…
        hu_lab_xy      parser          Reads SpecsLab Prodigy .xy exports into XPSMeasurement.
    ```

=== "Its schema package"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_package"
    ```

    Prints:

    ```text
    SurfaceLabXPS (schema package)
      XPS measurements of the surface lab: regions, fitted peaks, oxide fraction.
      id      hu_lab.schema_packages:xps
      type    schema_package
      plugin  hu_lab
      Sections with data (2)
        XPSMeasurement    hu_lab.schema_packages.xps.XPSMeasurement    2
        AngleResolvedXPS  hu_lab.schema_packages.xps.AngleResolvedXPS  1
    [<class 'nomad_python_api.data._plugins.XPSMeasurement'>, <class 'nomad_python_api.data._plugins.AngleResolvedXPS'>]
    ```

    `sections()` lists the classes that entries you can see use (one search), as typed
    classes.

=== "One section"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_class"
    ```

    Prints:

    ```text
    XPSMeasurement (section) hu_lab.schema_packages.xps.XPSMeasurement
      An X-ray photoelectron spectroscopy measurement of a sample.
      extends  Measurement, Activity, BaseSection, EntryData, ArchiveSection
      Quantities (9)
        datetime           datetime               The date and time when this activity was started.
        description        str                    Any information that cannot be captured in the other…
        lab_id             str                    An ID string that is unique at least for the lab that…
        name               str                    A short human readable and descriptive name.
        location           str                    location of the experiment.
        method             str                    A short consistent handle for the applied method.
        excitation_energy  float [electron_volt]  Photon energy of the X-ray source.
        analyzer           enum                   The electron analyzer.
        oxide_fraction     float                  Area fraction of the SiO2 component of Si 2p.
      Subsections (5)
        steps        ActivityStep[]              Any dependant step of an `Activity`.
        instruments  InstrumentReference[]       A section used for referencing an Instrument.
        results      MeasurementResult[]         A section for the results of an `Measurement` process.
        samples      CompositeSystemReference[]  A section used for referencing a CompositeSystem.
        regions      Region[]                    A core-level region of an XPS measurement.
    ```

    The members of `basesections.Measurement` come with it; the plugin adds the last
    three quantities and `regions`.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_schema_rest_json"
    ```

    Prints:

    ```text
    XPSMeasurement hu_lab.schema_packages.xps.XPSMeasurement@1a72b7613be250e5a2d669b9c5c34915f0564ed8
    ['excitation_energy', 'analyzer', 'oxide_fraction', 'regions'] ['hu_lab.schema_packages.xps.Region', 'hu_lab.schema_packages.xps.Peak']
    {'description': 'Photon energy of the X-ray source.', 'nomad_type': 'float64', '$id': 'https://nomad.example.org/nomad-oasis/api/v1/schemas/hu_lab.schema_packages.xps.XPSMeasurement.excitation_energy@24067c817c056e0995c1ca8daeece483bec6d847', 'type': 'number', 'unit': 'electron_volt'}
    ```

    NOMAD's JSON Schema of the class (`GET /schemas/{class name}`): the sections it
    contains are in `$defs`, so one request covers them.

## Read plugin data { #read }

=== "The section"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_read"
    ```

    Prints `XPSMeasurement True` and `<Quantity 1486.6 eV> Phoibos 150 XPS 2026-11-27`: the plugin's class, an instance of
    the built-in `Measurement`.

=== "Subsections, at any depth"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_read_deep"
    ```

    Prints:

    ```text
    Si 2p <Quantity 20.0 eV> 6 points
      Si      99.3 eV  FWHM 0.9 eV  area 1520
      SiO2   103.4 eV  FWHM 1.6 eV  area 410
    O 1s <Quantity 20.0 eV> 4 points
      SiO2   532.9 eV  FWHM 1.7 eV  area 2280
    ```

=== "A value the plugin computed"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_normalized"
    ```

    Prints `0.2124` and the definition's description:
    `Area fraction of the SiO2 component of Si 2p. Computed by the plugin's normalizer.`

=== "References"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_reference"
    ```

    Prints `ELNSample HU-hd-20261126-W-03`: the measured wafer.

=== "A plugin class that extends another"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_subclass"
    ```

    Prints `['AngleResolvedXPS', 'XPSMeasurement', 'Measurement', 'Activity']` and `True <Quantity 60.0 deg> 0.3467`.

## Search plugin data { #search }

=== "By class"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_search"
    ```

    Prints `['E_arxps', 'E_xps']` twice: `of_type()` finds a class and its subclasses,
    and built-in bases such as `Measurement` find the plugin's entries too.

=== "By a plugin quantity"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_search_fields"
    ```

    Prints `data.excitation_energy#hu_lab.schema_packages.xps.XPSMeasurement`, then
    `['E_xps']`, `['E_xps']`, and `['E_arxps']`. NOMAD indexes a plugin's quantities as
    `data.<path>#<class>`; `F.of(cls)` starts such fields, checks their names, and converts
    values to the definition's units (1.4 keV is compared as 1400 eV). A field of
    `XPSMeasurement` finds entries whose `data` is that class, not its subclasses; use
    `F.of(AngleResolvedXPS)` for those.

=== "What can be searched"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_search_quantities"
    ```

    Prints:

    ```text
    Search quantities (catalog)
      Search quantities (8)
        data.regions.peaks.label#hu_lab.schema_packages.xps.AngleResolvedXPS     string                 dynamic  The chemical state the component is ass…
        data.regions.peaks.position#hu_lab.schema_packages.xps.AngleResolvedXPS  float [electron_volt]  dynamic  Binding energy of the peak maximum.
        data.regions.peaks.fwhm#hu_lab.schema_packages.xps.AngleResolvedXPS      float [electron_volt]  dynamic  Full width at half maximum.
        data.regions.peaks.area#hu_lab.schema_packages.xps.AngleResolvedXPS      float                  dynamic  Integrated area after background subtra…
        data.regions.peaks.label#hu_lab.schema_packages.xps.XPSMeasurement       string                 dynamic  The chemical state the component is ass…
        data.regions.peaks.position#hu_lab.schema_packages.xps.XPSMeasurement    float [electron_volt]  dynamic  Binding energy of the peak maximum.
        data.regions.peaks.fwhm#hu_lab.schema_packages.xps.XPSMeasurement        float [electron_volt]  dynamic  Full width at half maximum.
        data.regions.peaks.area#hu_lab.schema_packages.xps.XPSMeasurement        float                  dynamic  Integrated area after background subtra…
    ```

=== "One field"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_search_field_describe"
    ```

    Prints the field's description, type `float`, and unit `electron_volt`.

## Your classes for a plugin { #your-classes }

A plugin is installed on the server; your scripts never import it. To give your editor
the types and to check that the plugin did not change, write the plugin's sections into
your own `schemas.py`:

=== "Write schemas.py"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_to_python"
    ```

    Prints `4`: the four classes of the package, below. Generate it
    again when the plugin changes, or edit it: declare only what your scripts use.

=== "Use it"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_own_classes"
    ```

    Prints `True True` and `1486.6`: the data is an instance
    of your classes, at every depth.

=== "When the plugin changes"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:plugins_drift"
    ```

    Prints `XPSMeasurement does not match its schema in NOMAD: 'excitation_energy' has unit electron_volt in the schema, not a unit like degree`.

```python title="hu_lab_schemas.py"
--8<-- "tests/snippets/data/fixtures/hu_oasis/hu_lab_schemas.py"
```

A class for a plugin section takes the section's full class name in `name=`; the rest
works as for [custom schemas](custom-schemas.md#schemas-py).

## Create plugin data { #create }

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_create"
```

Prints `XPSMeasurement XPSMeasurement <Quantity 99.3 eV>`. The entry's file names the plugin class in `m_def`, so the
Oasis processes it with the plugin's normalizer.

## Extend a plugin section in your project { #extend }

Your own section can extend a plugin's. It is published into your project as a schema
file; NOMAD finds the base among the installed plugins, so the plugin's normalizer
still runs for your entries, after your `normalize()`:

```python title="my_xps.py"
--8<-- "tests/snippets/data/fixtures/hu_oasis/my_xps.py"
```

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_extend"
```

Prints `DepthProfileXPS True True` and `XPS depth profile <Quantity 60.0 s> <Quantity 1486.6 eV>`.

## Related

- [Discover what a deployment offers](discover.md): plugins, parsers, and `describe()`
- [Custom schemas](custom-schemas.md): schemas that live in a project
- [Typed data](typed-data.md): the generated classes plugins build on
