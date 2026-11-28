# Data

Put research data into NOMAD and work with it from Python: create projects from your
files, browse them, and read the parsed results as connected, typed objects:

```python
from nomad_python_api.data import Project

project = Project("UP1", client=client)
entry = project["relax/vasprun.xml"].entry
energy = entry.run[0].calculation[-1].energy.total.value
print(energy.eV)
```

Every step is an object that knows its neighbours: a project its files and entries, a
file the entry parsed from it, an entry its archive, and a reference the section it
points to, even in another project. Names follow NOMAD's web interface and schemas, so
the path you see in NOMAD is the path you write. Values come back with their units.

Two styles are available and can be mixed:

- **Data objects** (`Project(…, client=client)`, `Entry(…)`, `Entries(…)`, or
  chained as `client.data.…`): projects, files, entries, and archive sections. Start here.
- **Operation groups** (`client.uploads`, `client.raw`, `client.entries`,
  `client.datasets`, `client.metainfo`): each method mirrors one NOMAD REST operation,
  with the same parameter names. Every guide page shows the matching operation in a tab.

Data written by NOMAD Central and by an Oasis works the same way; only the
[endpoint](../identity/sign-in.md#connect-to-an-oasis) differs. The typed classes come
from NOMAD 2.0.1; see [Typed data](typed-data.md).

## Start here

- [Getting started with data](getting-started.md): one script from files to published
  results.
- [Explore data you know nothing about](explore.md): start from a sample's lab ID and
  find its type, values, project, simulation, measurements, and similar samples, by
  following objects.
- [Discover what a deployment offers](discover.md): its parsers, plugins, and schema
  packages, and `describe()` on every class, piece of data, and search field.
- [How data objects work](objects.md): the object chain, lazy loading, one object per ID,
  references, and every way to name a project or entry.

## Guides { #examples }

| Group | Page | What you do |
| --- | --- | --- |
| **Projects** | [Upload and process data](upload.md) | Create, list, rename, process, publish, export, and delete projects (REST: uploads) |
| | [Administer projects and datasets](admin.md) | Members and roles, ownership, embargo and publication, datasets as objects, bundles |
| | [Raw files](raw-files.md) | Paths in every form, browse folders, read, download, upload, create, and delete files |
| **Entries** | [Entries and metadata](entries.md) | Search entries, read and edit metadata, aggregations, raw files of entries |
| | [Search entries and build tables](search.md) | `Entries(client=client).filter(F.…)`: typed fields, units, `of_type`, sort, values, tables, counts |
| | [Navigate archive data](archive-objects.md) | `entry.run[0].system[-1].atoms`: sections, lists, units, references, loading |
| | [Typed data: NOMAD's data model](typed-data.md) | A class per NOMAD definition: `isinstance`, inheritance, units, datetimes, schema descriptions |
| | [Simulation data](simulation.md) | Program, method, structures, energies, forces, band gaps, DOS |
| | [Workflows](workflows.md) | `workflow2`: inputs, outputs, tasks across entries and projects |
| | [Lab data: samples, processes, analyses](eln.md) | ELN entities and activities, `ReadableIdentifiers`, references from lab work to simulations |
| | [Custom schemas and ELN data](custom-schemas.md) | Typed custom data, your `schemas.py`, drift checks, creating entries, saving ELN changes, publishing schemas |
| | [Oasis plugins](plugins.md) | Sections an Oasis's plugins install: typed reading at any depth, your classes for them (`to_python()`), creating and extending |
| | [Archive queries](archive.md) | Select archive branches for one or many entries, download archives, schema packages |
| **Collections** | [Datasets](datasets.md) | Group entries, assign DOIs |
| **Values** | [Units and quantities](units.md) | Read stored values in eV, Å, °C, and other units |

### Create, read, update, delete { #crud }

| Object | Create | Read | Update | Delete |
| --- | --- | --- | --- | --- |
| Project | `Project.create(client=…)`, `Data(client=…).import_bundle()` | `Project(id, client=…)`, `Project.list(client=…)`, `project.metadata`, `project.members` | `rename()`, `add_member()`, `remove_member()`, `set_embargo()`, `transfer_ownership()`, `reprocess()`, `publish()`, `lift_embargo()` | `delete_project(confirm=True)` |
| Folder, file | `folder.create_folder()`, `folder.upload_files()` | `project[path]`, iterate, `read_text()`, `download_file()` | `upload_files(replace_existing=True)` | `delete_file(confirm=True)`, `delete_folder(confirm=True)` |
| Entry | `project.create_entry(data, file_name=…)`; NOMAD also creates entries for every mainfile it parses | `Entry(id, client=…)`, `project.entries`, `file.entry`, `Entries(client=…).filter()` | `entry.metadata.<field> = …`, `save_changes()` | Delete its mainfile |
| Archive section | Parsers write parsed data; you write `data` with `create_entry()` | `entry.run`, `entry.results`, `entry.workflow2`, `entry.data` | `entry.data.<name> = …`, `entry.save_changes()` for ELN and custom data; parsed data is read-only | — |
| Custom schema | `project.schemas.publish(*classes)`, or upload a schema file | `project.schemas`, `entry.data.m_definition` | Publish again | Delete its file |
| Dataset | `Dataset.create(client=…, name=…)` | `Dataset(id, client=…)`, `Datasets(client=…)`, `find()`, `dataset.entries`, `entry.datasets` | `add_entries()`, `remove_entries()`, `assign_doi(confirm=True)` | `delete(confirm=True)` |

See [Administer projects and datasets](admin.md) for members, ownership, publication,
and datasets.

## How NOMAD organises data { #data-model }

```mermaid
flowchart LR
    upload["Project<br/>(REST: upload)"] --> raw["Raw files<br/>your original files"]
    raw -- "a parser recognises<br/>a mainfile" --> entry["Entry<br/>one result per mainfile"]
    entry --> metadata["Metadata<br/>small, searchable summary"]
    entry --> archive["Archive data<br/>run · data · workflow2 · results"]
    archive -- "references" --> archive
```

| Concept | What it is | Where NOMAD keeps it | In the SDK |
| --- | --- | --- | --- |
| **Project** | The container you create, share, and publish. The REST API calls it an *upload*. | A database record and a folder of files | `Project` |
| **Raw files** | Your original files, kept unchanged | File storage: a folder while unpublished, a zip after publishing | `RawDir`, `RawFile` |
| **Entry** | One result NOMAD found in your files. Each file a parser recognises (a *mainfile*) becomes one entry. | A database record | `Entry` |
| **Metadata** | The entry's small summary used for search: IDs, mainfile, authors, formula, method | The search index | `EntryMetadata` |
| **Archive data** | The entry's full parsed data as a tree of sections and quantities | Archive files that support partial reads | `Section`, `SectionList` |
| **Schema** | The definitions of sections and quantities: built in, from Oasis plugins, or custom | NOMAD's code, plugins, or schema files in projects | `nomad_python_api.models`, `section.m_definition` |

NOMAD stores each number in the unit of its definition, SI for the built-in simulation
quantities, and keeps the unit in the schema. See
[Units and quantities](units.md) for reading values in other units.

## API reference

- [Quick reference](quick-reference.md) lists one line per task: object call, operation, and example page.
- [Python API](api.md) covers the data objects, the operation groups, their parameters
  and return models, accepted input forms, and the errors they raise.
- [REST API](rest.md) maps every SDK method to its NOMAD REST route, scope, and fields.
