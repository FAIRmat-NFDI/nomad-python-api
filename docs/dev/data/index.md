# Data layer architecture

The data layer turns NOMAD's REST operations for projects (uploads), raw files, entries,
archives, datasets, and schemas into connected, typed Python objects. This page shows
how the parts fit together and records the rules each part follows; the
[Data guide](../../user/data/index.md) shows how to use them.

## Layers

```mermaid
flowchart TB
    subgraph L3["Data objects: client.data"]
        nd[Data] --> project[Project] --> files[RawDir / RawFile]
        project --> entries[Entry] --> archive[ArchiveRoot / Section / SectionList]
        nd --> query[EntryQuery · F fields] --> entries
        nd --> ds[Datasets / Dataset]
        entries --> graph[WorkflowGraph]
        archive --> refs[ArchiveReference]
    end
    subgraph Types["Types"]
        models["models: 892 generated classes<br/>(NOMAD 2.0.1 + plugins)"]
        custom["data/_schemas: classes built from<br/>a project's schema definitions"]
        user["schema.CustomSection:<br/>the user's schemas.py"]
        units[units.Quantity]
    end
    subgraph L2["Operations: REST 1:1"]
        uploads[client.uploads] --- raw[client.raw] --- entryops[client.entries] --- datasets[client.datasets] --- metainfo[client.metainfo]
        ids["_core/_ids: every input form → ID"]
    end
    subgraph L1["RequestPipeline"]
        json[send: bounded JSON] --- stream[stream: chunked download] --- upload[send: multipart / content upload]
    end
    archive -.-> models & custom
    custom -.-> user
    models -.-> units
    L3 --> L2 --> L1 --> nomad[(NOMAD API)]
```

Data objects call operations; operations call the pipeline. Nothing above the pipeline
creates HTTP requests, so every request gets the same endpoint binding, scope checks,
credential handling, TLS, timeouts, and error mapping. Types never send requests,
except that building a custom schema's classes reads its schema entry once per client.

| Package | Layer | Responsibility |
| --- | --- | --- |
| `_core/_pipeline.py`, `_core/_files.py`, `_core/_paths.py` | L1 | Bounded JSON, streamed transfers, atomic local files, upload paths and archive checks |
| `uploads/`, `raw/`, `entries/`, `datasets/`, `metainfo/` | L2 | One method per REST operation, typed request and response models, typed errors |
| `_core/_ids.py`, `_core/_references.py` | L2 | Accepted input forms (`UploadLike`, `EntryLike`, `DatasetLike`) and `nomad:` references |
| `data/` | L3 | Projects, files, entries, archive sections, queries, datasets, workflow graphs, custom schemas |
| `models/` | Types | Generated classes and definitions; `models/_generated` is written by `tools/codegen` |
| `schema.py`, `units.py` | Types | Declarations for a user's `schemas.py`; unit-aware quantities |

## Flows

### Upload, process, read { #flow-upload }

```mermaid
sequenceDiagram
    participant User as Script
    participant Data as client.data
    participant Ops as client.uploads / client.entries
    participant NOMAD
    User->>Data: create_project(name=…, files=[…])
    Data->>Ops: uploads.create (streamed multipart)
    Ops->>NOMAD: POST /uploads
    NOMAD-->>Ops: upload, process_status PENDING
    loop until processed (2 s → 15 s)
        Data->>Ops: uploads.get
        Ops->>NOMAD: GET /uploads/{upload_id}
    end
    User->>Data: project["relax/vasprun.xml"].entry
    Data->>Ops: raw.get_rawdir
    Ops->>NOMAD: GET /uploads/{upload_id}/rawdir/relax/vasprun.xml
    User->>Data: entry.run[0].calculation[-1].energy
    Data->>Ops: entries.get_archive(required={"run": "*"})
    Ops->>NOMAD: POST /entries/{entry_id}/archive/query
    NOMAD-->>Data: run section (JSON)
    Data-->>User: Calculation section, Quantity in J
```

### Processing states { #flow-states }

```mermaid
stateDiagram-v2
    [*] --> PENDING: create, upload files, reprocess
    PENDING --> RUNNING
    RUNNING --> SUCCESS
    RUNNING --> FAILURE: parser errors, stop_processing
    SUCCESS --> PENDING: files changed (trigger_processing)
    SUCCESS --> Published: publish(confirm=True)
    Published --> [*]
```

The diagram simplifies NOMAD's process statuses (`READY`, `PENDING`, `RUNNING`,
`WAITING_FOR_RESULT`, `SUCCESS`, `FAILURE`); publishing sets the separate `published`
flag. `UploadPoller` and `wait_until_processed` wait while `process_running` is true;
writes that trigger processing (`upload_files`, deletes, `save_changes`) wait by default.

### Data model { #flow-model }

```mermaid
erDiagram
    PROJECT ||--o{ RAW_FILE : contains
    PROJECT ||--o{ ENTRY : "processed into"
    RAW_FILE ||--o| ENTRY : "mainfile of"
    ENTRY ||--|| METADATA : "searchable summary"
    ENTRY ||--|| ARCHIVE : "parsed data"
    ARCHIVE ||--o{ SECTION : "run, results, workflow2, data, …"
    SECTION }o--|| DEFINITION : "m_def"
    DEFINITION }o--o| SCHEMA_ENTRY : "custom: defined in"
    SECTION }o--o{ SECTION : "references (also across entries and projects)"
    DATASET }o--o{ ENTRY : collects
```

## Pipeline (L1)

### Pipeline transfers

`RequestPipeline` has three transfer forms. All share one request path (`_call`), so
status mapping, content-encoding checks, redaction, and pool-timeout handling stay
identical.

| Method | Body | Response | Bounds |
| --- | --- | --- | --- |
| `send(..., json_body=…)` | JSON | Parsed JSON | 256 KiB response limit |
| `send(..., files=…)` / `send(..., content=…)` | Multipart files or a byte stream, read in chunks | Parsed JSON | Optional `overall_timeout`; each file read checks it |
| `stream(..., sink=…)` | JSON or none | Chunks passed to `sink` | 64 KiB chunks, optional `max_bytes`, optional `overall_timeout` |

- The per-phase network timeouts (`NetworkTimeouts`) still bound inactivity. The overall
  timeout adds a total budget for long transfers.
- Responses must use identity encoding, because the SDK requests `Accept-Encoding: identity`
  so size limits apply to real bytes.
- Transport and deadline failures raise SDK errors without exception context, so tokens
  and internal details cannot leak through chaining.
- Uploads are never replayed. A failure after sending is reported, not retried.

```mermaid
sequenceDiagram
    participant Op as Operation
    participant P as RequestPipeline
    participant N as NOMAD
    Op->>P: stream(operation, sink, max_bytes, overall_timeout)
    P->>P: scope + granted checks, token, deadline start
    P->>N: GET … (Accept-Encoding: identity)
    N-->>P: 200 + body chunks
    loop each 64 KiB chunk
        P->>P: deadline check, byte budget
        P->>Op: sink(chunk)
    end
    P-->>Op: total bytes
```

### Local files

`_core/_files.write_file` writes downloads safely:

1. Refuse a folder target, and refuse an existing file unless `replace_existing=True`.
2. Write to a temporary `.part` file in the destination folder.
3. Move it into place only after the transfer finishes. Without `replace_existing`, the
   move is an atomic link that fails if the file appeared meanwhile.
4. Remove the partial file on any failure, including interrupted downloads.

### Units

`nomad_python_api.units` wraps pint. NOMAD stores SI values and keeps units in schema
definitions, so archive quantities become `units.Quantity(magnitude, schema_unit)`.
Unit attributes (`q.eV`) are resolved at runtime and offered for completion only within
the quantity's dimension. Lists convert element by element, so numpy is optional.

pint is a core dependency (`pint>=0.24.4,<0.27`). pint 0.26 needs Python 3.12 and 0.25
needs 3.11, so the lock resolves a version per interpreter and keeps the 3.10 floor.

### Scopes

`Scope` lists the scope names NOMAD 2.0.1 declares on its routes, including the data
scopes `uploads:process/publish/assign_doi/export/import`, `entries:read/write`,
`datasets:*`, `metainfo:read`, `graph:read`, and the read scopes of the discovery routes
(`info:read`, `schemas:read`, `apps:read`, `suggestions:read`, `systems:read`), each read from
NOMAD 2.0.1's route declarations. A unit test pins the members to the server
catalog. `Scope.resource` and `Scope.action` split a value the way NOMAD's own enum does.

## Operations (L2)

### Upload operations (`client.uploads`)

`uploads/_operations.py` registers each REST route once (`_OPS`), with its method, path,
and scopes from NOMAD 2.0.1's route declarations. Methods take REST names unchanged.

| Rule | Where |
| --- | --- |
| Reads map 404 to `UploadNotFoundError` | `_send_read` |
| Writes never retry. Transport failures, invalid replies, 5xx, and unexpected 2xx raise `DataWriteOutcomeUnknownError`; 400/409/422 raise `UploadRequestError`; 404 raises `UploadNotFoundError`; 401/403/429 keep their identity errors | `_write` |
| A pool timeout means the request was not sent, so it keeps `PoolTimeoutError` | `_write` |
| `publish_directly=True` uses a separate operation that also requires `uploads:publish` (the server route checks only `uploads:write`) | `_OPS["create_published"]` |
| Server-side options `local_path`, `example_upload_id` (in `extra_query`), `Upload-Token`, `to_central_nomad`, and `wait_for_processing` are not sent | `create`, `begin_publish` |
| Response models ignore unknown fields, so server additions do not break clients, and server file-system paths are dropped | `uploads/_models.py` |

Processing follows NOMAD's `ProcessStatus` (`nomad/models/common.py`). `UploadPoller`
polls `GET /uploads/{upload_id}` with intervals growing from 2 s to 15 s, within a finite
timeout:

```mermaid
stateDiagram-v2
    [*] --> PENDING : create / process / publish
    PENDING --> RUNNING
    RUNNING --> WAITING_FOR_RESULT
    WAITING_FOR_RESULT --> RUNNING
    RUNNING --> SUCCESS
    RUNNING --> FAILURE
    SUCCESS --> PENDING : add/delete files, reprocess
    FAILURE --> PENDING : reprocess
    SUCCESS --> DELETED : delete (unpublished only)
    note right of RUNNING : poller waits (bounded)\nProcessingTimeoutError keeps the last snapshot
```

### Raw-file operations (`client.raw`)

`raw/_operations.py` covers the six raw routes (`rawdir`, `raw` read, whole-upload zip,
`raw` upload, `raw` delete, `raw-create-dir`). Writes reuse
`uploads._operations.send_upload_write`, so they share the never-retry rules, with 404
mapped to `RawFileNotFoundError`.

| Rule | Where |
| --- | --- |
| Paths are upload-relative. `upload_path` normalises them and refuses `.`/`..` segments, backslashes, and control characters | `_core/_paths.py` |
| `Operation.file_path_parameters` names path parameters that carry a validated file path. The pipeline encodes each segment but keeps `/`, because NOMAD's `{path:path}` routes and common proxies expect literal slashes rather than `%2F` | `_core/_operation.py`, `_pipeline._call` |
| Archives NOMAD will extract (create, and raw uploads with `auto_decompress`) are checked locally: no absolute or `..` member paths, no links or special files, at most 200 000 members | `_core/_paths.check_archive`, `uploads._operations.multipart_files` |
| Downloads go through `write_file`: no overwrite without `replace_existing`, checked before the request; atomic rename; partial files removed | `RawOperations._to_file` |
| `read_bytes` keeps data in memory, capped at 16 MiB unless `max_bytes` says otherwise | `RawOperations.read_bytes` |
| An empty delete path means "every file", so it requires `delete_everything=True` | `RawOperations.delete` |
| `local_path`, `wait_for_processing`, and `include_archive` cannot be passed, even through `extra_query` | `RawOperations.upload_files` |

Fixture files under `tests/snippets/data/fixtures/` are marked `-text` in
`.gitattributes`, so documented file sizes stay byte-exact on every platform.

### Entry operations (`client.entries`)

`entries/_operations.py` covers the canonical POST searches and the per-entry routes.
The GET twins of the searches, `edit_v0`, the experimental export, and the per-entry
archive edit are not registered.

| Rule | Where |
| --- | --- |
| `owner` is passed through; when omitted, NOMAD applies its own default (`public`). Values are checked against NOMAD's `Owner` enum | `_owner`, `_search_body` |
| POST searches page through the JSON body: `BodyPagedList` sends the previous `next_page_after_value` as `pagination.page_after_value` and stops on a repeated cursor | `_core/_lists.BodyPagedList` |
| Archive reads require an explicit `required` selection (`"*"` allowed), because NOMAD's default is the whole archive | `_required` |
| Archive replies may be large: `RequestPipeline.send(max_response_bytes=…)` raises the JSON cap for archive reads to 32 MiB by default, still bounded | `ARCHIVE_RESPONSE_LIMIT` |
| Reads map 404 to `EntryNotFoundError` and 400/422 to `EntryRequestError`; edits never retry and use `DataWriteOutcomeUnknownError` | `_read`, `_write` |
| Metadata and archive content stay plain dictionaries at this layer; typed views come with the data objects | `entries/_models.py` |

### Datasets, schemas, and bundles

| Rule | Where |
| --- | --- |
| Datasets follow the never-retry write rules; 404 maps to `DatasetNotFoundError`, 400/409/422 to `DatasetRequestError` | `datasets/_operations.py` |
| Dataset membership is entry metadata, so adding entries uses `POST /entries/edit` with `datasets.add`; the guide documents this instead of a separate method | `DatasetOperations` docstring |
| `get_package` validates the 40-hex section definition ID pattern NOMAD uses (`nomad/mongo/package.py`) before any request | `metainfo/__init__.py` |
| Bundle import is admin-only on the server; the SDK sends only `embargo_length` and checks the bundle zip like other extracted archives | `UploadOperations.import_bundle` |
| The upload transfer action is not registered because it sends an `auth_token` to another deployment; it needs its own security design | — |
### Accepted resource inputs

`_core/_ids.resource_id(target, key)` turns every documented form into a validated ID:
mappings by `key`, `nomad:` and `/uploads/…` strings through `_core/_references.Reference`
(kind-checked; fragments refused), plain strings as IDs, and other objects by their `key`
attribute (`Upload`, `Project.upload_id`, `Entry.entry_id`, `Dataset`, …). `upload_id()`,
`entry_id()`, and `dataset_id()` delegate to it, and entry lists (`entries.edit`,
`datasets.create`) map it over each item. `Reference` lives in `_core` so operation
modules can use it without importing the data-object layer. The annotations use
`UploadLike`, `EntryLike`, and `DatasetLike` (an ID string, a mapping, or a protocol
for objects with the ID attribute), so type checkers accept every form the code accepts.

### Contract tests

`tests/unit/contract/nomad-2.0.1-openapi-data.json` is a trimmed record of NOMAD 2.0.1's
OpenAPI document for the data routes: per route and method, the query parameters, path
parameters, body fields, and success codes. The `contract` fixture checks every request
an operation sends: the route and method must exist, and every query parameter and JSON
body field must be documented. When NOMAD changes its API, regenerate the file from the
target deployment's `/openapi.json` and review the diff.

## Data objects and types (L3)

### Data objects (`client.data`)

| Rule | Where |
| --- | --- |
| `Data` (alias `NomadData`) keeps one object per `(kind, id)` in a `WeakValueDictionary`, so the same ID gives the same object while it is in use and unused objects are freed | `data/_objects.py` |
| Public constructors (`Project("UP1", client=c)`, `Entry`, `Dataset`, `Data`, `Entries`, `Datasets`) resolve in `__new__` through the same identity map and return the existing object; `__init__` is a no-op and internal creation uses `_make`, so both directions give one object. Without `client`, an SDK object keeps its own `Data` | `_data_for`, `Project.__new__` |
| Constructors send no request; `metadata` properties read once and `refresh()` reads again; `repr` never reads | `Project`, `Entry` |
| Listings fill known fields (upload snapshot, entry mainfile and upload ID) to avoid follow-up reads | `projects()`, `ProjectEntries.__iter__` |
| Objects store IDs and their `NomadData` only. Rebinding (`client.data(obj)`) copies the ID after comparing normalised endpoints; pickling and copying raise `TypeError` | `_Bound`, `NomadData._key` |
| References are parsed with a strict pattern; archive fragments are parsed but rejected until archive sections exist | `data/_references.py` |
| Metadata edits are limited to `comment`, `references`, `external_id`; `save_changes` sends one `entries.edit` for the entry and never retries | `EntryMetadata` |
| `RawDir`/`RawFile` are value objects (equal by project and path), not identity-mapped. Path keys go through `upload_path`, so every path form is validated the same way | `data/_files.py` |
| A folder lookup keeps its first listing page when NOMAD reports no further page; child lookups then need no request. Writes through a folder clear its listing; other folder objects keep theirs until `refresh()` | `RawDir.__getitem__` |
| Deletes need `confirm=True` (identity check, not truthiness); deleting the top folder maps to `raw.delete(delete_everything=True)` | `RawDir.delete_folder`, `RawFile.delete_file` |
| The top folder downloads through `raw.download_upload` only for published projects, because NOMAD keeps the project zip only then | `RawDir.download_folder` |

### Archive sections (`entry.run`, `entry.archive`)

| Rule | Where |
| --- | --- |
| The archive loads per top-level section with `required={name: "*"}`; `prefetch` batches names, `"*"` loads everything; names NOMAD does not return are remembered as absent | `ArchiveRoot.m_load` |
| `Section`/`SectionList` are views over the loaded JSON: no copies, no requests; equality is entry identity plus path | `data/_archive.py` |
| SDK helpers on sections use the `m_` prefix (as NOMAD's `MSection`), so schema names are never shadowed | `Section` |
| Units, types, and absent-value semantics come from the generated definitions; unknown definitions keep the stored values | `_wrap`, `models` |
| A string is a reference when it starts with `#/`, `../upload/`, `../uploads/`, or `/uploads/`; `resolve()` handles same entry, same project by ID or mainfile, and other projects | `ArchiveReference` |
| `project.entries.prefetch` uses one `entries.iter_archives(owner="visible", query={"upload_id": …})` per page and stores the sections on identity-mapped entries | `ProjectEntries.prefetch` |
| Project changes `publish`, `lift_embargo`, `delete_project` require `confirm=True` (identity check) and never retry | `Project` |

### Typed models and code generation

```mermaid
flowchart LR
    wheels["nomad-lab 2.0.1<br/>+ 3 schema plugins<br/>(separate venv)"] -- "export_metainfo.py" --> snapshot["tools/codegen/snapshot/<br/>metainfo-2.0.1.json.gz"]
    snapshot -- "generate.py<br/>(no NOMAD needed)" --> generated["models/_generated/*.py<br/>+ _index.py"]
    generated --> runtime["Section subclasses<br/>chosen by m_def or subsection definition"]
```

| Rule | Where |
| --- | --- |
| The export imports all `nomad.datamodel` modules and the plugin packages, and collects every `Section` (registry packages, inner sections, bases, subsection targets, and section classes of imported modules) | `tools/codegen/export_metainfo.py` |
| Each definition records only its own quantities and subsections; inheritance is the Python MRO of the generated classes, so `all_quantities` merges along the MRO | `models/_definitions.py` |
| `_index.py` maps qualified names, Python paths, and unique short plugin names (`simulationworkflowschema.GeometryOptimization`) to `(module, class)`; modules import lazily and lookups are cached | `section_class` |
| Generated classes have `__slots__ = ()` over `Section`, annotations for editors, and the NOMAD description as docstring | `tools/codegen/generate.py` |
| `tests/unit/test_codegen.py` regenerates in memory and compares with the committed files, and checks that the snapshot matches the pins in `tools/codegen/requirements.txt`; this runs in the existing test job | — |
| The SDK has no runtime or development dependency on NOMAD; regenerating needs the pinned wheels in a separate environment | `tools/codegen/README.md` |

### Queries (`client.data.entries`)

| Rule | Where |
| --- | --- |
| `Field` walks the generated definitions of `EntryMetadata` (plus `results`); without definitions it accepts any name | `data/_query.py` |
| Conditions are NOMAD query fragments; several conditions are joined with `{"and": [...]}`, `!=` is `{"not": …}` | `Condition`, `EntryQuery.query` |
| Quantities (SDK or pint) convert to the field's definition unit, or to SI base units when the field has none; datetimes become ISO text; enum values are validated with suggestions | `Field._value` |
| `of_type` filters `section_defs.definition_qualified_name`, which NOMAD indexes for every used definition and its bases, so subclasses match on the server | `EntryQuery.of_type` |
| Queries are immutable; only iteration, `count`, `count_by`, `get_values`, `to_table`, `first`, `with_*`, and `prefetch` send requests. `where` runs locally, so it disables the server-side limit and makes `count` iterate | `EntryQuery` |
| Repeating subsections give one value per item in `get_values` and tables, decided from the quantity's shape | `_present` |

### Custom schemas

| Rule | Where |
| --- | --- |
| A custom `m_def` (`../upload/raw/<path>#…` or `../uploads/<id>/raw/<path>#…`) resolves through the schema file's entry: its archive `definitions` are read once per client and project file, and each section becomes a class built with `type()` | `data/_schemas.py` (`SchemaRegistry`, `_Package`) |
| Built classes inherit the schema's built-in bases (generated classes; default `ArchiveSection`) and, when `schemas.py` registers the same section name, the user's class first in the MRO | `_Package._build` |
| User classes are checked when the built class is made; a mismatch raises (or warns with `strict=False`) and is never swallowed by the schema-unavailable fallback | `_check`, `data/_archive._custom` |
| Section constructors take positional internals from the SDK and keyword values from users; values go through `stored_value` (unknown names, enums, units to the definition unit, datetimes, references from sections and entries) | `Section.__init__`, `stored_value` |
| Assignment only on `data` sections records `(path, value)` on the entry; `save_changes` applies them to the `.archive.json` mainfile and uploads it with replace; no merge with concurrent edits | `Section.__setattr__`, `save_entry_changes` |
| `publish` serializes declarations in NOMAD's package form (`type_kind`/`type_data`, inner references `#/definitions/section_definitions/i`) | `definitions_document` |
| `of_type` with a custom class filters `entry_type` by section name, because custom qualified names are deployment-specific references | `EntryQuery.of_type` |

### Administration and workflow graphs

| Rule | Where |
| --- | --- |
| Member changes become one `uploads.edit` with `{"coauthors"/"reviewers"/"…_groups": {"add"/"remove": [...]}}`; the main author only changes through ownership transfers | `data/_admin.py` |
| `Project` exposes `ownership_resource_type`/`ownership_resource_id`, so the existing ownership-transfer operations accept it without changes | `Project` |
| `Dataset` objects are identity-mapped like projects and entries; their entries are a query on `datasets.dataset_id`; DOI and delete need `confirm=True` | `Dataset`, `Datasets` |
| Workflow graphs go level by level: all task targets of a level are found first (mainfile references need a folder lookup), then their `workflow2` sections are read with one `entries.iter_archives(query={"entry_id": {"any": …}})` | `data/_workflow.py` |
| Ancestors per path detect cycles; nodes seen through another branch are `repeated`; unreadable entries are `inaccessible`; nodes beyond `max_depth` are `truncated` and not read | `build` |
| Archive reads record the entry's `upload_id` from the response, so relative references need no metadata request | `ArchiveRoot.m_load` |

### Typed inputs and archive selections

| Rule | Where |
| --- | --- |
| `A` walks `EntryArchive`'s generated definitions. Polymorphic sections keep every candidate definition (the definition and its subclasses), so `A.workflow2.results.is_converged_geometry` resolves; under `EntryData` unknown names are accepted for custom schemas | `data/_select.py` (`_lookup`, `_subclasses`) |
| Operations convert typed inputs in one place by duck typing (`.query`, `.path`, `.required`), so `_core` never imports the data layer | `_core/_typed.py` |
| NOMAD accepts `run[0]`/`calculation[-1]` keys in `required` (confirmed against Central) but returns only the selected items; `prefetch` therefore drops indices and loads whole lists | `prefetch_plan` |
| Branch loads mark the top-level section partial. A name missing from a partial section loads the full top-level section once and merges it in place (`_merge_into`), so sections already handed out see the new data and "absent" stays correct | `ArchiveRoot.m_load/_store`, `Section._complete_partial` |
| `EntryMetadata` attributes are typed by the `EntryMetadata` definition (`results` as `Results`); `metadata["x"]` stays raw | `_typed_metadata` |
| `tests/unit/test_examples_are_typed.py` fails on string-based REST shapes in guide examples (`query={`, `required={`, `of_type("…")`, string subscripts, unit strings); blocks named `*_rest_json` show NOMAD's raw shapes on purpose | — |

### describe() and the deployment catalog

| Rule | Where |
| --- | --- |
| Every `describe()` returns a `Description` (title, kind, facts, row tables, children); `str()` is the aligned text, `_repr_markdown_` serves notebooks | `_describe.py` |
| Definitions describe themselves; data adds present values and empty members. Sections get `describe`/`m_describe` from a descriptor that works on the class (definition) and the instance (values) | `models/_definitions.py` (`describe_section`), `data/_archive.py` (`_Describe`, `describe_data`) |
| Definitions built at runtime (custom schemas) are registered weakly by qualified name, so subsection targets can be named and described | `register_runtime`, `definition_of` |
| A unit test checks that no generated definition defines a member called `describe` or `m_describe` | `tests/unit/test_describe.py` |
| `Deployment` reads `GET /info` once per client. Parsers merge plugin entry points with the built-in names in `parsers` (Central's 167 names give 80 parsers); `for_file` applies NOMAD's `fullmatch` on the path and, with `contents`, the contents pattern | `data/_deployment.py` |
| `/info` replies are accepted up to 16 MiB (Central's is about 270 KB, above the 256 KiB default) | `info/__init__.py` |
| The generated classes do not know reference targets yet: the 2.0.1 snapshot records references as `{"type": "reference"}`; re-exporting it with targets needs the codegen environment | `tools/codegen` |

### Structures, suggestions, and plugin quantities

| Rule | Where |
| --- | --- |
| `download()` exists only on `runschema.system.System` and `results.System` sections: a descriptor raises `AttributeError` elsewhere, so the name behaves as absent (no generated definition uses `download`) | `data/_archive.py` (`_Download`) |
| System paths accept `run/0/system/-1`, `/run/0/system/-1`, and `A.run[0].system[-1]`; anything else raises before a request | `entries/_operations.py` (`system_path`) |
| `F.of(cls)` fields carry the class name and render as `data.<path>#<class>`; values convert to the plugin definition's units. Checked on Central: `data.jv.light_intensity#perovskite_solar_cell_database.schema.PerovskiteSolarCell` with `gte` returns entries; terms aggregations of that float quantity are refused | `data/_query.py` (`Field.of`) |
| Building a plugin class also builds the subsections already in its `$defs`, so `F.of()` fields below it know their definitions | `PluginSchemas.lookup` |
| The fake server indexes plugin data as `search_quantities` (`id`, `path_archive`, `*_value`), builds CIF/XYZ/PDB from fixture systems, and answers suggestions by prefix | `tests/snippets/data/conftest.py` |
| `/info`, `/schemas`, `/systems`, `/suggestions`, `/apps/search-quantities` are in the recorded OpenAPI contract | `tests/unit/contract/` |

### Schema objects

| Rule | Where |
| --- | --- |
| `SchemaPackage` reads `GET /metainfo/{id}` once; its `sections` come from the schema file's definitions through `SchemaRegistry`, so they are the classes data is read with. `project.schemas.packages` builds ID-less packages from the project's schema files | `data/_packages.py` |
| `Schema` names one installed definition: `section` prefers the generated class (no request), else the plugin registry; `json_schema()` caches per option set | `data/_packages.py` |
| The REST model is NOMAD's `PackageDefinitionResponse` (it was `SchemaPackage`; renamed without an alias, as the SDK is unreleased) | `metainfo/__init__.py` |
| The fake server processes uploaded `*.archive.yaml` files like NOMAD: schema definitions become the JSON form (`type_kind`/`type_data`, named lists); the example projects' YAML entries keep their curated archives | `tests/snippets/data/conftest.py` (`_processed_definitions`) |

### Plugin sections and local normalize()

| Rule | Where |
| --- | --- |
| A section whose `m_def` (or the parent's subsection target) is a dotted class name without a generated class is built from `GET /schemas/{name}`: properties with `nomad_type` become quantities (`Reference` with `reference_section_def`, enums, arrays via `minItems`/`maxItems`, units), `$ref` and arrays of `$ref` subsections, `allOf` bases (generated classes when known). `$defs` seed the cache, so one request covers a class and the sections it contains | `data/_plugins.py` (`definition_from_json_schema`, `PluginSchemas`) |
| Lookups are cached per client, misses too; any `NomadError` falls back to the parent's class; `SchemaMismatchError` is always raised | `PluginSchemas.lookup`, `plugin_class` |
| Checked against Central: 62 sections from four real `/schemas` documents match the generated classes in bases, units, enums, and subsections. Named dimensions (`n_spin_channels`) arrive as `*`; HDF5 and complex types differ from the generated `other` | `tests/unit/test_plugin_schemas.py` (shortened real documents) |
| A `CustomSection` with a dotted `name=` is a plugin class: its qualified name is that name, so `create_entry()` writes it as `m_def` and `of_type()` searches `section_defs` | `schema.py` (`_declared`) |
| A custom schema class that extends a plugin class is published with the plugin's full name in `base_sections`, and its base is read back from the deployment | `definitions_document`, `_Package._build` |
| `CustomSection.normalize()` runs locally on every section, subsections first, before `create_entry()` and `save_changes()` upload; NOMAD runs only installed plugins' normalizers | `schema.normalize` |
| Type hints of your classes resolve each base's names in its own module | `schema._declared` |
| The fake Oasis (`oasis_data`) serves `hu_oasis/` with `/schemas` and plugin-aware `section_defs` | `tests/snippets/data/conftest.py` |

### Relationships

| Rule | Where |
| --- | --- |
| `referenced_by()` searches NOMAD's indexed `entry_references.target_entry_id` (and `target_path` for sections), so backward navigation is one search instead of scanning archives | `Entry.referenced_by`, `Section.referenced_by` |
| `refers_to()` reads the entry's own `entry_references` metadata and creates target entries lazily, with their upload IDs | `Entry.refers_to` |
| `project.datasets` and `dataset.projects` are terms aggregations (`datasets.dataset_id`, `upload_id`) over the entries | `EntryQuery.datasets/projects` |
| The fake server indexes `entry_references` from every reference string in `data` and `workflow2` (ID, mainfile, and cross-project forms) | `tests/snippets/data/conftest.py` (`_index_references`) |

### Walkthrough fixtures

`docs/user/data/explore.md` starts from the lab ID of `sample_03.archive.yaml` (entry
`E_sample3`, a `LabSample` that references `E_relax`), and `xrd_03.archive.yaml` (entry
`E_xrd3`, an `XRDScan` with `Peak` subsections) references the sample. The schema in
`schema.archive.yaml`, `archive_E_schema.json`, and `lab_schema_package.json` defines
`LabSample` (with `lab_id`), `XRDScan`, and `Peak`, matching `fixtures/lab_schemas.py`.
Adding entries to `UPL` changes counts and lists in other pages' examples; update their
"Prints" text with the test expectations.

### Data guide structure and examples

The user guide follows the Identity guide's structure: an overview with a summary and
workflows, a data objects page for `client.data`, one page per core object (upload as an action, raw files, entries and
metadata, archive data, units) with one example per operation, and Python API and REST
references. The examples run in CI against `tests/snippets/data/conftest.py`, a
stateful fake of NOMAD's data routes that serves one silicon project (upload `UP1`,
entry `E_relax`) from `tests/snippets/data/fixtures/si_vasp`, so every page tells the
same story. Every Data guide page shows the client setup once and
put equivalent call forms in content tabs, with the REST-aligned operation as the last
tab; each tab is its own snippet marker, tested with a shared setup fixture. Examples
use named arguments.
