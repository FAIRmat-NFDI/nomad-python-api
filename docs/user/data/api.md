# Data Python API { .api-reference-title }

## Summary

This reference covers the data objects, the data operation groups, their return models, units, and the
errors they raise. The [Data guide](index.md#examples) has runnable examples. The
[REST reference](rest.md) maps each method to its NOMAD REST route.

<nav class="api-reference-nav" aria-label="Data API sections">
  <a href="#data-objects"><strong>Data objects</strong><span>Projects, files, entries, metadata, references</span></a>
  <a href="#archive-sections"><strong>Archive data</strong><span>Sections, lists, references</span></a>
  <a href="#models"><strong>Typed models</strong><span>A class per NOMAD definition</span></a>
  <a href="#queries"><strong>Queries</strong><span>Typed fields, filters, tables</span></a>
  <a href="#custom-schemas"><strong>Custom schemas</strong><span>schemas.py, create, save, publish</span></a>
  <a href="#administration"><strong>Administration</strong><span>Members, datasets, bundles, graphs</span></a>
  <a href="#upload-operations"><strong>Uploads</strong><span>Create, process, edit, publish, delete</span></a>
  <a href="#raw-operations"><strong>Raw files</strong><span>List, read, download, upload, delete</span></a>
  <a href="#entry-operations"><strong>Entries and archives</strong><span>Search, metadata, archive data</span></a>
  <a href="#dataset-operations"><strong>Datasets</strong><span>Collections of entries and DOIs</span></a>
  <a href="#metainfo-operations"><strong>Schemas</strong><span>Stored schema packages</span></a>
  <a href="#units-reference"><strong>Units</strong><span>Quantities and unit objects</span></a>
  <a href="#data-exceptions"><strong>Exceptions</strong><span>Errors raised by data operations</span></a>
</nav>

??? info "Browse classes and models"

    | Type | Kind | Purpose |
    | --- | --- | --- |
    | [`Data`](#data), [`Project`](#project), [`Entry`](#entry), [`Entries`](#entry-query), [`EntryMetadata`](#entry-metadata) | Data objects | Constructors (`Project(project_id, client=client)`) or `client.data` |
    | [`RawDir`](#raw-dir), [`RawFile`](#raw-file) | Data objects | Folders and files in a project |
    | [`Reference`](#reference) | Dataclass | A portable `nomad:` reference |
    | [`Section`](#section), [`SectionList`](#section-list), [`ArchiveRoot`](#archive-root), [`ArchiveReference`](#archive-reference) | Data objects | An entry's archive data |
    | [`F`, `Field`, `Condition`](#fields), [`EntryQuery`](#entry-query), [`Table`](#table) | Queries | Typed search over entries |
    | [`UploadOperations`](#upload-operations) | Operation group | `client.uploads`: the `/uploads` REST operations |
    | [`Upload`](#upload-model), [`UploadEntry`](#upload-entry-model), [`ProcessingState`](#processing-state) | NOMAD's models, inherited | Upload and entry processing records |
    | [`UploadPoller`](#upload-poller) | Class | Waits for processing with a bounded timeout |
    | [`RawOperations`](#raw-operations) | Operation group | `client.raw`: the raw-file REST operations |
    | [`RawDirResponse`](#raw-models), `RawFileInfo`, `RawDirElement` | Pydantic models | File and folder metadata |
    | [`EntryOperations`](#entry-operations) | Operation group | `client.entries`: the `/entries` REST operations |
    | [Entry models](#entry-models) | Pydantic models | Query pages, metadata, archives, and entry raw files |
    | [`DatasetOperations`](#dataset-operations), [`Dataset`](#dataset-model) | Operation group, Pydantic model | `client.datasets`: the `/datasets` REST operations |
    | [`MetainfoOperations`](#metainfo-operations), `PackageDefinitionResponse` | Operation group, Pydantic model | `client.metainfo`: stored schema packages and installed definitions |
    | [`PagedList`, `BodyPagedList`](#lazy-listings) | Iterables | Lazy listings that fetch pages while you iterate |
    | [`units.Quantity`](#units-reference) | Class | A stored value with its schema unit |

All operation groups belong to a client: `client.uploads`, `client.raw`,
`client.entries`, `client.datasets`, and `client.metainfo`. Their methods use NOMAD's REST parameter names. Arguments after `*`
are keyword-only.

### Accepted inputs { #accepted-inputs }

Every parameter that names a resource accepts all of these forms, in operations and
in `client.data`:

| Parameter | ID string | Record or object | Reference | Mapping |
| --- | --- | --- | --- | --- |
| `upload=` | `"UP1"` | `Upload`, `Project`, or anything with `upload_id` | `"nomad:/uploads/UP1"`, `"/uploads/UP1"` | `{"upload_id": "UP1"}` |
| `entry=`, `entries=[...]`, `entry_id=` | `"E_relax"` | `Entry`, `UploadEntry`, or anything with `entry_id` | `"nomad:/uploads/UP1/archive/E_relax"`, `"/uploads/UP1/archive/E_relax"` | `{"entry_id": "E_relax"}` |
| `dataset=` | `"DS1"` | `Dataset` | — | `{"dataset_id": "DS1"}` |

In type hints these are `UploadLike`, `EntryLike`, and `DatasetLike` (from
`nomad_python_api._core.values`): an ID string, a mapping, or any object with the ID
attribute. IDs must consist of letters, digits, `_`, and `-`. A reference of the wrong kind (an
entry reference for `upload=`, or one pointing inside an archive with `#/…`) raises
`ValueError` before any request. Only the ID is used: an object from a client for
another deployment is not checked here; use a constructor (`Project(obj, client=client)`)
to rebind with that check.

## Data objects { #data-objects .api-reference-section }

Import the classes from `nomad_python_api.data`. Create objects with their
constructors, or chained from `client.data`; both give the same object. Properties
marked *reads once* send a request on first use and keep the result until `refresh()`.
See [How data objects work](objects.md#two-ways).

### Constructors { #constructors }

| Constructor | Same as | Notes |
| --- | --- | --- |
| `Data(*, client)` | `client.data` | |
| `Project(project, /, *, client=None)` | `client.data.project(project)` | `project`: an [`UploadLike`](#accepted-inputs) or a `nomad:` project reference; without `client`, a `Project` keeps its own client |
| `Project.create(*, client, name, files=(), embargo_months=0, wait=True, timeout=600)` | `client.data.create_project(...)` | `uploads:write` |
| `Project.list(*, client, published=None, limit=None)` | `client.data.projects(...)` | `uploads:read` |
| `Entry(entry, /, *, client=None)` | `client.data.entry(entry)` | `entry`: an [`EntryLike`](#accepted-inputs) or a `nomad:` entry reference |
| `Entry.get(entry, /, *, client=None, schema=None, prefetch=())` | `Entry(...)` plus checks | Returns the same object, typed `Entry[T]` for a class `schema=T` (`Entry[Any]` for the other [`schema=` values](#schema-values)); `data` checked against `schema` (`DataModelMismatchError`, `SchemaMismatchError`, `SchemaBindingConflictError`); `prefetch` loads sections first (`"*"`: all) |
| `Entry.create(*, project, data, file_name, schema=None, format=None, folder="", m_def=None, strict=True, replace_existing=False, check_deployment=True, wait=True, timeout=600)` | `project.create_entry(data, ...)` | See [Building and changing data](#data-changes); `uploads:write` |
| `Entries(*, client, owner="visible")` | `client.data.entries`, `client.data.search(owner=…)` | An [`EntryQuery`](#entry-query) |
| `Dataset(dataset, /, *, client=None)`, `Dataset.create(*, client, name, entries=(), query=None)` | `client.data.datasets[dataset]`, `client.data.datasets.create(...)` | |
| `Datasets(*, client)` | `client.data.datasets` | |

Constructors return the client's existing object for the ID (one object per ID). Passing
an object together with another `client` rebinds it to that client, after checking that
both use the same deployment (`ValueError` otherwise). Without `client`, a string ID
raises `TypeError`.

**Threads.** One client and its objects can be shared between threads: constructors
are synchronized, so every thread gets the same object for an ID, and each entry's
archive loads one branch at a time. Objects cannot be pickled; send `obj.reference` to
another process and resolve it there with `client.data.resolve()`.

### Data { #data }

| Member | Returns | Network |
| --- | --- | --- |
| `Data(client=client).generate_full_schema_local(output, *, schema_files=(), stubs=False, overwrite=False, max_models=4096, root_model=None, binding_name=None)` | Generated `.py` path and optional companion `.pyi` path | None; uses registered local models and explicitly supplied trusted files |

| Member | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `project(project)` | A project ID, `Project`, or `Upload` (whose data is reused). No request. | `Project` | — |
| `projects(*, published=None, limit=None)` | `published` filters by publication state. | Iterator of `Project` | `uploads:read` |
| `create_project(name, *, files=(), embargo_months=0, wait=True, timeout=600)` | Name, local files, embargo for publication; wait for processing. | `Project` | `uploads:write` |
| `entry(entry)` | An entry ID or `Entry`. No request. | `Entry` | — |
| `resolve(reference)` | A `nomad:` or `/uploads/…/archive/…` reference, or a `Reference`. | `Project` or `Entry` | — |
| `__call__(target)` | A reference, or a `Project`/`Entry` from another client on the same deployment. | `Project` or `Entry` | — |
| `endpoint` | — | The client's API base URL | — |
| `deployment` | — | The [`Deployment`](#deployment) (one per client) | — |
| `plugins` | — | The installed plugins: `plugins.zeiss_lab` is a `PluginScope` (for `schema=`; `.classes()`, `.contains(cls)`), `plugins.zeiss_lab.ZeissSample` the plugin's own class; `plugins.list()`. A plugin that is not installed raises `PluginNotInstalledError` with the install command | — |
| `custom_schemas` | — | Classes in the per-user schema cache for this deployment: `custom_schemas.HisPy` (unique short name), `custom_schemas.<module>.HisPy`, `custom_schemas["entry_id:<schema entry>.HisPy"]` or `[<definition ID>]`; `find(name=, definition_id=, project=)`, `list()` (`CachedSchema`: `cls`, `module`, `origin`, `key`), `describe()`. Ambiguous names raise `LookupError` listing the keys | — |
| `check_schema(cls, source=None)` | Anything `schema=` accepts; omitted: the class's origin, or the deployment's plugin class | A `SchemaCheck`: `status` (`SchemaCheckStatus.MATCH`, `MISMATCH`, or `UNKNOWN` when the deployment could not be read), `differences`, `source`, `reason`; `ok` is true only for `MATCH`; never raises for a mismatch | `entries:read`, `schemas:read` |
| `refresh()` | — | Forgets the deployment, `Schema` and `SchemaPackage` objects, and classes read from schema files; each reads again on next use. Projects and entries are kept ([Long sessions](objects.md#long-sessions)). | — |

<strong class="api-reference-label">Raises</strong> `ValueError` for an invalid ID or reference, for a bare ID passed to `client.data(...)` (use a constructor for IDs), and for an object from another deployment; `ProcessingTimeoutError` when `create_project` waits longer than `timeout`; `DataWriteOutcomeUnknownError` when the create outcome is uncertain.

#### Navigation additions

| Member | Parameters | Returns | Network |
| --- | --- | --- | --- |
| `context(section)` | A connected native NOMAD `MSection` | `SectionContext[T]` | None |
| `resolve(reference)` | Portable reference, `Reference`, `SectionLocator`, native reference proxy, or workflow `LinkView[T]` | Resource, archive value, or native target `T` | Only when the target must load |

### Project { #project }

| Member | Description | Scope |
| --- | --- | --- |
| `id` | Upload ID | — |
| `metadata` | The [`Upload`](#upload-model) record; reads once | `uploads:read` |
| `name` | `metadata.upload_name` | `uploads:read` |
| `entries` | `ProjectEntries`: iterate, `len()`, or `["entry_id"]` | `uploads:read` |
| `files` | The top [`RawDir`](#raw-dir); no request | — |
| `project[path]`, `project / path` | Shortcut for `project.files[path]` | `uploads:read` |
| `reference` | `"nomad:/uploads/<id>"` | — |
| `refresh()` | Reads the metadata again; returns the project | `uploads:read` |
| `wait_until_processed(*, timeout=600)` | Waits until processing ends; returns the project | `uploads:read` |
| `reprocess(*, wait=True, timeout=600)` | Processes the files again; returns the project | `uploads:process` |
| `rename(name)` | Sets the project name; returns the project | `uploads:write` |
| `publish(*, embargo_months=0, confirm=False, wait=True, timeout=600)` | Publishes; needs `confirm=True`. Returns the project | `uploads:publish` |
| `lift_embargo(*, confirm=False)` | Ends the embargo; needs `confirm=True`. Returns the project | `uploads:publish` |
| `delete_project(*, confirm=False)` | Deletes an unpublished, idle project; needs `confirm=True` | `uploads:write` |

Iterating a `Project` iterates its entries.

### Entry { #entry }

| Member | Description | Scope |
| --- | --- | --- |
| `id` | Entry ID | — |
| `metadata` | [`EntryMetadata`](#entry-metadata); reads once | `entries:read` |
| `mainfile` | The mainfile path; from the listing when known | `entries:read` if not yet known |
| `project` | The entry's `Project` | `entries:read` if not yet known |
| `folder` | The [`RawDir`](#raw-dir) that holds the mainfile | `entries:read` if not yet known |
| `reference` | `"nomad:/uploads/<upload_id>/archive/<entry_id>"` | `entries:read` if not yet known |
| `refresh()` | Reads the metadata again and forgets loaded archive sections (and unsaved changes); returns the entry | `entries:read` |
| `context(section)` | The section's [`SectionContext`](#section-context); same as `client.data.context(section)` | — |
| `show_path(section, *, resolve=False)` | Prints and returns where `section` sits, each step's class, and its references (see [`show_path`](#show-path)) | `entries:read` with `resolve=True` |
| `describe()` | A [`Description`](#description): project, mainfile, type, parser, the definitions used, references | `entries:read` |

### EntryMetadata { #entry-metadata }

| Member | Description |
| --- | --- |
| `metadata.<field>` | A metadata field, typed by NOMAD's `EntryMetadata` definition: nested metadata such as `results` are sections, times are `datetime` |
| `metadata["field"]` | The field exactly as NOMAD returned it |
| `comment`, `references`, `external_id` | Editable by assignment |
| `unsaved_changes` | The assigned fields not yet saved |
| `save_changes(*, verify_only=False)` | Sends the changes with `entries.edit` (`entries:write`) and returns the metadata read again; with `verify_only=True`, NOMAD only checks them |
| `to_rest()` | The fields as a plain dictionary |
| `describe(*, depth=0)` | A [`Description`](#description) of the fields present, typed, with values |

### RawDir { #raw-dir }

A folder in a project. Get it with `project.files` (the top folder), `project["relax"]`,
or `entry.folder`. See [Raw files](raw-files.md).

| Member | Description | Scope |
| --- | --- | --- |
| `path`, `name`, `parent`, `project` | Path inside the project (`""` for the top folder), last path segment, containing folder (`None` at the top), and project | — |
| `folder[path]`, `folder / path` | A `RawFile` or `RawDir`. `path` is `"a/b"` or a tuple `("a", "b")`. One request unless the child is known from this folder's listing. Raises `RawFileNotFoundError` if absent | `uploads:read` |
| iterate, `name in folder` | The children as `RawFile`/`RawDir`, read page by page | `uploads:read` |
| `files()`, `folders()` | Lists of the direct child files or folders | `uploads:read` |
| `all_files()` | Iterator of every file below this folder, depth first | `uploads:read` |
| `refresh()` | Forgets the known listing; returns the folder | — |
| `download_folder(*, destination, replace_existing=False, glob_pattern=None, max_bytes=None)` | Saves the folder as one zip. The top folder only for published projects | `uploads:read` |
| `upload_files(*, files, replace_existing=True, extract_archives=True, process=True, wait=True, timeout=600)` | Sends local files into this folder; returns the folder | `uploads:write` |
| `create_folder(name)` | Creates a folder (and missing parents) inside this one; returns it | `uploads:write` |
| `delete_folder(*, confirm=False, process=True, wait=True, timeout=600)` | Deletes the folder and its content; needs `confirm=True`. On the top folder: every file | `uploads:write` |

### RawFile { #raw-file }

| Member | Description | Scope |
| --- | --- | --- |
| `path`, `name`, `parent`, `project` | As for `RawDir` | — |
| `size` | Size in bytes from the listing | — |
| `entry` | The `Entry` parsed from this file, or `None` if it is not a mainfile | — |
| `read_bytes(*, offset=None, length=None, max_bytes=16 MiB)` | The content in memory | `uploads:read` |
| `read_text(*, encoding="utf-8", errors="strict", max_bytes=16 MiB)` | The content as text | `uploads:read` |
| `download_file(*, destination, replace_existing=False, max_bytes=None)` | Streams the file to `destination` | `uploads:read` |
| `delete_file(*, confirm=False, process=True, wait=True, timeout=600)` | Deletes the file; needs `confirm=True` | `uploads:write` |

Folders and files compare equal when they name the same path in the same project.
After `upload_files`, `create_folder`, and deletes, the project's metadata holds the
new processing state; with `wait=True` it is the state after processing.

### Reference { #reference }

`Reference(upload_id, entry_id=None, fragment=None)` is a frozen dataclass.
`Reference.parse(text)` accepts `nomad:/uploads/<id>`, `nomad:/uploads/<id>/archive/<entry_id>`,
and the same paths without `nomad:`; `str(reference)` gives the `nomad:` form.

## Archive data { #archive-sections .api-reference-section }

Read an entry's archive as connected sections; see
[Navigate archive data](archive-objects.md).

### Entry archive members { #entry-archive }

| Member | Description | Scope |
| --- | --- | --- |
| `entry.archive` | The [`ArchiveRoot`](#archive-root); top-level sections load on first use | `entries:read` |
| `entry.data`, `entry.results`, `entry.workflow2`, `entry.measurement`, `entry.tabular_tree`, `entry.definitions` | The core archive slots, typed with nomad-lab's classes (`data` as `T` for `Entry[T]`) | `entries:read` |
| `entry.run` | The `run` slot; exists only with Central's `runschema` plugin (`[data]`), otherwise `AttributeError` naming the install | `entries:read` |
| `entry.<slot>` | Any other slot the installed model defines (a plugin's own, e.g. `entry.WKlogic`); names are read when used; a misspelled name raises with the defined slots and a suggestion; Entry's own members always win (the slot stays at `entry.archive.<name>`) | `entries:read` |
| `entry.section(name, *, schema=None)`, `entry.sections(name, *, schema=None)` | One slot, or a repeating slot's items, checked against an injected class (`DataModelMismatchError`); typed by `schema` | `entries:read` |
| `entry.data_as_model(ModelClassOrBinding)` | Advanced, supported: returns `entry.data` of an entry you already hold, checked and typed as the class or binding (a variable typed `Entry[Any]`, or a second class later); the main way is `Entry.get(..., schema=)`, which uses it | `entries:read` |
| `entry.prefetch(*items)` | Reads complete top-level branches (`"run"`, `"results"`) or `"*"` into the connected native archive. Use `entry.archive.project(A.… )` for a detached narrow projection. Returns the entry | `entries:read` |
| `project.entries.prefetch(*sections, page_size=20)` | Iterates the project's entries with these sections loaded, one archive query per page | `entries:read` |
| `entry.referenced_by(*, path=None, owner="visible")` | An [`EntryQuery`](#entry-query) of entries whose archives reference the entry, optionally at one absolute archive path | `entries:read` |
| `entry.refers_to()` | The entries this entry's archive references (from its metadata; targets read on use) | `entries:read` |
| `Data(client=client).resolve("nomad:/uploads/…/archive/…#/path")` | The section, list, or value at that path | `entries:read` |

### Section { #section }

Archive descendants are native NOMAD `MSection` objects. Quantities and subsections
are attributes (`section.energy`); exact behavior follows the installed Metainfo class.

| Helper | Returns |
| --- | --- |
| `m_path()` | The path, such as `/run/0/calculation/1` |
| `m_parent` | The containing native section; `None` for the native archive root |
| `m_resolve(path)` | Native relative-path resolution |
| `m_to_dict(with_meta=False)` | A plain representation of the section |
| `m_def` | The canonical native NOMAD `Section` definition |

Values are native `MSection`, `MSubSectionList`, Pint `Quantity`, `MProxy`, or plain
values. An unavailable Oasis plugin section is exposed as an explicit mapping.

For scientist-facing navigation, prefer `client.data.context(section)` and
`client.data.resolve(reference)` over the native helpers below. See
[Navigate relationships and references](navigation.md).

### SectionContext { #section-context }

`SectionContext[T]` is an external navigation façade. It does not copy, subclass, or
modify the native section: both `context.value` and `context.native` are the original
`T` object.

| Member | Type / return | Network and behavior |
| --- | --- | --- |
| `value`, `native` | `T` | Original native section; no request |
| `path` | `str` | Absolute archive path; no request |
| `definition` | Native Metainfo `Section` | Canonical `m_def`; no request |
| `model_name` | `str` | Qualified definition name; no request |
| `entry` | `Entry` | Owning SDK entry; no request |
| `project` | `Project` | Owning project object; its metadata properties may read later |
| `archive` | `ArchiveRoot` | Owning lazy archive; no request |
| `parent` | `SectionContext[MSection] | None` | Direct containing section; no request |
| `children` | `tuple[SectionContext[MSection], ...]` | Populated direct subsections only; never follows references |
| `iter_children()` | Iterator of contexts | Lazy form of `children`; no request |
| `locator` | `SectionLocator` | Structured, serializable identity; no request |
| `reference` | `str` | Portable `nomad:` reference; contains no credential or payload |
| `resolve(reference)` | Native target `T` | Typed shorthand for `client.data.resolve(reference)` |
| `referenced_by(owner="visible")` | `EntryQuery` | Builds a reverse-reference query; iteration performs the search |

<strong class="api-reference-label">Raises</strong> `TypeError` when the argument is
not a native section, and `ValueError` when it is detached, belongs to another
deployment, or has no SDK archive context.

### ReferenceTo and universal resolution { #reference-to }

`ReferenceTo[T]` is a structural typing protocol for native reference values whose
`m_proxy_resolve()` returns `T`. Generated local `.pyi` files use it for
section-valued quantities, so an IDE can infer the result of
`client.data.resolve(model.sample)` without changing runtime objects.

| Input to `Data.resolve(...)` | Return | Notes |
| --- | --- | --- |
| `ReferenceTo[T]` / native `MProxy` | `T` | May load another archive; uses the bound native context |
| `LinkView[T]` | `T` | Same as `link.target`; successful target is cached by the link |
| `SectionLocator` | Native section/value | Validates deployment before loading |
| `nomad:` or `/uploads/...` text | `Project`, `Entry`, or archive value | Portable between processes that create their own client |
| `Reference` | `Project`, `Entry`, or archive value | Structured resource/archive reference |

The resolver never downloads or imports server Python. If an Oasis plugin is absent,
the target remains the safe mapping representation supplied by archive loading.

### SectionList { #section-list }

`len()`, iteration, `[i]` (negative counts from the end), and slices (a list of
sections). `m_path()` and `m_to_dict()` as for `Section`. A non-integer index raises
`TypeError`; an index out of range raises `IndexError`.

`data_as_model()` returns the supplied model type to static analyzers and the unchanged
native object at runtime. It raises `TypeError` if the argument is not an
`MSection` class and `DataModelMismatchError` when the archive contains another
native class or an unresolved mapping. See [Oasis plugin typing and local editor
stubs](plugins.md#data-as-model).

### Model-binding API

| API | Parameter | Required | Return | Errors and I/O |
| --- | --- | ---: | --- | --- |
| `DataModelBinding(ModelClass)` | Native `type[MSection]` | Yes | Immutable reusable binding | `TypeError` for non-native classes; no network call |
| `binding.bind(entry)` | `Entry` | Yes | The unchanged native `archive.data` instance | Performs the same lazy data read and mismatch validation as `data_as_model()` |
| `entry.data_as_model(value)` | Native model class or `DataModelBinding[T]` | Yes | `T` | A class requires native `isinstance` identity; a generated binding requires the same qualified `m_def` and field fingerprint; otherwise raises `DataModelMismatchError` or `SchemaMismatchError` |
| `Entry.get(id, client=client, schema=value)` | Native model class or `DataModelBinding[T]` | — | `Entry[T]` | Same checks as `data_as_model()` |

For the complete archive, use `Entry.get(..., prefetch="*")` and `entry.archive.native`
(NOMAD's own `EntryArchive`). This transfers more data than one branch; prefer branch
access or `entry.archive.project(...)` in large HPC loops.

### show_path { #show-path }

`nomad_python_api.data.show_path(section, *, resolve=False) -> str` prints and returns
where a section sits — the entry, each step's path, name, and qualified class — and its
reference quantities as stored. With `resolve=True` each reference is followed once and
its target's class and path are added. It reads only the section's definition, so it
works for any model. `entry.show_path(section)` is the same.

### Local stub generation { #stub-generation }

`nomad_python_api.stubs.generate_stubs(models, destination, *,
include_related=True, overwrite=False, max_models=256)` writes editor-only `.pyi`
files that mirror explicitly supplied, installed model modules.

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `models` | `Iterable[type[MSection]]` | **Required** | Trusted native classes already imported by the caller. |
| `destination` | `str | Path` | **Required** | Stub search root; created as needed. |
| `include_related` | `bool` | `True` | Follow subsection classes in the same top-level package. |
| `overwrite` | `bool` | `False` | Explicitly replace target stub modules. |
| `max_models` | `int` | `256` | Bound on selected and related classes. |

<strong class="api-reference-label">Returns</strong> A tuple of written `Path`
objects. <strong class="api-reference-label">Raises</strong> `TypeError` for
non-Metainfo models, `ValueError` for invalid bounds or an unsafe module path, and
`FileExistsError` before writing when a target exists and overwrite is disabled.
The equivalent CLI is `python -m nomad_python_api.stubs MODULE:CLASS --output DIR`.

### Generated modules and their origin { #schema-origins }

| Member | Description |
| --- | --- |
| `register_schema_origin(cls, *, name, upload_id, path, schema_entry_id=None, definition_id=None, endpoint=None)` | Records where a generated class came from; called by generated modules only |
| `origin_of(cls) -> SchemaOrigin | None` | The recorded origin (`name`, `upload_id`, `path`, `schema_entry_id`, `definition_id`, `endpoint`, `qualified_name`) |
| `schema_tools.schema_cache_dir()` | The per-user folder for `--cache` modules |
| `schema_tools.enable_schema_cache(*, permanent=False)` | Makes `nomad_schemas.<name>` importable now; `permanent=True` writes `nomad_schemas.pth` into the environment's site-packages (only when missing or pointing elsewhere). `schema_cache_pth()` is that file, `schema_cache_is_permanent()` whether it is in place. The CLI (`schema generate --cache`) shows the file and the line and asks; `--yes` writes without asking, a run that cannot ask does not write |

With an origin, `schema=<Class>` resolves the stored schema (writes reference the schema
file, also in another project), `Entry.get(..., schema=<Class>)` accepts NOMAD's class built
from that file when its fields match (else `SchemaMismatchError`: generate again), and
`of_type(<Class>)` searches `section_defs.definition_id` when pinned, else
`section_defs.definition_qualified_name`.

### Local schema bundle generation { #schema-bundle-api }

`nomad_python_api.schema_tools.generate_schema_bundle(output, *, plugins=(),
plugin_paths=(), schema_files=(), schema_documents=(), origins=None, include_registered=False,
stubs=False, overwrite=False, max_models=4096, root_model=None, binding_name=None)` combines
explicit trusted local sources.
`generate_full_schema_local(...)` selects all models already registered in the
process plus optional schema files.

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `output` | `str | Path` | **Required** | Generated `.py` module. |
| `plugins` | `Iterable[str]` | `()` | Installed Python plugin import paths. |
| `plugin_paths` | `Iterable[str | Path]` | `()` | Explicit trusted local package directories or `.py` modules. |
| `schema_files` | `Iterable[str | Path]` | `()` | Explicit trusted NOMAD Metainfo YAML/JSON documents. |
| `include_registered` | `bool` | `False` | Include every native model currently registered locally. |
| `stubs` | `bool` | `False` | Also write `output` with the `.pyi` suffix. |
| `overwrite` | `bool` | `False` | Replace both generated targets explicitly. |
| `max_models` | `int` | `4096` | Hard bound on the generated model count. |
| `root_model` | `str | None` | `None` | Qualified or unique short name of the model used for generated bindings. |
| `binding_name` | `str | None` | `None` | Valid Python prefix for the `<name>_Data` binding; requires `root_model`. |

<strong class="api-reference-label">Returns</strong> A tuple of written `Path`
objects. <strong class="api-reference-label">Raises</strong> `ImportError` or
`FileNotFoundError` for missing sources, `ValueError` for malformed schemas,
conflicting qualified definitions, unsafe paths, or exceeded bounds,
and `FileExistsError` before writing when overwrite is disabled.

The generated module exports `MODELS: dict[str, type[MSection]]`, keyed by qualified
`m_def`. Short class names are exported only when unambiguous. With `root_model` and
`binding_name="UP1"`, it also exports the binding `UP1_Data` (inject it with
`schema=UP1_Data`); the companion stub makes its precise type visible to an IDE.

The installed command is `nomad-api schema generate`; use
`nomad-api schema generate-full-local` for the registered local environment. Both
commands accept `--config pyproject.toml`.

### ArchiveRoot { #archive-root }

A `Section` for the whole archive. `m_load(*names)` reads top-level sections (`"*"`
for all) and returns the root. A top-level section NOMAD does not return is
remembered as absent: `name in entry.archive` is `False` and attribute access raises
`AttributeError`.

### ArchiveReference { #archive-reference }

The native NOMAD `MProxy`. `m_proxy_value` is the stored text and
`m_proxy_resolve()` returns its target through the SDK context:

| Text | Resolves within |
| --- | --- |
| `#/path` | The same entry |
| `../upload/archive/<entry_id>#/path` | Another entry of the same project |
| `../upload/archive/mainfile/<path>#/path` | The entry of that mainfile in the same project |
| `../uploads/<upload_id>/archive/<entry_id>#/path`, `/uploads/<upload_id>/archive/<entry_id>#/path` | An entry of another project |

References to raw files (`../upload/raw/…`) raise `ValueError`; a mainfile path that is
not a mainfile raises `ValueError`; inaccessible entries raise `EntryNotFoundError`.
Pickling an `ArchiveReference` gives a plain `str`.

### Workflow views { #workflow-views }

`entry.workflow_view()` gives a `WorkflowView` over the unchanged native workflow.
`WorkflowView.tasks` returns `TaskView` objects. Each task exposes `inputs` and
`outputs` as `LinkView[T]` objects.

| Member | Return | Network |
| --- | --- | --- |
| `LinkView.name` | Link label or `"link"` | None |
| `LinkView.native` | Original native workflow link | None |
| `LinkView.entry`, `.project` | Owning SDK resources | None until resource metadata is read |
| `LinkView.resolve()` | Native target `T` | First call may read; successful target is cached |
| `LinkView.target` | Native target `T` | Property form of `resolve()` |
| `TaskView.predecessors`, `.successors` | Related `TaskView` list | Uses loaded workflow links |

## Typed models { #models .api-reference-section }

Model classes come directly from `nomad-lab` and its schema-plugin packages; see
[Native typed data](typed-data.md). `nomad-python-api` orchestrates REST operations
and returns those native objects rather than owning another model hierarchy.

| Native member | Description |
| --- | --- |
| `nomad.datamodel.EntryArchive` | Root archive class from `nomad-lab` |
| `nomad.datamodel.results` | Core result classes |
| `nomad.datamodel.metainfo.*` | Core ELN, base-section, and workflow classes |
| `runschema.*` | Simulation run-schema classes |
| `simulationworkflowschema.*` | Simulation workflow classes |
| `nomad_simulations.*` | Newer simulation schema classes |
| `cls.m_def`, `section.m_def` | The native NOMAD `Section` definition |

Native definitions provide `qualified_name()`, `name`, `description`, `quantities`,
`sub_sections`, `all_quantities`, `all_sub_sections`, bases, annotations, units,
shapes, and type metadata.

For a section of a known definition, a name the definition has but the archive leaves
out reads as `None` (an empty `SectionList` if it repeats); a name it does not have
raises `AttributeError`. Sections of unknown definitions get the class of the parent's
subsection definition, or `Section`.

## Queries { #queries .api-reference-section }

Search entries with typed fields; see [Search entries and build tables](search.md).
Import `F`, `field`, `Field`, `Condition`, `EntryQuery`, and `Table` from
`nomad_python_api.data`.

### Archive paths { #archive-paths }

`A` (also `ArchivePath`) names archive branches through `EntryArchive`'s definitions:
`A.results.material`, `A.run[0].calculation[-1].energy`. Names are checked, including
names of subclasses (`A.workflow2.results.is_converged_geometry`); under `data` any name
is accepted, for custom schemas. Unknown names raise `AttributeError` with suggestions;
`[i]` on a section that does not repeat raises `TypeError`. `A.of(SchemaClass)` starts at
`data` and checks every name against the injected class: `A.of(XRDMeasurement).peaks.position`;
a misspelled name raises with suggestions. Top-level names include any slot the installed
model defines (`A.WKlogic.chains.weight`).

| Member | Description |
| --- | --- |
| `path.required` | NOMAD's `required` selection, such as `{"run[0]": {"calculation[-1]": {"energy": "*"}}}` |
| `path.path` | The path as text: `run[0].calculation[-1].energy` |
| `a \| b` | A `Selection` of several paths; `selection.required` merges them (`"*"` covers a branch) |

Objects (`prefetch`) drop indices and load whole lists, because NOMAD returns only the
selected items of a list and positions would shift; operations send the indices.

### Typed inputs of operations { #typed-inputs }

The `client.entries` and `client.datasets` operations accept the SDK's typed objects
next to NOMAD's REST shapes:

| Parameter | Typed | REST shape |
| --- | --- | --- |
| `query=` | A [`Condition`](#fields) (`F.upload_id == "UP1"`) or an [`EntryQuery`](#entry-query) | `{"upload_id": "UP1"}` |
| `required=` (metadata searches) | A list of fields: `[F.entry_id, F.results.material]` | `{"include": ["entry_id", …]}` |
| `required=` (archive reads) | An [`A` path or selection](#archive-paths) | `{"results": {"material": "*"}}` or `"*"` |
| `order_by=` | A field: `F.entry_create_time` | `"entry_create_time"` |

### Structure files { #structure-files }

| Member | Description | Scope |
| --- | --- | --- |
| `client.entries.get_system(entry, *, path, format="cif", wrap_mode="original")` | Structure bytes for a native system path | `systems:read` |
| `client.entries.download_system(entry, *, path, destination, format=None, wrap_mode="original")` | Atomically writes the structure and returns the path | `systems:read` |

### Fields { #fields }

| Member | Description |
| --- | --- |
| `F.<name>.<name>…` | A `Field`; each name is checked against NOMAD's definitions of the entry metadata and `results`; unknown names raise `AttributeError` with suggestions |
| `field("a.b.c")` | The same from a dotted name |
| `field.path`, `field.definition` | The dotted name; the `QuantityDefinition` or `SectionDefinition` |
| `field.to(unit)` | The field reported in `unit` (a unit object such as `u.eV`, or its name) by `get_values` and `to_table` |
| `==`, `!=`, `>`, `>=`, `<`, `<=` | A `Condition`. Quantities convert to the stored unit, datetimes to ISO text; enum values are checked |
| `between(low, high)`, `isin(values)`, `contains(value)`, `contains_all(values)`, `contains_any(values)`, `excludes(values)` | Range and list conditions |

`Condition.query` is the NOMAD query; combine conditions with `&`, `|`, and `~`.

`F.of(cls)` starts the fields of a plugin section's data (`data.<path>#<class>`); see
[Search plugin data](plugins.md#search). `field.suggest(text, *, client, size=5)` returns
values that complete `text` (`suggestions:read`).

### EntryQuery { #entry-query }

`Entries(client=client)` (owner `visible`; `client.data.entries`), `Entries(client=client, owner=…)`, and
`project.entries` (limited to the project) start a query. Building methods return a
new query and send nothing.

| Method | Description |
| --- | --- |
| `filter(*conditions, **equals)` | Adds conditions; keywords are equality on top-level fields |
| `of_type(definition)` | Entries with a section of this definition or a subclass: a native NOMAD/plugin class, a `SectionDefinition`, or a name |
| `where(predicate)` | A local filter run on each `Entry` after the search |
| `sort_by(field, *, descending=False)`, `limit(n)`, `page_size(n)` | Order, maximum, request page size (default 50) |
| iterate, `first()` | `Entry` objects |
| `with_lowest(field, count=None)`, `with_highest(…)` | The entry (or a list of `count`) with the extreme value |
| `count()`, `count_by(field, *, size=20)` | Number of entries; entries per value (a terms aggregation) |
| `get_values(field)` | Typed values of one field per entry |
| `to_table(*fields, **named)` | A `Table` with `entry_id` and the fields |
| `prefetch(*items)` | Entries with these sections or [`A` branches](#archive-paths) loaded, one archive query per page |
| `projects(*, size=100)`, `datasets(*, size=100)` | The projects or datasets of the matching entries (one aggregation each) |
| `set_metadata(*, verify_only=False, **fields)` | Sets `comment`, `references`, or `external_id` on every matching entry in one edit (`entries:write`) |
| `query`, `as_rest_request(*fields)` | The NOMAD query; the full `POST /entries/query` request |

### Table { #table }

`columns`, `rows`, `len()`, iteration over rows, `column(name)`, `to_dicts()`,
`to_csv(path, *, replace_existing=False)`, and `to_pandas()` (needs pandas). CSV writes
are atomic and refuse to replace an existing file unless requested. Printing a table gives aligned text.

## Custom schemas { #custom-schemas .api-reference-section }

See [Custom schemas and ELN data](custom-schemas.md).

### nomad_python_api.schema { #schema-module }

| Member | Description |
| --- | --- |
| `MSection`, `Section`, `Quantity`, `SubSection`, `Reference` | Re-exports of NOMAD's native Metainfo building blocks |
| `normalize(section, archive=None, logger=None)` | Runs the section's normalizer locally. Without `archive`, uses the section's archive, or a temporary one with `metadata` (the section is not moved), as NOMAD's own normalizers expect; messages go to the `nomad_python_api.normalize` logger |
| `unit(name)` | Parses a unit with NOMAD's Pint registry |

Define local/plugin classes with NOMAD's normal `m_def = Section(...)`, `Quantity(...)`,
and `SubSection(...)` declarations. The SDK has no separate annotation schema language.

### `schema=` values { #schema-values }

Everything `schema=` accepts, as one public type: `SchemaInput` (`from nomad_python_api.data
import SchemaInput`). A class or a `DataModelBinding` gives `Entry[YourClass]`; the other forms
name a schema without a Python class and give `Entry[Any]`; a value that names no schema (a
number, say) is a type error.

| You have | Pass | Writing | Reading | Editor type |
| --- | --- | --- | --- | --- |
| A class from nomad-lab or an installed plugin | `schema=ZeissSample` | ✓ fields compared with the deployment's | ✓ | `Entry[ZeissSample]` |
| A class you stored with `project.schemas.create` | `schema=HisPy` | ✓ | ✓ | `Entry[HisPy]` |
| A class from a generated or cached module | `schema=LabZeiss` | ✓ | ✓ same file, same fields | `Entry[LabZeiss]` |
| A class someone handed you as code | `schema=HisPy` | store it first | ✓ when the fields match | `Entry[HisPy]` |
| NOMAD's definition ID | `schema="9f1e…"` | ✓ | ✓ | `Entry[Any]` |
| NOMAD's qualified name | `schema="entry_id:<schema entry>.HisPy"` | ✓ | ✓ | `Entry[Any]` |
| The schema file's entry, or one that uses it | `schema=entry` | ✓ | ✓ | `Entry[Any]` |
| A schema package | `schema=package` | ✓ | ✓ | `Entry[Any]` |
| A schema reference | `schema="../uploads/<id>/raw/<file>#/definitions/section_definitions/0"` | ✓ | ✓ | `Entry[Any]` |
| A class name | `schema="nomad.datamodel.metainfo.eln.ELNSample"` | ✓ | ✓ base classes too | `Entry[Any]` |
| A plugin | `schema=plugins.zeiss_lab` | ✓ the data's class must be the plugin's | ✓ "data from this plugin" | `Entry[Any]` |
| A `DataModelBinding` | `schema=LabZeiss_Data` | ✓ | ✓ | `Entry[LabZeiss]` |
| A class only for this entry | `schema="embed"` | ✓ the class is written into the entry's file | — | — |

The same values work in `Entry.get`, `Entry.create`, `project.create_entry`,
`entry.section(name, schema=…)`, `entry.sections(…)`, and `client.data.check_schema`.
`entries.of_type()` takes classes, definition IDs, and qualified names.

The guide walks through when to use which: [Using schemas](using-schemas.md#advanced).

### Building and changing data { #data-changes }

| Member | Description |
| --- | --- |
| `Cls(**values)` | New data for any section class (generated, custom, or yours); values are checked and converted to the definition's units |
| `Entry.create(*, project, data, file_name, schema=None, format=None, folder="", m_def=None, strict=True, wait=True, timeout=600)`, `project.create_entry(data, *, file_name, ...)` | Writes `data` as an archive file and returns the processed `Entry` (`uploads:write`). See the parameters below |
| `section.<name> = value` | Changes a quantity or subsection of `entry.data`; parsed sections raise `AttributeError` |
| `entry.unsaved_changes` | Pending changes by archive path |
| `entry.save_changes(*, wait=True, timeout=600)` | Checks the data (unknown attributes raise), rewrites the `.archive.json`/`.archive.yaml` mainfile in its format keeping its `m_def`, and waits for processing (`ProcessingFailedError` on failure); other mainfiles raise `ValueError` (`uploads:write`) |

| `Entry.create` parameter | Description |
| --- | --- |
| `data` | A section instance, or a dict of values (needs `schema`) |
| `schema` | Anything that names a model, typed `SchemaInput` ([every value](#schema-values)): a section class (built-in, plugin, generated, or stored with `project.schemas.create`), a `DataModelBinding`, a `SchemaPackage`, an `Entry`, a definition ID, a schema reference, `entry_id:<schema entry>.<Name>`, a class name, `plugins.<name>`, or `"embed"` (the class and the classes it uses are written into the same file). Your local class is compared field by field with the stored one. Omitted for a class stored with `schemas.create` in this session: that schema |
| `file_name` | A bare name (`"sample_03"`) or a full `*.archive.json`/`*.archive.yaml` name; no folders (use `folder`) |
| `format` | `ArchiveFormat.JSON` (default) or `ArchiveFormat.YAML` (or `"json"`/`"yaml"`); must match a full `file_name` |
| `m_def` | Overrides the written class reference; by default the schema-file reference for classes from a project's schema file, else the class name of a nomad-lab or installed plugin class |
| `strict` | For dict data: refuse converted types (`"12.5"` for a number, `42` for text) |
| `replace_existing` | `False` (default): an existing file raises `FileExistsError`; `True` replaces it (the same entry is reprocessed). Also on `schemas.create()` and `schemas.upload()` |
| `check_deployment` | `True` (default): a plugin class's own fields (names; for quantities type, unit, and shape) are compared with the deployment's (`/schemas/<class>`, once per class and client); differences raise `SchemaMismatchError`, a class the deployment lacks `SchemaNotStoredError`; when `/schemas` cannot be read (permission, server error, connection) the write goes ahead with a warning, once per class |

Before uploading, `Entry.create` raises `SchemaMismatchError` for unknown field names
(dict keys or attributes), wrong types in dicts (with `strict`), incompatible units, a
`data` class not derived from `EntryData`, or a local class that differs from the stored
schema; `SchemaNotStoredError` (a `ValueError`) for a class NOMAD cannot find (script-only, not stored), with the options;
`DataModelMismatchError` when an instance is not of the injected class. After waiting,
failed processing raises `ProcessingFailedError`. A reference to another entry's section
(`sample=sample_entry.data`) is written as `../upload/archive/<entry_id>#<path>`. With
`/info` already read, a plugin class whose installed version differs from the
deployment's gives a `DeploymentVersionWarning`.

### SchemaPackage and Schema { #schema-objects }

| Member | Description | Scope |
| --- | --- | --- |
| `client.data.schema_package(source, *, path=None)` | The schema package from any starting point: a definition ID, a reference `../uploads/<id>/raw/<file>#/definitions/…`, a schema `RawFile`, an `Entry` (the schema file's or one whose data uses it), a class from a generated module, a `SchemaPackage`, or a `Project`/project ID with `path=`. Built-in and plugin classes raise `TypeError` | `entries:read` |
| `SchemaPackage(definition_id, *, client)` | The package containing a section definition: `/metainfo` when it has it, else NOMAD's search index (`section_defs.definition_id`); one object per ID and client | `metainfo:read`, `entries:read` |
| `package.qualified_name(section)` | How NOMAD's search index names a class of the file: `entry_id:<schema entry>.<section>` | — |
| `package.to_module(output=None, *, cache=False, name=None, binding_name=None, root_model=None, stubs=False, replace_existing=False)` | Writes an importable module of the schema's classes (definitions only), each recording its origin so `schema=<Class>` needs no IDs; `cache=True` writes `nomad_schemas.<name>` to the per-user cache (default name: `package.module_name()`, the file's name and the start of the schema entry's ID). Returns the written paths | `entries:read` |
| `package.section_name(definition_id)` | The name of the package's section with that definition ID: matched by each stored section's own ID, else by position in `snapshot_section_ids` (file order) | `metainfo:read` |
| `package.name`, `project`, `entry`, `path` | The package name, the project and `Schema` entry of its file, the file path | `metainfo:read` (once) |
| `package.sections`, `package.section(name)` | The package's section classes, as used for its data | `entries:read` |
| `package.definition_ids`, `package.record` | NOMAD's section definition IDs; the `PackageDefinitionResponse` | `metainfo:read` |
| `package.describe()` | The sections with bases and sizes, and when the package was read | as above |
| `package.status()` | A `ProcessingStatus` (`status`, `errors`, `ok`) for the schema file | `entries:read` |
| `package.refresh()`, `schema.refresh()` | Forget what was read; the next use reads again | — |
| `Schema(name or class, *, client)` | An installed section definition (built-in or plugin); one object per name and client. Sections of a project's schema files raise `ValueError` | — |
| `schema.section` | The class installed locally (nomad-lab or the plugin's distribution); `SchemaNotFoundError` if it is not installed | — |
| `schema.json_schema(*, unit_value=False, section_subtypes=False, property_subtypes=False)` | NOMAD's JSON Schema, read once per option set | `schemas:read` |
| `schema.definition_id`, `schema.describe(...)` | The definition's ID (from `$id`); the class's description | `schemas:read` / — |

### ProjectSchemas { #project-schemas }

`project.schemas` lists the custom schemas defined in a project (its `Schema` entries).

| Member | Description |
| --- | --- |
| iterate, `names()` | The section classes; their names |
| `packages` | The project's schema files as `SchemaPackage` objects |
| `schemas[name or cls]` | The class built from the project's definition; `KeyError` if absent, `LookupError` naming the files if several define it |
| `reference(name or cls)` | The `m_def` data in this project uses |
| `create(*classes, file_name=None, format=None, package_name=None, folder="", replace_existing=False, wait=True, timeout=600)` | Writes the classes as a schema file (bare `file_name` + `ArchiveFormat`, as for `Entry.create`), waits, and returns its `SchemaPackage`; `ProcessingFailedError` if NOMAD cannot process it. Your classes are remembered for this client, so `schema=HisPy` (or no `schema=`) uses the stored file |
| `upload(path, *, folder="", wait=True, timeout=600)` | Uploads an existing `*.archive.yaml`/`*.archive.json` schema file; returns its `SchemaPackage` |

`SchemaMismatchError` (in `nomad_python_api.exceptions`) lists incompatible declared
names, value types, shapes, units, enums, references, and subsection cardinality in
`problems`. A local class may intentionally declare only the fields its script uses.

## Administration { #administration .api-reference-section }

See [Administer projects and datasets](admin.md).

### Project members and ownership { #project-admin }

| Member | Description | Scope |
| --- | --- | --- |
| `members` | `Members`: `main_author`, `coauthors`, `reviewers`, `coauthor_groups`, `reviewer_groups`, `writers`, `viewers` (IDs); `role_of(member)` | `uploads:read` |
| `member_users()` | `{"main_author": [User], "coauthor": [...], "reviewer": [...]}` | `uploads:read` |
| `add_member(*members, role="coauthor")`, `remove_member(*members, role=None)` | Users (`User`, `Account`, ID, `{"user_id"}`) or groups (`Group`, `{"group_id"}`); one edit per call | `uploads:write` |
| `set_embargo(months)` | 0 to 36 months, before publishing | `uploads:write` |
| `transfer_ownership(*, to)`, `ownership_transfers` | Creates an [ownership transfer](../identity/api.md); the bound transfer operations | `uploads:write` |
| `download_bundle(*, destination, include_raw_files=None, include_archive_files=None, include_datasets=None, include_schemas=None, replace_existing=False)` | The bundle zip | `uploads:export` |
| `Data(client=client).import_bundle(*, file, embargo_months=0, wait=True, timeout=600)` | The imported `Project` (administrators) | `uploads:import` |

### Datasets as objects { #dataset-objects }

`Datasets(client=client)` (`client.data.datasets`) creates and finds datasets: `create(name, *, entries=(), query=None)`,
`datasets[id]`, iteration over your datasets, `find(**filters)`. A `Dataset` has `id`,
`name`, `doi`, `record` (the REST [`Dataset` model](#dataset-model)), `entries` (an
[`EntryQuery`](#entry-query)), `add_entries(*entries, query=None)`,
`remove_entries(...)`, `assign_doi(*, confirm=False)`, `delete(*, confirm=False)`, and
`refresh()`, and `projects` (the projects of its entries). `entry.datasets` lists an entry's datasets;
`project.datasets` lists the datasets that contain entries of a project.

### Workflow graphs { #workflow-graph }

`entry.workflow_graph(*, max_depth=10, max_nodes=1000)` returns a bounded `WorkflowGraph`: `root`, `nodes`,
`walk()`, `problems`, `requests` (archive requests made), `truncated` (the node bound was
reached), `to_mermaid()`, and a tree as
`str()`. Each `WorkflowNode` has `key`, `name`, `kind`, `entry_id`, `depth`, `state`
(`ok`, `truncated`, `inaccessible`, `cycle`, `repeated`), `section`, `children`, `inputs`,
and `outputs` (`(name, "entry:path")` pairs).

## Uploads { #upload-operations .api-reference-section }

### UploadOperations

Access the upload operations through `client.uploads`.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `list(*, limit=None, extra_query=None, **filters)` | REST filters `roles`, `include_all`, `upload_id`, `doi`, `upload_name`, `is_processing`, `is_published`, `process_status`, `is_owned`, plus paging `page_size`, `order_by`, `order`, `page_after_value`, `page`, `page_offset`. | Lazy `PagedList[Upload]` | `uploads:read` |
| `get(upload)` | An `Upload` or upload ID. | `Upload` | `uploads:read` |
| `create(*, files=(), upload_name=None, embargo_length=None, publish_directly=False, overall_timeout=None, extra_query=None)` | Local file paths; an upload name; embargo months (0–36). | `Upload` | `uploads:write`, plus `uploads:publish` with `publish_directly=True` |
| `edit(upload, *, metadata=None, verify_only=False, query=None, owner=None, entries=None, entries_key=None, extra_json=None)` | `metadata` in NOMAD's edit format; `verify_only=True` checks without applying. | `Upload` | `uploads:write` |
| `begin_process(upload)` | Upload. | [`UploadPoller`](#upload-poller) | `uploads:process` |
| `stop_processing(upload)` | Upload. | `Upload` | `uploads:process` |
| `begin_publish(upload, *, embargo_length=None)` | Upload; optional new embargo in months (0–36). | `UploadPoller` | `uploads:publish` |
| `lift_embargo(upload)` | Upload. | `Upload` | `uploads:publish` |
| `delete(upload)` | An unpublished upload that is not processing. | `Upload` | `uploads:write` |
| `wait(upload)` | Upload. | `UploadPoller` for the current processing | `uploads:read` |
| `list_entries(upload, *, limit=None, **paging)` | Upload; paging options. | Lazy `PagedList[UploadEntry]` | `uploads:read` |
| `get_entry(upload, entry_id)` | Upload and entry ID. | `UploadEntry` | `uploads:read` |
| `download_bundle(upload, *, destination, include_raw_files=None, include_archive_files=None, include_datasets=None, include_schemas=None, replace_existing=False, max_bytes=None, overall_timeout=None)` | Upload; include options default to the deployment's settings. | `Path` of the bundle zip | `uploads:export` |
| `import_bundle(*, file, embargo_length=None, overall_timeout=None)` | A bundle zip. Administrators and Oasis administrators only. | `Upload` | `uploads:import` |
| `get_operation_info(name)` | Unqualified name, such as `"publish"`. | `OperationInfo` | None |

<strong class="api-reference-label">Raises</strong> `UploadNotFoundError` for a missing upload, `UploadRequestError` when NOMAD rejects a write for the upload's state, `DataWriteOutcomeUnknownError` for an uncertain write, `ValueError` for invalid arguments, and the [shared request errors](../identity/api.md#exceptions).

#### UploadPoller { #upload-poller }

Returned by `begin_process()`, `begin_publish()`, and `wait()`.

| Member | Description |
| --- | --- |
| `snapshot` | The latest `Upload` seen by the poller. |
| `done()` | Whether the latest snapshot has finished processing. Local; no request. |
| `result(*, timeout=600, interval=2.0, max_interval=15.0)` | Polls `GET /uploads/{upload_id}` with growing intervals until processing ends, then returns the final `Upload`. Raises `ProcessingTimeoutError` after `timeout` seconds; processing continues on NOMAD. |

#### Upload model { #upload-model }

`Upload` inherits NOMAD's `UploadProcData` model, so its fields are NOMAD's own. Unknown
server fields are ignored, lists are tuples (empty when NOMAD sends none), and the server
file-system path is excluded from `repr` and `model_dump()`.

| Field | Type | Description |
| --- | --- | --- |
| `upload_id` | `str` | Upload ID |
| `upload_name`, `description` | `str \| None` | Name and description |
| `upload_create_time`, `publish_time` | `datetime \| None` | Creation and publication time |
| `main_author` | `str \| None` | User ID of the main author |
| `coauthors`, `reviewers`, `writers`, `viewers` | `tuple[str, ...]` | User IDs per role; each also has a `_groups` variant with group IDs |
| `published`, `with_embargo` | `bool` | Publication and embargo state |
| `embargo_length` | `int` | Embargo in months |
| `license`, `doi` | `str \| None`, any | License and DOI information |
| `entries` | `int \| None` | Number of entries |
| Processing fields | see below | From [`ProcessingState`](#processing-state) |

#### ProcessingState { #processing-state }

NOMAD's processing fields (`ProcData`), shared by `Upload` and `UploadEntry`. The
`ProcessingState` mixin adds the three status properties.

| Field or property | Type | Description |
| --- | --- | --- |
| `process_status` | `str \| None` | NOMAD's status: `READY`, `PENDING`, `RUNNING`, `WAITING_FOR_RESULT`, `SUCCESS`, `FAILURE`, `DELETED` |
| `process_running` | `bool` | Whether a process runs |
| `current_process`, `last_status_message` | `str \| None` | The current or last process and its message |
| `errors`, `warnings` | `tuple` | Messages reported by processing |
| `complete_time` | `datetime \| None` | When the last process finished |
| `is_processing` | `bool` property | `True` while pending or running |
| `succeeded`, `failed` | `bool` properties | Finished with `SUCCESS` or `FAILURE` |

#### UploadEntry model { #upload-entry-model }

An entry as seen from its upload (inherits NOMAD's `EntryProcData`): `entry_id`, `upload_id`,
`mainfile`, `mainfile_key`, `parser_name`, `entry_create_time`, `entry_metadata`, and
the processing fields.

## Raw files { #raw-operations .api-reference-section }

### RawOperations

Access the raw-file operations through `client.raw`. Every `path` is a path inside the
upload, given as a string (`"relax/POSCAR"`) or a tuple of names (`("relax", "POSCAR")`).
Paths with `.` or `..` segments, backslashes, or control characters raise `ValueError`.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `get_rawdir(upload, path="", *, include_entry_info=False, page_size=None, page_after_value=None)` | Upload and path; an empty path is the root. | [`RawDirResponse`](#raw-models) | `uploads:read` |
| `list_dir(upload, path="", *, include_entry_info=False, limit=None, page_size=None)` | Folder path. | Lazy `PagedList[RawDirElement]` | `uploads:read` |
| `read_bytes(upload, path, *, offset=None, length=None, decompress=None, max_bytes=16 MiB, overall_timeout=None)` | File path; optional byte range. | `bytes` | `uploads:read` |
| `download(upload, path, *, destination, replace_existing=False, offset=None, length=None, decompress=None, compress=None, glob_pattern=None, re_pattern=None, include_files=None, max_bytes=None, overall_timeout=None)` | A file, or a folder with `compress=True`. | `Path` of the saved file | `uploads:read` |
| `download_upload(upload, *, destination, replace_existing=False, max_bytes=None, overall_timeout=None)` | A published upload. | `Path` of the saved zip | `uploads:read` |
| `upload_files(upload, *, files, path="", overwrite_if_exists=True, auto_decompress=True, trigger_processing=True, overall_timeout=None, extra_query=None)` | Local files and a target folder. | `Upload` | `uploads:write` |
| `delete(upload, path, *, trigger_processing=True, delete_everything=False)` | File or folder path. An empty path requires `delete_everything=True`. | `Upload` | `uploads:write` |
| `create_dir(upload, path)` | New folder path. | `Upload` | `uploads:write` |

<strong class="api-reference-label">Raises</strong> `RawFileNotFoundError` for a missing upload or path, `FileExistsError` or `IsADirectoryError` for the local destination, `InvalidResponseError` when a download exceeds `max_bytes`, `ValueError` for unsafe paths or archives, and the upload write errors for writes.

#### Raw-file models { #raw-models }

| Model | Fields |
| --- | --- |
| `RawDirResponse` | `path`, `access`, `file_metadata: RawFileInfo \| None`, `directory_metadata: RawDirListing \| None`, `pagination`; properties `is_file` and `data` (the folder's children on this page) |
| `RawFileInfo` | `name`, `size`, `entry_id`, `parser_name` |
| `RawDirElement` | The `RawFileInfo` fields plus `is_file` |
| `RawDirListing` | `name`, `size`, `content: tuple[RawDirElement, ...]` |

## Entries and archives { #entry-operations .api-reference-section }

### EntryOperations

Access the entry operations through `client.entries`. `owner` follows NOMAD: when
omitted, NOMAD searches **public** data only; see
[Choose whose data to search](entries.md#owner). `query` uses
NOMAD's search syntax.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `query(*, owner=None, query=None, pagination=None, required=None, aggregations=None)` | One page of a search. | [`EntryQueryPage`](#entry-models) | `entries:read` |
| `iter_query(*, owner=None, query=None, required=None, page_size=None, order_by=None, order=None, limit=None)` | A search over all pages. | Lazy `BodyPagedList[dict]` of metadata | `entries:read` |
| `get(entry, *, include=None, exclude=None)` | Entry ID. | `EntryMetadataResult` | `entries:read` |
| `edit(*, metadata, owner=None, query=None, entries=None, entries_key=None, verify_only=False, extra_json=None)` | Entry-level fields; select entries with `entries` or `query`. | `EntryEditResult` | `entries:write` |
| `get_archive(entry, *, required, max_response_bytes=32 MiB)` | Entry ID and an explicit `required` selection, or `"*"`. | `EntryArchive` | `entries:read` |
| `query_archives(*, required, owner=None, query=None, pagination=None, max_response_bytes=32 MiB)` | One page of archive parts. | `EntryArchivePage` | `entries:read` |
| `iter_archives(*, required, owner=None, query=None, page_size=None, limit=None, max_response_bytes=32 MiB)` | Archive parts over all pages. | Lazy `BodyPagedList[EntryArchive]` | `entries:read` |
| `download_archive(entry, *, destination, replace_existing=False, max_bytes=None, overall_timeout=None)` | Entry ID. | `Path` of the JSON file | `entries:read` |
| `download_archives(*, destination, owner=None, query=None, required=None, files=None, replace_existing=False, max_bytes=None, overall_timeout=None)` | A search. | `Path` of the zip | `entries:read` |
| `get_raw_files(entry)` | Entry ID. | `EntryRawFiles` | `entries:read` |
| `iter_raw_files(*, owner=None, query=None, page_size=None, limit=None)` | A search. | Lazy `BodyPagedList[EntryRawFiles]` | `entries:read` |
| `download_raw(entry, *, destination, compress=None, glob_pattern=None, re_pattern=None, include_files=None, replace_existing=False, max_bytes=None, overall_timeout=None)` | Entry ID. | `Path` of the zip | `entries:read` |
| `download_raw_file(entry, path, *, destination, offset=None, length=None, decompress=None, replace_existing=False, max_bytes=None, overall_timeout=None)` | Entry ID and a path relative to the mainfile's folder. | `Path` of the file | `entries:read` |
| `download_raw_query(*, destination, owner=None, query=None, files=None, replace_existing=False, max_bytes=None, overall_timeout=None)` | A search. | `Path` of the zip | `entries:read` |

<strong class="api-reference-label">Raises</strong> `EntryNotFoundError` for a missing entry, `EntryRequestError` when NOMAD rejects a query or edit, `DataWriteOutcomeUnknownError` for an uncertain edit, `InvalidResponseError` when a reply exceeds its size limit, `TypeError` when `required` is missing from an archive read, and `ValueError` for an invalid `owner` or selection.

#### Entry models { #entry-models }

Metadata and archive content are returned as plain JSON dictionaries, exactly as
NOMAD sends them.

| Model | Fields |
| --- | --- |
| `EntryQueryPage` | `owner`, `pagination`, `data: tuple[dict, ...]`, `aggregations` |
| `EntryMetadataResult` | `entry_id`, `data: dict` |
| `EntryArchive` | `entry_id`, `upload_id`, `parser_name`, `archive: dict` |
| `EntryArchivePage` | `owner`, `pagination`, `data: tuple[EntryArchive, ...]` |
| `EntryRawFiles` | `entry_id`, `upload_id`, `mainfile`, `mainfile_key`, `files: tuple[EntryRawFile, ...]` (`path`, `size`), mainfile first |
| `EntryEditResult` | The edit request as NOMAD accepted it: `owner`, `query`, `metadata`, `entries`, `entries_key`, `verify_only` |

#### Lazy listings { #lazy-listings }

`PagedList` (GET listings) and `BodyPagedList` (POST searches) fetch pages while you
iterate and stop after `limit` items. `pages()` returns the raw pages, including
`pagination.total`. A repeated continuation token raises `InvalidResponseError`.

Structures, suggestions, and search quantities:

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `get_system(entry, *, path, format=StructureFormat.CIF, wrap_mode=WrapMode.ORIGINAL, max_bytes=64 MiB)` | `path`: `run/<i>/system/<j>` or `results/material/topology/<i>`, as text or an `A` path | `bytes` | `systems:read` |
| `download_system(entry, *, path, destination, format=…, wrap_mode=…, replace_existing=False)` | As `get_system`, written to a file | `Path` | `systems:read` |
| `get_suggestions(*, quantities, input, size=5)` | Field names or `F` fields, the text to complete | `{name: [values]}` | `suggestions:read` |
| `search_quantities(*, app_path="entries", input=None, dtype=None, aggregatable=None, page_size=100)` | The app, filters | List of `SearchQuantityInfo` | `apps:read` |

## Datasets { #dataset-operations .api-reference-section }

### DatasetOperations

Access the dataset operations through `client.datasets`.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `list(*, limit=None, extra_query=None, **filters)` | REST filters `dataset_id`, `dataset_name`, `user_id`, `dataset_type`, `doi`, `prefix`, plus paging. | Lazy `PagedList[Dataset]` | `datasets:read` |
| `get(dataset)` | A `Dataset` or dataset ID. | `Dataset` | `datasets:read` |
| `create(*, dataset_name, dataset_type="owned", entries=None, query=None)` | A name; entry IDs or a query. `dataset_type` is `"owned"` or `"foreign"`. | `Dataset` | `datasets:write` |
| `delete(dataset)` | A dataset without a DOI. | `Dataset` | `datasets:delete` |
| `assign_doi(dataset)` | A dataset you own, with at least one entry. | `Dataset` with its `doi` | `datasets:assign_doi` |

To add entries to an existing dataset, edit the entries:
`client.entries.edit(metadata={"datasets": {"add": [dataset_id]}}, entries=[...])`.

<strong class="api-reference-label">Raises</strong> `DatasetNotFoundError`, `DatasetRequestError` (for example deleting a dataset with a DOI), and `DataWriteOutcomeUnknownError` for an uncertain write.

#### Dataset model { #dataset-model }

| Field | Type | Description |
| --- | --- | --- |
| `dataset_id`, `dataset_name` | `str`, `str \| None` | ID and name |
| `user_id` | `str \| None` | Owner's user ID |
| `doi`, `pid` | `str \| None` | DOI and persistent ID, once assigned |
| `dataset_create_time`, `dataset_modified_time` | `datetime \| None` | Timestamps |
| `dataset_type` | `"owned"`, `"foreign"`, or `None` | NOMAD's dataset type |
| `query`, `entries` | `dict \| None`, `tuple[str, ...] \| None` | How the dataset selects entries |

## Deployment and describe() { #discover .api-reference-section }

### Deployment { #deployment }

`Deployment(client=client)` is `client.data.deployment`. It reads `GET /info` once
(`info:read`); `refresh()` reads again.

| Member | Returns |
| --- | --- |
| `version`, `name`, `oasis`, `endpoint`, `statistics` | NOMAD version, deployment name, whether it is an Oasis, API URL, counts |
| `info` | The typed `/info` reply ([`DeploymentInfo`](#info-operations)) |
| `parsers` | A catalog of `Parser`: `name`, `full_name`, `id`, `description`, `plugin`, `built_in`, `aliases`, `mainfile_name_re`, `mainfile_mime_re`, `mainfile_contents_re`, `matches(path, *, contents=None)`; `parsers.for_file(path, *, contents=None)` |
| `plugins` | A catalog of `Plugin`: `name`, `version`, `description`, `homepage`, `documentation`, `repository`, `entry_points` |
| `schema_packages` | A catalog of deployment schema-plugin metadata. Exact Python types require the matching plugin wheel installed locally |
| `apps`, `normalizers` | Catalogs of `App` (`path`, `label`, `category`) and `Normalizer` |
| `codes` | `{code name: homepage}` |
| `search_quantities(*, app="entries", dynamic=None, text=None, page_size=100)` | A catalog of `SearchQuantity` (`name`, `description`, `dtype`, `unit`, `dynamic`, `aggregatable`, `schema`) that an app searches; `dynamic=True` keeps those plugins' schemas define (`apps:read`) |
| `compatibility()` | A [`Compatibility`](#compatibility) of the installed nomad-lab and plugin distributions with this deployment |
| `sync_plugins(*, only=(), dry_run=False, yes=False, requirements=None, allow_system=False, allow_unconfirmed=False)` | A `PluginSyncReport` (`endpoint`; `items`: `name`, `deployed`, `installed`, `status` `matching`/`planned`/`installed`/`failed`/`skipped`/`refused`, `requirement`, `confirmed`, `source`, `repository`, `message`; `ok`, `requirements`, `installer`). Installs only with `yes=True`, and only confirmed requirements unless `allow_unconfirmed=True`; invalid names, versions, or repository URLs from the deployment are refused; same as `nomad-api plugins sync` |
| `describe()` | A [`Description`](#description) of the deployment |

A catalog iterates its items; `catalog["name"]` also accepts an item's full name, ID, or
alias, and raises `KeyError` with suggestions; `get()`, `names`, `find(text)`, `len()`,
`in`, and `describe()` work as expected.

### Compatibility { #compatibility }

`deployment.compatibility()` compares the deployment's NOMAD version and each plugin
in `/info` that provides schema packages with the distributions installed locally
(found by distribution or import package name). Guide:
[Check compatibility](plugins.md#compatibility).

| Member | Returns |
| --- | --- |
| `ok` | `True` when every package is installed in the deployment's major.minor release line |
| `nomad`, `plugins`, `checks` | The `PackageCheck` for nomad-lab, for each schema plugin, and all of them |
| `problems` | The checks that are not `ok` |
| `compatibility["name"]` | One `PackageCheck` by distribution name; `KeyError` otherwise |
| `describe()` | A table of all packages |
| `PackageCheck` | `name`, `distribution` (installed distribution name), `deployed`, `installed`, `status` (`ok`, `different_minor`, `different_major`, `missing`, `unknown`), `fix` (a `pip install` command, or `None`) |

While reading data, the SDK issues `UntypedDataWarning` once per class when data
names a class that is not installed (it is then read as a mapping), and
`DeploymentVersionWarning` once per client when `/info` was read and reports another
release line than the installed nomad-lab. Neither sends a request.

### describe() { #description }

| Call | Describes |
| --- | --- |
| `SectionClass.m_def` | Native definition: bases, quantities, subsections, annotations |
| `section.m_def`, `section.m_to_dict(with_meta=False)` | Native definition and stored values |
| `entry.describe()`, `entry.metadata.describe(*, depth=0)`, `project.describe()`, `dataset.describe()` | The object |
| `F.describe(*, depth=0)`, `F.<field>.describe(...)`, `A.<path>.describe(*, depth=0)` | Search fields and archive paths |

Each returns a `Description` (`nomad_python_api.data`): `title`, `kind`, `name`, `text`,
`facts` (label, value pairs), `groups` (named tuples of `Row` with `name`, `kind`,
`value`, `text`), `group(name)`, `names`, `children`, and `to_dict()`. `str()` gives the
aligned text; notebooks show Markdown tables. `depth` must be 0 or a positive integer.

## Deployment information { #info-operations .api-reference-section }

### InfoOperations

Access deployment information through `client.info`.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `get()` | — | `DeploymentInfo` | `info:read` |

`DeploymentInfo` has `version`, `deployment`, `oasis`, `parsers`, `metainfo_packages`,
`codes` (`CodeInfo`), `normalizers`, `plugin_entry_points` (dictionaries, as NOMAD
returns them), `plugin_packages` (`PluginPackageInfo`), `statistics`, `collect_time`,
and `git`. Replies up to 16 MiB are accepted.

## Schemas { #metainfo-operations .api-reference-section }

### MetainfoOperations

Access schema lookups through `client.metainfo`.

| Method | Parameters | Returns | Scope |
| --- | --- | --- | --- |
| `get_package(definition_id)` | The 40-character hexadecimal ID of a section definition. | `PackageDefinitionResponse` | `metainfo:read` |
| `get_schema(schema_id, *, format="jsonschema", unit_value=False, section_subtypes=False, property_subtypes=False)` | A full class name, optionally with `@<definition_id>`. | The JSON Schema as a `dict` (`$id`, `title`, `allOf`, `properties`, `$defs`) | `schemas:read` |

`PackageDefinitionResponse` has `entry_id` and `upload_id` (where the package is defined),
`snapshot_package_id`, `snapshot_section_id`, `snapshot_section_ids`, and `data`, the
package in NOMAD's JSON representation. `DefinitionNotFoundError` is raised when no
stored package contains the definition; `SchemaNotFoundError` when the deployment has no
installed class of that name. Data whose `m_def` names an installed class uses that
exact native class. When the plugin package is unavailable, the SDK preserves an
explicit mapping; `get_schema()` remains available for metadata inspection but never
produces or executes class code. See [Oasis plugins](plugins.md).

## Units { #units-reference .api-reference-section }

Import with `from nomad_python_api import units as u`.

| Member | Description |
| --- | --- |
| `u.eV`, `u.angstrom`, `u.kelvin`, … | Unit objects from the pint registry; combine with `*` and `/` |
| `u.unit(value)` | A unit from a unit object or an expression such as `"eV / angstrom"` |
| `u.Quantity(magnitude, unit)` | A native NOMAD/Pint quantity. `to(unit)` converts; use `magnitude`, `units`, and `dimensionality`; comparisons and arithmetic require compatible units and the same registry |

See [Units and quantities](units.md).

## Untyped data { #untyped .api-reference-section }

A section whose model is not available here is an `UntypedSection` (a `dict`): keys and
`entry.at()` paths work; attribute access raises `ModelNotInstalledError` with the fix;
`section.raw` is a `RawView` with dot access to the stored values (SI, no units);
`section.model` is the class the data names. See
[When a model is not installed](typed-data.md#not-installed).

## Command line { #cli .api-reference-section }

Each command wraps the Python function in parentheses. Network commands take `--url`
(default: Central) and read the token from `NOMAD_PAT` (or `--token-env NAME`).

| Command | Options |
| --- | --- |
| `nomad-api plugins sync` (`Deployment.sync_plugins`) | `--only NAME` (repeatable), `--dry-run`, `--yes`, `--requirements FILE`, `--allow-system`, `--allow-unconfirmed`. Works without `NOMAD_PAT` (anonymous, `AnonymousCredential`): the deployment's `/info` is public; a private Oasis needs the token |
| `nomad-api schema generate` (`SchemaPackage.to_module`) | one of `--definition-id ID`, `--entry ENTRY_ID`, `--project UPLOAD_ID --path FILE`, `--reference REF`; `--output FILE.py` or `--cache` (with `--name NAME`, `--yes`); `--binding-name`, `--stubs`, `--force` |
| `nomad-api schema generate` (`generate_schema_bundle`, local sources) | `--plugin`, `--plugin-path`, `--schema`, `--output`, `--config`, `--root-model`, `--binding-name`, `--stubs`, `--force` |
| `nomad-api schema generate-full-local` (`generate_full_schema_local`) | `--schema`, `--output`, `--config`, `--stubs`, `--force` |

## Exceptions { #data-exceptions .api-reference-section }

Import from `nomad_python_api.exceptions`.

| Exception | Base class | Meaning |
| --- | --- | --- |
| `UploadNotFoundError` | `HttpResponseError` | The upload does not exist or is not visible to you |
| `UploadRequestError` | `HttpResponseError` | NOMAD rejected an upload request for the upload's state (400, 409, 422) |
| `RawFileNotFoundError` | `HttpResponseError` | The upload or the path inside it does not exist |
| `EntryNotFoundError` | `HttpResponseError` | The entry does not exist or is not visible with the chosen owner |
| `EntryRequestError` | `HttpResponseError` | NOMAD rejected an entry query or edit |
| `DatasetNotFoundError` | `HttpResponseError` | The dataset does not exist or is not visible to you |
| `DatasetRequestError` | `HttpResponseError` | NOMAD rejected a dataset request, e.g. deleting a dataset with a DOI |
| `DefinitionNotFoundError` | `HttpResponseError` | No stored schema package contains the section definition |
| `SchemaNotFoundError` | `DefinitionNotFoundError` | The deployment has no installed section definition with that class name |
| `DataWriteOutcomeUnknownError` | `NomadError` | A write may have taken effect; check state before writing again |
| `ProcessingTimeoutError` | `NomadError`, `TimeoutError` | Waiting ran out; `upload_id` and `last` describe the last snapshot |
| `ProcessingFailedError` | `NomadError` | NOMAD could not process a file the SDK wrote; `mainfile`, `entry_id`, and NOMAD's `errors` |
| `SchemaMismatchError` | `NomadError`, `TypeError` | Data does not match the injected schema; `problems` lists each field |
| `SchemaBindingConflictError` | `NomadError`, `TypeError` | `schema=` names another class for the stored schema an entry's data is already read as (or the data has unsaved changes); `entry_id`, `bound`, `requested`, `schema`, `unsaved`, `options` |
| `SchemaNotStoredError` | `NomadError`, `ValueError` | Writing a class NOMAD does not know, or a plugin class the deployment lacks; `name`, `reason`, `options` |
| `PluginNotInstalledError` | `NomadError`, `AttributeError` | `plugins.<name>` (or a class name) for a plugin that is not installed; `plugin`, `fixes` |
| `DataModelMismatchError` | `NomadError`, `TypeError` | The entry's data is not the expected class; `expected`, `actual` |
| `ModelNotInstalledError` | `NomadError`, `AttributeError` | Typed access to data whose model is not available here; `where`, `model`, `attribute`, `fixes` |
| `MissingOptionalDependencyError` | `NomadError`, `ImportError` | An optional package a feature needs is missing; the message names the install command |
| `UntypedDataWarning` | `UserWarning` | Data of a class or archive section not installed locally; kept as a mapping |
| `DeploymentVersionWarning` | `UserWarning` | The deployment runs another release of NOMAD or of a plugin you write with |

The [shared SDK errors](../identity/api.md#exceptions), such as `ScopeNotAllowedError`,
`AuthorizationError`, and `TransportError`, also apply.
