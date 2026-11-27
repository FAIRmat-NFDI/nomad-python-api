# Data

NOMAD keeps research data in several places at once. Files, records, parsed data,
and search summaries each live in the system that suits them. The SDK's data layer
presents them as **one connected set of Python objects**, in the same shape as the
NOMAD web interface.

!!! info "In development"
    The data layer is being built in increments on the `dev/feat/nomad-data` branch.
    This section grows as each part lands. Pages describe only what is available.

## The NOMAD data model in one picture

```mermaid
flowchart LR
    project["Project<br/>(REST: upload)"] --> raw["Raw files<br/>your original files"]
    raw -- "a parser recognises<br/>a mainfile" --> entry["Entry<br/>one result per mainfile"]
    entry --> metadata["Metadata<br/>small, searchable summary"]
    entry --> archive["Archive data<br/>run · data · workflow2 · results"]
    archive -. "m_def" .-> schema["Schema<br/>core · plugin · custom"]
    archive -. "references" .-> archive
```

| Concept | What it is | Where NOMAD stores it |
| --- | --- | --- |
| **Project** | The container you create, share, and publish. NOMAD's REST API calls it an *upload*; the GUI calls it a *project*. | MongoDB record + a folder of files |
| **Raw files** | Your original files, kept unchanged | File storage (a folder while unpublished, a zip after publishing) |
| **Entry** | One result NOMAD found in your files: each file a parser recognises (a *mainfile*) becomes one entry | MongoDB record |
| **Metadata** | The entry's small summary used for search: IDs, mainfile, authors, formula, method | Search index |
| **Archive data** | The entry's full parsed data as a tree of sections and quantities, such as `run`, `data`, `workflow2`, `results` | Archive files with a table of contents for partial reads |
| **Schema** | The definition of each section: quantities, types, shapes, units | NOMAD core, installed plugins, or custom schemas inside a project |

## Values and units

NOMAD stores every number in SI units and keeps the unit in the schema, not next to the
number. The SDK joins them again, so you can read a stored energy in electronvolts or a
length in ångström. See [Units and quantities](units.md).

## How the SDK is organised

The data layer sits on the same secure request pipeline as the identity features:

| Layer | For | Shape |
| --- | --- | --- |
| **Data objects** | Everyday data work | Projects, files, entries, and archive sections as connected objects |
| **Operations** | Advanced users and tool builders | One typed call per REST operation, with the same names as the REST API |
| **Pipeline** | Every request | Credentials, scopes, TLS, timeouts, size limits, streaming, typed errors |
