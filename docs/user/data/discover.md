# Discover what a deployment offers

Before you search for data or read it, you can ask two things: what the deployment
has (its NOMAD version, its parsers and the files they read, its plugins and their
schema packages), and what a model, a piece of data, or a search field looks like.
Every object in the SDK answers the second question with `describe()`.

| Task | Permission |
| --- | --- |
| Describe the deployment, its parsers, and plugins | `info:read` |
| Describe classes, search fields, and archive paths | none (the SDK's own definitions) |
| Describe data, metadata, and entries | `entries:read` |
| Describe projects / datasets | `uploads:read` / `datasets:read`, and `entries:read` |

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_discover.py:discover_setup"
```

The examples run against the deployment from [Getting started](getting-started.md): its
`/info` lists the parsers, plugins, and schema packages below.

## The deployment { #deployment }

=== "Deployment(...)"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_deployment"
    ```

    Prints:

    ```text
    nomad-prod (deployment)
      endpoint  https://nomad-lab.eu/prod/v1/api/v1
      NOMAD     2.0.1
      Oasis     no
      name      nomad-prod
      has       5 parsers, 6 plugins, 3 schema packages, 1 app, 1 code
      Plugins (6)
        electronicparsers                1.1.1   Collection of NOMAD parsers for electronic structure c…
        nomad_external_eln_integrations  0.1.0   3rd Party Integration packages
        runschema                        1.0.5   Run schema plugin for NOMAD.
        simulationworkflowschema         1.0.12  Simulation workflow schema plugin for NOMAD.
        nomad_simulations                0.10.0  A NOMAD plugin for FAIR schemas for simulation data.
        dosnormalizer                    1.0.7   DOS normalizer plugin for NOMAD.
    ```

    One request (`GET /info`), read once; `deployment.refresh()` reads again.

=== "client.data.deployment"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_deployment_chained"
    ```

    Prints `2.0.1 False True`: the same object.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_deployment_operation"
    ```

    Prints `2.0.1 nomad-prod 6 8`: the version, the deployment's name, and how
    many plugin packages and entry points it reports.

## Parsers { #parsers }

A parser turns files into entries. Its file name pattern, mime type, and contents
pattern decide which files it reads.

=== "All parsers"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_parsers"
    ```

    Prints:

    ```text
    Parsers (catalog)
      Parsers (5)
        vasp             electronicparsers                NOMAD parser for VASP.
        quantumespresso  electronicparsers                NOMAD parser for QUANTUMESPRESSO.
        eln              nomad_external_eln_integrations  Generic NOMAD parser for consortium .eln (RO-…
        archive          built in
        tabular          built in
    ```

    Built-in parsers, such as `archive` for `*.archive.yaml` files, are listed by name.

=== "One parser"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_parser"
    ```

    Prints:

    ```text
    vasp (parser)
      NOMAD parser for VASP.
      full name   parsers/vasp
      id          electronicparsers:vasp_parser_entry_point
      plugin      electronicparsers
      file name   .*[^/]*xml[^/]*
      mime type   (application/.*)|(text/.*)
      contents    ^\s*<\?xml version="1\.0" encoding="ISO-8859-1"\?>\s*?\s*<modeling>?\…
      compressed  gz, bz2, xz
    ```

    `parsers["parsers/vasp"]` and `parsers["electronicparsers:vasp_parser_entry_point"]`
    give the same parser.

=== "Which parser reads a file"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_for_file"
    ```

    Prints `[<Parser vasp>, <Parser quantumespresso>]`, then `[<Parser vasp>]`. By name alone, Quantum
    ESPRESSO could read any file; the start of the file decides, as in NOMAD.

## Plugins and schema packages { #plugins }

=== "Plugins"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_plugins"
    ```

    Prints:

    ```text
    <Plugins: 6 (electronicparsers, nomad_external_eln_integrations, runschema, simulationworkflowschema, nomad_simulations, …)>
    electronicparsers (plugin)
      Collection of NOMAD parsers for electronic structure codes.
      version   1.1.1
      homepage  https://github.com/nomad-coe/electronic-parsers
      Entry points (2)
        vasp             parser  NOMAD parser for VASP.
        quantumespresso  parser  NOMAD parser for QUANTUMESPRESSO.
    ```

=== "Schema packages"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_schema_packages"
    ```

    Prints:

    ```text
    Schema packages (catalog)
      Schema packages (3)
        RunSchema                 runschema                          Schema for the nomad run section.
        SimulationWorkflowSchema  simulationworkflowschema           Schema for the nomad simulation workflo…
        NOMADSimulations          nomad_simulations.schema_packages  A NOMAD plugin for FAIR schemas for sim…
    ```

    A schema package adds section definitions, such as `run` for simulations. The
    SDK's [typed classes](typed-data.md) cover NOMAD's own packages and these three.

=== "Apps, normalizers, codes"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:discover_apps_codes"
    ```

    Prints `['Entries'] ['DosNormalizer', 'MetainfoNormalizer', 'SystemNormalizer', 'ResultsNormalizer'] {'VASP': 'https://www.vasp.at/'}`.

## Search quantities { #search-quantities }

```python
--8<-- "tests/snippets/data/test_discover.py:discover_search_quantities"
```

Prints:

```text
Search quantities (catalog)
  Search quantities (3)
    entry_type                 string  The main schema definition.
    results.material.elements  enum    Names of the different elements present in the structure.
    results.eln.lab_ids        string  The laboratory specific id for any item.
```

The quantities an app of the web interface searches (`apps:read`); `app=` picks another
app, `text=` filters by name. On an Oasis with plugins, the list includes the quantities
the plugins' schemas define, marked `dynamic`; see
[Search plugin quantities](plugins.md#search).

## describe() everywhere { #describe }

| Call | Describes | Requests |
| --- | --- | --- |
| `eln.ELNSample.describe()`, `type(entry.data).describe()` | A class: description, bases, quantities with types and units, subsections | None |
| `entry.data.describe()`, `entry.run.describe()` | Data: its values with units, its subsections, the members that are empty | Reads that data once |
| `entry.metadata.describe()` | The entry's metadata fields with their values | Reads the metadata once |
| `entry.describe()` | Where the entry is, its type and parser, the definitions it uses, its references | Reads the metadata once |
| `project.describe()`, `dataset.describe()` | State, members or DOI, entries by type or project | One to three |
| `F.results.material.describe()`, `A.run.calculation.describe()` | Search fields and archive paths below that point | None |
| `deployment.describe()`, `deployment.parsers["vasp"].describe()` | The deployment and what it has installed | `GET /info`, once |

`describe(depth=1)` also describes the subsections (and so on); classes take
`inherited=False` to list only the members a class adds to its bases. Sections also have
`m_describe()`; a schema member named `describe` stays readable as `section["describe"]`.

## Describe a class { #class }

=== "A NOMAD class"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_class"
    ```

    Prints:

    ```text
    ELNSample (section) nomad.datamodel.metainfo.eln.ELNSample
      A basic electronic lab notebook for a generic sample.
      extends  CompositeSystem, System, Entity, BaseSection, EntryData, ArchiveSection
      Quantities (5)
        datetime     datetime  The date and time associated with this section.
        description  str       Any information that cannot be captured in the other fields.
        lab_id       str       An ID string that is unique at least for the lab that produced this data.
        name         str       A short human readable and descriptive name.
        tags         str[*]    Add a tag that can be used for search.
      Subsections (3)
        elemental_composition  ElementalComposition[]  A section for describing the elemental compositi…
        components             Component[]             A section for describing a component and its rol…
        sample_identifiers     ReadableIdentifiers     A base section that can be used to generate read…
    ```

=== "With its subsections"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_class_depth"
    ```

    Prints the three subsection classes, then:

    ```text
    ReadableIdentifiers (section) nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers
      A base section that can be used to generate readable IDs.
      extends  ArchiveSection
      Quantities (5)
        datetime    datetime  A datetime associated with the identified thing.
        institute   str       Alias/short name of the home institute of the owner, i.e. *HZB*.
        lab_id      str       Full readable id.
        owner       str       Alias for the owner of the identified thing.
        short_name  str       A short name of the the identified thing (e.g. the identifier scribed on…
    ```

=== "A project's own schema"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_custom_class"
    ```

    Prints:

    ```text
    LabSample (section)
      extends  EntryData, ArchiveSection
      Quantities (5)
        sample_id   str
        lab_id      str                 The ID on the sample's label.
        mass        float [milligram]
        anneal_T    float [kelvin]
        simulation  reference → System  The simulated structure this sample is compared with.
    ```

    The class comes from the project's `schema.archive.yaml`; see
    [Custom schemas](custom-schemas.md).

## Describe data { #data }

=== "A section"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_data"
    ```

    Prints:

    ```text
    LabSample (data) /data of E_sample3
      extends  EntryData, ArchiveSection
      Values (5)
        sample_id   str                 'Si-W-03'
        lab_id      str                 'HU-hd-20261126-W-03'                     The ID on the sample's label.
        mass        float [milligram]   11.8 mg
        anneal_T    float [kelvin]      1223.15 K
        simulation  reference → System  '../uploads/UP1/archive/E_relax#/run/0/…  The simulated structure this sample is…
    ```

=== "A list of sections"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_list"
    ```

    Prints:

    ```text
    run (list) /run
      Every section run represents a single call of a program.
      sections  1
      type      Run
      Items (1)
        [0]  Run  program, method, system, calculation

      Run (data) /run/0 of E_relax
        Every section run represents a single call of a program.
        extends  ArchiveSection
        empty    calculation_file_uri, clean_end, n_references, raw_id, runs_ref, starting_run_ref, message, time_run
        Subsections (4)
          program      Program        1 section
          method       Method[]       1 section
          system       System[]       2 sections
          calculation  Calculation[]  2 sections
    ```

=== "Entry metadata"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_metadata"
    ```

    Prints:

    ```text
    EntryMetadata (metadata) E_sample3
      Fields (12)
        entry_id            str                      'E_sample3'                A persistent and globally unique identi…
        upload_id           str                      'UPL'                      The persistent and globally unique iden…
        mainfile            str                      'sample_03.archive.yaml'   The path to the mainfile from the root…
        parser_name         str                      'parsers/archive'          The NOMAD parser used for the last proc…
        entry_type          str                      'LabSample'                The main schema definition.
        comment             str                                                 A user provided comment for this entry
        published           bool                     True                       Indicates if the entry is published
        results             Results                  eln
        upload_create_time  datetime                 2026-11-20T09:00:00+00:00  The date and time when the upload was c…
        entry_create_time   datetime                 2026-11-20T10:06:00+00:00  The date and time when the entry was cr…
        section_defs        CompatibleSectionDef[]   2 sections
        entry_references    EntryArchiveReference[]  1 section
    ```

=== "An entry"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_entry"
    ```

    Prints:

    ```text
    E_relax (entry)
      project   UP1
      mainfile  relax/vasprun.xml
      type      GeometryOptimization
      parser    parsers/vasp
      created   2026-11-18T10:00:00+00:00
      state     unpublished
      Definitions (2)
        Run                   runschema.run.Run
        GeometryOptimization  simulationworkflowschema.geometry_optimization.GeometryOptimization
    ```

## Describe projects and datasets { #objects }

=== "A project"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_project"
    ```

    Prints:

    ```text
    UPL (project)
      name         Si wafer samples
      state        published
      entries      7
      processing   SUCCESS
      main author  alice-id
      Entry types (6)
        LabSample    2
        ELNAnalysis  1
        ELNProcess   1
        ELNSample    1
        Schema       1
        XRDScan      1
    ```

=== "A dataset"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_dataset"
    ```

    Prints:

    ```text
    DS1 (dataset)
      name     Si wafer W-03
      DOI      none
      type     owned
      owner    alice-id
      created  2026-11-27T10:00:00+00:00
      entries  2
      Projects (2)
        UP1
        UPL
    ```

## Describe search fields and archive paths { #fields }

=== "A field"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_fields"
    ```

    Prints:

    ```text
    results.eln.lab_ids (search field)
      The laboratory specific id for any item, e.g. sample, chemical, instrument.
      type   str
      shape  [*]
    results.material.elements (search field)
      Names of the different elements present in the structure.
      type     enum
      shape    [0..*]
      allowed  Ac, Ag, Al, Am, Ar, As, At, Au, B, Ba, Be, Bh, … (119 values)
    ```

=== "A group of fields"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_field_section"
    ```

    Prints:

    ```text
    results.eln (search fields) nomad.datamodel.results.ELN
      Quantities (7)
        descriptions  str[*]  'Human descriptions that appear in ELN entries.
        instruments   str[*]  The name or type of instrument used in an activity, e.g. process or measu…
        lab_ids       str[*]  The laboratory specific id for any item, e.g. sample, chemical, instrumen…
        methods       str[*]  The name or the applied method in an activity, e.g. process or measurement
        names         str[*]  Short human readable and descriptive names that appear in ELN entries.
        sections      str[*]  The type of sections used in entries to search for.
        tags          str[*]  Short tags that are useful to quickly search based on various user define…
    ```

    `F.describe()` lists every top-level metadata field.

=== "An archive path"

    ```python
    --8<-- "tests/snippets/data/test_discover.py:describe_paths"
    ```

    Prints:

    ```text
    run.calculation.energy.total.value (archive path)
      Value of the energy of the unit cell.
      type  float
      unit  joule
    workflow2 (archive path) nomad.datamodel.metainfo.workflow.Workflow
      Instances of Workflow are used to represent a set of Tasks that connect input and output data objec…
      may also be  BeyondDFT, BeyondDFTWorkflow, BeyondHFWorkflow, ChemicalReaction, DFTGWWorkflow, DFTLocalCCWorkflow, DFTPlusGW, DFTPlusTBPlusDMFT, … (37 in all)
      extends      Task, EntryData, ArchiveSection
      Quantities (2)
        name     str        A name of the task.
        section  reference  A reference to the section this task is composed of.
      Subsections (3)
        inputs   Link[]  Instances of Link are used to represent either a single input or single output…
        outputs  Link[]  Instances of Link are used to represent either a single input or single output…
        tasks    Task[]  Instances of Task are used to represent an activity that happened during workf…
    ```

    `workflow2` and `data` hold one of several classes; `may also be` lists the others.

## What describe() returns { #description }

A `Description` (from `nomad_python_api.data`). Printed, or shown in a REPL, it is the
text above; a notebook shows it as tables. Its parts are data:

| Member | Holds |
| --- | --- |
| `title`, `kind`, `name` | What is described, such as `ELNSample`, `section`, and the full name |
| `text` | The description NOMAD has |
| `facts` | Labelled values, such as `("extends", "CompositeSystem, …")` |
| `groups`, `group("Quantities")` | Named tables of rows: `name`, `kind` (type and unit), `value`, `text` |
| `names` | The names of all rows |
| `children` | Descriptions of subsections (`depth=1`) |
| `to_dict()` | All of it as plain data |

## Related

- [Typed data](typed-data.md): the classes `describe()` reads
- [Search entries](search.md#fields): fields and conditions
- [Explore data you know nothing about](explore.md): describe, then follow the references
