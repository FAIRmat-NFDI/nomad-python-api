# Data

Put research data into NOMAD and get it back: upload files, follow their
processing, browse the raw files, search entries, and read the parsed archive
data. Two styles are available and can be mixed:

- **Data objects** (`client.data`): connected objects such as projects and entries,
  which lead from one to the next. Start here.
- **Operation groups** (`client.uploads`, `client.raw`, `client.entries`, …): each
  method mirrors one NOMAD REST operation, with the same parameter names.

!!! info "In development"
    The data layer is being built in increments. This section grows as each part
    lands and describes only what is available.

## Summary

| Task | Use | Works with |
| --- | --- | --- |
| [Work with data objects](objects.md) | `client.data` | Projects, their files and entries, and entry metadata as connected objects |
| [Upload and process data](upload.md) | `client.uploads` | An upload: your files, members, processing state, publishing |
| [Browse and transfer raw files](raw-files.md) | `project["relax/POSCAR"]`, `client.raw` | Files and folders inside a project |
| [Find entries and read metadata](entries.md) | `client.entries` | Entries and their searchable metadata |
| [Read archive data](archive.md) | `client.entries`, `client.metainfo` | The parsed data of an entry and its schema |
| [Collect entries in datasets](datasets.md) | `client.datasets` | Named, citable collections of entries |
| [Work with units](units.md) | `nomad_python_api.units` | Stored SI values and their units |

## How NOMAD organises data { #data-model }

```mermaid
flowchart LR
    upload["Upload<br/>(GUI: project)"] --> raw["Raw files<br/>your original files"]
    raw -- "a parser recognises<br/>a mainfile" --> entry["Entry<br/>one result per mainfile"]
    entry --> metadata["Metadata<br/>small, searchable summary"]
    entry --> archive["Archive data<br/>run · data · workflow2 · results"]
```

| Concept | What it is | Where NOMAD keeps it |
| --- | --- | --- |
| **Upload** | The container you create, share, and publish. The NOMAD web interface calls it a *project*. | A database record and a folder of files |
| **Raw files** | Your original files, kept unchanged | File storage: a folder while unpublished, a zip after publishing |
| **Entry** | One result NOMAD found in your files. Each file a parser recognises (a *mainfile*) becomes one entry. | A database record |
| **Metadata** | The entry's small summary used for search: IDs, mainfile, authors, formula, method | The search index |
| **Archive data** | The entry's full parsed data as a tree of sections and quantities | Archive files that support partial reads |

NOMAD stores every number in SI units and keeps the unit in the schema. See
[Units and quantities](units.md) for reading values in other units.

## Workflows { #examples }

- [Work with data objects](objects.md): open, list, and create projects, walk to their
  entries, read and edit entry metadata, and pass objects between scripts as references.
- [Upload and process data](upload.md): create an upload from files, wait for processing,
  edit its metadata and members, publish it, export it as a bundle, or delete it.
- [Raw files](raw-files.md): name files and folders with paths, browse folders, go between
  files and entries, read and download files, upload more files, create folders, and
  delete files.
- [Entries and metadata](entries.md): search entries, choose the metadata fields to return,
  count with aggregations, edit entry metadata, and download an entry's files.
- [Archive data](archive.md): read the parts of an archive you need, for one entry or many,
  download full archives, and look up schema packages.
- [Datasets](datasets.md): collect entries into named datasets, assign DOIs, and delete
  datasets.
- [Units and quantities](units.md): read stored values in eV, Å, °C, and other units.

## API reference

- [Python API](api.md) covers the operation groups, their parameters and return models,
  and the errors they raise.
- [REST API](rest.md) maps every SDK method to its NOMAD REST route, scope, and fields.
