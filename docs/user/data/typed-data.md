# Foundation and your models

The SDK holds NOMAD's **foundation**; you bring **your models**. Everything the SDK does
with data — navigation, units, references, search by type, checks before writing —
works from the foundation, so it works the same for NOMAD's own models, Central's
plugins, an Oasis plugin, or classes you wrote yesterday.

## The layers { #layers }

```mermaid
flowchart TB
    META["Metamodel: MSection, Section, Quantity, SubSection, Reference, Package"]
    ROOT["Archive root: EntryArchive and its slots (data, results, workflow2, ...)"]
    CONCEPTS["NOMAD concepts: EntryData, Entity/Activity base sections, Workflow/Task/Link, ELN"]
    PLUGINS["Central plugins: runschema (run), simulationworkflowschema, nomad_simulations"]
    YOURS["Your models: an Oasis plugin, a project's schema file, classes in your script"]
    META --> ROOT --> CONCEPTS --> PLUGINS
    CONCEPTS --> YOURS
    META --> YOURS
```

| Layer | Examples | Where it comes from |
| --- | --- | --- |
| Metamodel | `MSection`, `Quantity`, `SubSection`, `Reference` | nomad-lab |
| Archive root | `EntryArchive` with `data`, `results`, `workflow2`, `metadata`, `definitions` | nomad-lab |
| NOMAD concepts | `EntryData`, `CompositeSystem`, `Process`, `Measurement`, `Workflow`, `ELNSample` | nomad-lab |
| Central plugins | `runschema.run.Run`, `simulationworkflowschema.SinglePoint` | `nomad-python-api[data]` |
| Your models | `ZeissSample(CompositeSystem)`, `Run2(Run)`, `WKlogic(MSection)` | your Oasis plugin, schema file, or script |

Every model, at every layer, is written in the metamodel. That is why one SDK handles
all of them: it only asks a section what quantities, subsections, and references it has.

## Choose what to install { #install }

| Install | You get |
| --- | --- |
| `pip install nomad-python-api` | REST operations only; archive data as JSON |
| `pip install "nomad-python-api[core]"` | The foundation (metamodel, archive root, NOMAD concepts); bring your own models |
| `pip install "nomad-python-api[data]"` | The foundation plus Central's simulation plugins (`run`, typed workflows) |

`[core]` and `[data]` both install nomad-lab, which always contains its concepts; `[core]`
only leaves out Central's plugins. See
[Schemas, parsers, and Python imports](schemas-parsers.md#install) for the full matrix.

## Who owns each type? { #ownership }

Import scientific models from their owning package; import REST and resource
operations from `nomad_python_api`.

| Python import | Installed distribution | Owns |
| --- | --- | --- |
| `nomad.*` | `nomad-lab` (`[core]`, `[data]`) | Metamodel, `EntryArchive`, `results`, ELN, base sections, core workflows |
| `runschema.*` | `nomad-schema-plugin-run` (`[data]`) | Simulation runs, systems, methods, calculations |
| `simulationworkflowschema.*` | `nomad-schema-plugin-simulation-workflow` (`[data]`) | `SinglePoint`, `GeometryOptimization`, … |
| `nomad_simulations.*` | `nomad-simulations` (`[data]`) | The newer simulation schema |
| Your package | Your Oasis plugin | Your sections and normalizers |
| `nomad_python_api.*` | `nomad-python-api` | Authentication, REST, resource objects, queries, caching, checks |

```python
--8<-- "tests/snippets/data/test_typed_models.py:model_packages"
```

There is intentionally no SDK model namespace: the module path tells readers and type
checkers whether a class comes from NOMAD, a Central plugin, or your Oasis.

## Where your model lives in an entry { #slots }

An entry's archive has fixed **slots**; your model fills one of them.

```
entry
├── data        ← EntryData: ELN, custom schemas, your Oasis models
├── results     ← NOMAD's summary (search index)
├── workflow2   ← Workflow and its subclasses
├── run         ← runschema's Run (only with [data])
└── WKlogic     ← a slot your Oasis plugin adds (see below)
```

| Access | Slots |
| --- | --- |
| Explicit, documented properties | `entry.data`, `entry.results`, `entry.workflow2`, `entry.measurement`, `entry.tabular_tree`, `entry.definitions`, `entry.run` |
| Generic, for any slot a plugin adds | `entry.WKlogic` — names are read from the installed model when you use them |
| With an injected class | `entry.section("WKlogic", schema=WKlogic)`, `entry.sections("run", schema=Run2)` |

Below the slot, every step is defined by your model: `entry.data.peaks[0].position`,
`entry.run[0].convergence[0].reached`, `entry.WKlogic.chains[0].target.formula`.
`entry.metadata` is the entry's search metadata; the archive's own `metadata` section is
`entry.archive.metadata`.

## Inject your schema { #inject }

Pass the class you expect; the SDK checks the entry against it and types the result.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_get"
    ```

=== "Dependency injection"

    ```python
    --8<-- "tests/snippets/data/test_foundation.py:found_di"
    ```

`Entry.get("…", client=client, schema=ELNSample)` returns the same object as
`Entry("…", client=client)` — one per ID — typed `Entry[ELNSample]`, so the editor and
mypy know `entry.data` is an `ELNSample`. A different class raises
`DataModelMismatchError`. A generated `DataModelBinding` is accepted too and compares
fields, so a local copy of a deployment's class works when the fields match. `schema=` also
takes a definition ID, an entry, a schema package, `plugins.<name>`, and more — see
[Using schemas: every case](using-schemas.md#schema-values).

**What the editor knows without stubs:** every SDK operation, its parameters and
return types; which class `entry.data` is (from `schema=`); the class's field names.
Field *value* types need generated stubs ([Optional editor stubs](plugins.md#editor-stubs)).

For the whole archive in one request, add `prefetch="*"`; `entry.archive.native` is
then NOMAD's own `EntryArchive`, for functions that expect one:

```python
--8<-- "tests/snippets/data/test_plugins.py:complete_archive"
```

## Bring your model { #your-models }

Three ways to model, all handled the same way by the SDK.

### On NOMAD's concepts { #concepts }

A sample is an `Entity`, annealing and XRD are `Activity`s, and a `Workflow` links
them. NOMAD's base sections then give names, dates, and links, and your normalizers
compute derived values.

=== "The plugin's schema"

    ```python
    --8<-- "tests/snippets/data/fixtures/oasis_plugins/zeiss_lab/schema.py"
    ```

=== "Build and normalize"

    ```python
    --8<-- "tests/snippets/data/test_foundation.py:found_zeiss_build"
    ```

    Output:

    ```text
    True True
    20190.0 kelvin * minute
    ['3.1358 Å', '1.9202 Å']
    ```

=== "Write and read with the SDK"

    ```python
    --8<-- "tests/snippets/data/test_foundation.py:found_zeiss_sdk"
    ```

    Output:

    ```text
    Wafer W-03 120.0 nanometer
    2
    ```

    `sample=sample_entry.data` is written as a reference to the sample entry
    (`../upload/archive/<id>#/data`), so NOMAD and the SDK follow it later.

### Extending a Central plugin { #subclasses }

Subclasses fill NOMAD's existing places: a `Run2` is stored in `run`, a `Calc2` in
`run.calculation`, and anything that works with `Run`/`Calculation` finds them.

=== "The plugin's schema"

    ```python
    --8<-- "tests/snippets/data/fixtures/oasis_plugins/sim_lab/schema.py"
    ```

=== "Read"

    ```python
    --8<-- "tests/snippets/data/test_foundation.py:found_sim"
    ```

    Output:

    ```text
    Run2 True True
    Calc2 True relax-1
    ```

### From the metamodel only { #metamodel }

An Oasis may invent its own concepts — here `Chain` and `Mths`, inheriting nothing from
NOMAD — and add a top-level slot `WKlogic` next to `data` and `workflow2`.

=== "The plugin's schema"

    ```python
    --8<-- "tests/snippets/data/fixtures/oasis_plugins/wk_lab/schema.py"
    ```

=== "Read"

    ```python
    --8<-- "tests/snippets/data/fixtures/oasis_plugins/wk_demo.py:wk_read"
    ```

    Output:

    ```text
    door logic
    a*x+b
    exp(-t/tau) 0.7
    {'WKlogic': {'chains': {'weight': '*'}}}
    ```

=== "Show the path"

    ```python
    --8<-- "tests/snippets/data/fixtures/oasis_plugins/wk_demo.py:wk_show_path"
    ```

    Output:

    ```text
    entry E_wk (project UPW)
    /WKlogic  WKlogic  (wk_lab.schema.WKlogic)
      /WKlogic/chains/0  Chain  (wk_lab.schema.Chain)
        target -> ../upload/archive/E_wk2#/WKlogic/methods/0  =  Mths at /WKlogic/methods/0
    ```

Navigation, units, references across entries, `A` paths, checks, and writing all work.
What NOMAD itself cannot do for such concepts is *interpret* them: its workflow view and
`results` summary know `Workflow`, `Entity`, `Activity` — not `Chain`. The more of your
model builds on NOMAD's concepts, the more NOMAD shows for it.

## When a model is not installed { #not-installed }

Typed access needs the model on your machine. When it is missing — a plugin not installed,
a schema file you cannot read, or one written by another NOMAD version — the data is still
there: read it by key or by path. Attribute access says what is missing and how to get it.

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_untyped"
```

Output:

```text
XPS of W-03
XPS of W-03
XPS of W-03
/data is hu_lab.schema_packages.xps.XPSMeasurement, whose model is not available here, so typed access (.name) is not possible.
  Install the plugin that provides it: nomad-api plugins sync --url https://nomad.example.org/nomad-oasis/api/v1 (lists and installs the deployment's plugins).
  Read it untyped: entry.at("#/data"), keys like ["name"], or .raw for dot access.
```

| Access | Without the model |
| --- | --- |
| `entry.data["regions"][0]["peaks"]` | ✓ stored values (an `UntypedSection`, which is a `dict`) |
| `entry.at("#/data/regions/0/peaks")` | ✓ |
| `entry.data.raw.regions[0].peaks` | ✓ dot access, explicitly raw: values as stored (SI), no units |
| `entry.data.regions`, `Entry.get(..., schema=X)` | `ModelNotInstalledError` with the fix |
| `hasattr(entry.data, "regions")` | `False` (the error is an `AttributeError`) |

The suggested fix depends on where the model comes from: a plugin
(`nomad-api plugins sync --url … --only <plugin>`, with the version once the deployment's
`/info` has been read), a schema file in a project you cannot see (ask its owner or use a
published copy), a pinned definition (`nomad-api schema generate --definition-id …`), or a
schema file that this nomad-lab cannot read. Building the message never sends a request.
NOMAD's `results` summary stays typed in every case: it is part of NOMAD itself.

## Reading and writing { #read-write }

| | Your machine needs | The deployment needs |
| --- | --- | --- |
| Reading typed data | Your model installed or imported | — |
| Writing data | Your model | The model too: the plugin installed there, or a schema file in a project (`project.schemas.create`) |

When the model is missing on your machine, data is kept as a plain mapping and an
`UntypedDataWarning` names the plugin to install. When it is missing on the deployment,
writing raises `ProcessingFailedError` with NOMAD's message. See
[Custom schemas and ELN data](custom-schemas.md) for writing.

## Definitions, inheritance, and units { #schema }

Every section has NOMAD's `m_def`; quantities and subsections are in `all_quantities`
and `all_sub_sections`. Values with units use NOMAD's Pint registry.

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_definition"
```

Unset quantities follow NOMAD's semantics and are `None`.

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_unset"
```

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_unknown"
```

!!! warning "Match the deployment"

    An Oasis should publish its plugin and version. Install the version the deployment
    runs; `client.data.deployment.compatibility()` tells you what differs. The SDK
    never downloads or executes Python code from a server.
