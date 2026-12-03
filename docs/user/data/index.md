# Data

The Data API combines authenticated NOMAD operations with lazy resource objects and
NOMAD's own typed Metainfo classes. The SDK holds NOMAD's foundation; you bring your
models — Central's, an Oasis plugin's, or your own — and inject them where you expect
them ([Foundation and your models](typed-data.md)).

```bash
pip install "nomad-python-api[data]"    # foundation + Central's simulation schemas
pip install "nomad-python-api[core]"    # foundation only: bring your own models
```

```python
entry = client.data.entry("ENTRY_ID")
energy = entry.run[0].calculation[-1].energy.total.value
print(energy.to("eV"))
```

```mermaid
flowchart LR
    Scientist --> Resource[Project / Entry / Query]
    Resource --> SDK[SDK transport and cache]
    SDK --> REST[NOMAD Central or Oasis]
    SDK --> Native[nomad-lab and installed plugin classes]
```

## NOMAD archive relationship model { #relationship-model }

An entry archive is the root. Core NOMAD sections describe normalized results,
workflows, and optional custom `data`. Installed schema plugins add domain sections;
for simulation data, the run plugin supplies runs, systems, methods, and calculations.
An Oasis plugin can supply a different `data` hierarchy without changing the core
archive contract.

```mermaid
erDiagram
    ENTRY_ARCHIVE ||--o{ RUN : contains
    RUN ||--o{ SYSTEM : contains
    RUN ||--o{ METHOD : contains
    RUN ||--o{ CALCULATION : contains
    CALCULATION }o--o| SYSTEM : system_ref
    CALCULATION }o--o| METHOD : method_ref
    ENTRY_ARCHIVE ||--o| RESULTS : normalizes
    ENTRY_ARCHIVE ||--o| WORKFLOW : describes
    WORKFLOW ||--o{ TASK : contains
    TASK ||--o{ WORKFLOW_LINK : inputs_outputs
    WORKFLOW_LINK }o--|| SECTION : references
    ENTRY_ARCHIVE ||--o| CUSTOM_DATA : data
    SECTION ||--o{ PLUGIN_SECTION : base_of
    PLUGIN_SECTION ||--o{ CUSTOM_DATA : defines

    ENTRY_ARCHIVE {
        string entry_id
    }
    SECTION {
        string m_def
        string archive_path
    }
    RUN {
        string program
    }
    SYSTEM {
        string atoms
    }
    METHOD {
        string parameters
    }
    CALCULATION {
        string energies
    }
    RESULTS {
        string normalized_summary
    }
    WORKFLOW {
        string workflow_type
    }
    TASK {
        string task_name
    }
    WORKFLOW_LINK {
        string target_reference
    }
    PLUGIN_SECTION {
        string qualified_m_def
    }
    CUSTOM_DATA {
        string central_or_oasis_schema
    }

    classDef core fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef plugin fill:#fef3c7,stroke:#b45309,color:#451a03
    classDef custom fill:#f3e8ff,stroke:#7e22ce,color:#3b0764
    class ENTRY_ARCHIVE,RESULTS,WORKFLOW,TASK,WORKFLOW_LINK,SECTION core
    class RUN,SYSTEM,METHOD,CALCULATION,PLUGIN_SECTION plugin
    class CUSTOM_DATA custom
```

<span class="legend-chip legend-core">Blue</span> is NOMAD core,
<span class="legend-chip legend-plugin">amber</span> is an installed domain plugin,
and <span class="legend-chip legend-custom">purple</span> is deployment/project-specific
data. Optional relationships use `o`; collections use the many-side crow's foot.

### How the SDK walks the model

```mermaid
flowchart LR
    Entry[Entry] -->|entry.archive / entry.run / entry.results| Section[Native section]
    Section -->|client.data.context| Context[SectionContext]
    Context -->|parent / children| Containment[Containment walk]
    Reference[system_ref / method_ref / custom reference] -->|client.data.resolve| Target[Native target]
    Link[workflow input or output] -->|link.target| Target
    Context -->|reference / locator| Portable[Portable worker identity]
    Context -->|referenced_by| Reverse[Incoming-reference query]
    Entry -->|entry.at path| KnownPath[Known dynamic path]

    classDef sdk fill:#dcfce7,stroke:#15803d,color:#052e16
    class Context,Containment,Target,Portable,Reverse,KnownPath sdk
```

| Starting point | Relationship to follow | SDK operation | Result |
| --- | --- | --- | --- |
| `Entry` | Top-level containment | `entry.data`, `.results`, `.workflow2`, `.run`, or any slot a plugin adds (`entry.WKlogic`) | Native section or mapping fallback |
| Native section | Parent or children | `client.data.context(section).parent/.children` | Contexts preserving native identity |
| Calculation/custom reference | Exact referenced object | `client.data.resolve(reference)` | Native target, typed when known |
| Workflow input/output | Link target | `link.target` | Cached native target |
| Native section | Portable identity | `context.reference` or `.locator` | Token-free worker-safe identity |
| Native section | Incoming references | `context.referenced_by()` | Lazy indexed `EntryQuery` |
| Entry plus known path | Dynamic archive value | `entry.at("#/...")` | Section, mapping, or terminal value |

Continue with [Navigate relationships and references](navigation.md) for executable
notebook examples and edge cases.

### Navigation compass

| Desired movement | Starting object | Operation |
| --- | --- | --- |
| Into a child | Section | Normal attribute/index: `run.calculation[0]` |
| Back to the parent | Section | `client.data.context(section).parent` |
| Inspect direct children | Section | `client.data.context(section).children` |
| Follow a reference forward | Reference value | `client.data.resolve(reference)` |
| Find references pointing backward | Target section | `client.data.context(section).referenced_by()` |
| Follow workflow input/output | `LinkView` | `link.target` |
| Move to another entry/project | Portable reference | `client.data.resolve(reference_text)` |
| Read a known path | Entry | `entry.at("#/run/0/system/0")` |
| Move previous/next in a repeated subsection | Python sequence | `sections[index - 1]` / `sections[index + 1]` after bounds checks |

The SDK does not invent `.next()` or `.previous()` for unordered scientific
relationships. Ordering belongs to the native repeating subsection or query. Use
indices for archive lists and `sort_by(...)` before moving through query results.

### Different ways to reach the same data

These forms are intentionally available because notebooks, reusable pipelines, REST
integrations, and Oasis fallback have different needs.

=== "Object constructor"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_by_id"
    ```

    Best when a function starts from a known entry ID. It is explicit and IDE-friendly.

=== "Chained from the project"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_in_project"
    ```

    Best when the project is already in scope or project membership matters.

=== "Portable reference"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_by_reference"
    ```

    Best across notebook cells, process boundaries, checkpoints, and HPC jobs.

=== "Known archive path"

    ```python
    --8<-- "tests/snippets/data/test_archive_objects.py:objects_at"
    ```

    Best for dynamic or deployment-specific schemas when the exact path is known.

=== "Raw operation (advanced)"

    ```python
    result = client.entries.get_archive(
        "ENTRY_ID_FROM_NOMAD",
        required={"results": "*"},
    )
    results = result.archive["results"]
    ```

    Best at a REST boundary or when the wire response itself is required. Prefer
    object navigation for ordinary scientific analysis.

| Need | Prefer | Why |
| --- | --- | --- |
| Interactive exploration | Entry/project objects | Short, discoverable, cached |
| Strict reusable analysis | `Entry.get(id, client=client, schema=Model)` | Injected, checked schema and IDE type |
| Unknown Oasis schema | `entry.at()` | Works with mapping fallback |
| Distributed work | Portable reference/locator | No live client or credential serialization |
| REST adapter/debugging | Operation group | Exact request/response contract |

## Examples { #examples }

Every guide example is executable under `tests/snippets/data` and runs in CI.

## Create, read, update, delete { #crud }

Resource objects expose common project, entry, file, and dataset workflows; explicit
confirmation remains required for destructive and publishing actions.

## Start here

| Goal | Page |
| --- | --- |
| Create/open projects and files | [Objects](objects.md) |
| Read metadata and search | [Entries](entries.md), [Search](search.md) |
| Navigate archive values | [Native archive objects](archive-objects.md) |
| Follow parents, children, references, and workflow links | [Relationships and references](navigation.md) |
| Control archive loading | [Load archive data](archive.md) |
| Work with simulation/ELN/workflows | [Simulation](simulation.md), [ELN](eln.md), [Workflows](workflows.md) |
| Understand Python types | [Native typed data](typed-data.md) |
| Connect an Oasis schema plugin | [Schemas and parsers](schemas-parsers.md), [Oasis plugins](plugins.md) |
| Inspect REST/API details | [Python API](api.md), [REST](rest.md) |

## Boundary

The SDK owns requests, retries, deadlines, streaming, identity mapping, and archive
loading. `nomad-lab` and installed plugins own section definitions, inheritance,
references, units, and validation. If an Oasis plugin is unavailable locally, its
payload remains an explicit mapping rather than an invented SDK class.
