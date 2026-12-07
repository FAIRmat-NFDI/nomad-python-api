# Data layer architecture

The data layer gives scientists a resource-oriented API without creating a second
NOMAD type system. Transport and caching belong to the SDK; Metainfo behavior belongs
to the packages maintained by NOMAD and each Oasis.

## Dependency boundary

The base distribution depends only on HTTPX and Pydantic. Data support is optional:

```bash
pip install "nomad-python-api[data]"
```

The `data` extra pins `nomad-lab` and the Central schema packages supported by this
release. `NomadClient.data` imports them lazily and raises
`MissingOptionalDependencyError` with the install command when absent.

```mermaid
flowchart TB
    Client[NomadClient] --> Resources[Data / Project / Entry / EntryQuery]
    Resources --> Ops[REST operation groups]
    Resources --> Archive[ArchiveRoot]
    Resources --> Navigation[SectionContext / universal resolve]
    Archive --> Native[EntryArchive and MSection from nomad-lab]
    Navigation --> Native
    Resources --> TypeGate[Entry data/archive model binding]
    TypeGate --> Native
    Native --> Core[Core NOMAD definitions]
    Native --> Plugin[Installed schema-plugin classes]
    Native --> Mapping[Explicit mapping fallback]
```

| Layer | Owns | Must not own |
| --- | --- | --- |
| REST operations | Route, scope, request, bounded response | Domain cache |
| Resource objects | Identity map, lazy reads, chaining | HTTP wire objects |
| `ArchiveRoot` | Branch fetch/cache, SDK reference context | Metainfo definitions |
| `nomad-lab` | Deserialization, units, references, inheritance | SDK network policy |
| Oasis plugin | Custom classes and normalizers | SDK credentials |
| Optional stub generator | Static declarations for explicitly imported classes | Runtime models or server code loading |
| Local schema bundle tool | Exact plugin imports and trusted local Metainfo files | Remote code discovery or implicit schema merging |
| Model bindings | Static narrowing plus native identity validation | Copies, coercion, or synthetic plugin inheritance |
| Navigation façade | Paths, containment, locators, reverse queries, and typed resolution | Monkey-patching or replacing native sections |

## Native model contract

`entry.archive.native` is a real `nomad.datamodel.EntryArchive`. Descendants are real
`MSection` subclasses selected by NOMAD's definitions. Callers import those classes
directly from `nomad.*`, `runschema.*`, `simulationworkflowschema.*`,
`nomad_simulations.*`, or their institute's plugin package. The SDK provides no
parallel model namespace.

| Boundary | Owner |
| --- | --- |
| Metainfo definitions, inheritance, validation, references, units | NOMAD core or the schema-plugin distribution |
| Authentication, REST contracts, paging, resource identity, branch cache, streaming | `nomad-python-api` |
| Oasis-specific types and normalizers | The explicitly installed Oasis plugin |

Internally, dynamic `m_def` lookup reads NOMAD's registered `Package` definitions.
Known Central packages are initialized through their own entry points. The lookup
never turns a server-provided module name into a Python import; a compatible Oasis
plugin becomes eligible only after local installation and import.

Installed plugin packages are imported normally. When an archive names an unavailable
deployment plugin, the SDK preserves its wire mapping. It never constructs a
look-alike class from JSON Schema and never executes source received from a server.

`Entry.data_as_model(ModelClass)` is a typed identity gate above that behavior. It does
not deserialize again: it loads the normal `data` branch, returns the same object
when it is an instance of `ModelClass`, and otherwise reports the expected and
actual definition. The separate stub generator inspects only classes explicitly
imported in the local environment and writes bounded `.pyi` files outside installed
packages. Runtime behavior remains owned by NOMAD and the plugin.

`DataModelBinding[T]` packages that gate as a dependency-injection value. A generated
binding matches a deployment-created class by qualified definition plus a stable
field-shape fingerprint; direct class arguments retain strict `isinstance` identity.

## Foundation and injected schemas { #foundation }

The SDK depends only on the metamodel and the archive root; every other model is
injected or installed by the user.

| Layer | In the SDK's code |
| --- | --- |
| Metamodel (`MSection`, `Quantity`, `SubSection`, `Reference`) | Everything generic: navigation, `A` paths, `find(type=)`, `show_path`, validation |
| Archive root (`EntryArchive` slots) | `data/_archive.py::archive_slots()` reads the slots of the *installed* model at call time |
| NOMAD concepts, Central plugins | Never assumed: `run` is an explicit property that raises when `runschema` is absent; `_metainfo._initialize_supported_packages` loads Central plugins only if installed |
| User models | Injected (`schema=`), installed plugins, or project schema files |

Packaging: `[core]` = nomad-lab only; `[data]` = `[core]` + Central's three schema
plugins (pinned). A subprocess test (`tests/unit/test_schema_injection.py`) hides the
plugins and their entry points and checks that the SDK imports none of them.

**Slots.** Explicit properties (`data`, `results`, `workflow2`, `measurement`,
`tabular_tree`, `definitions`, `run`) and `Entry.__getattr__` share `Entry._slot`:
names are checked against `archive_slots()`; `_`-names never load; a property's
"absent" `AttributeError` passes through `__getattr__` unchanged; Entry's own members
win collisions (warned once, `metadata` excepted by design). `prefetch("*")` uses the
live slot list. A slot the server returns but the local model lacks is kept in
`ArchiveRoot._raw` with an `UntypedDataWarning` (nomad-lab would drop it silently). Top-level `m_`/`a_` keys
(`m_ref_archives`, NOMAD's cache of referenced archives; annotations) are NOMAD's bookkeeping, as in
nomad-lab's own `m_update_from_dict`: skipped without a warning and not reported by `in`.

**Injection.** `Entry.get(..., schema=)` checks `data` through `data_as_model`;
`Entry[T]` is a static parameter only (identity map unchanged). Other slots use
`entry.section(...)`/`sections(...)`. `A.of(cls)` makes archive paths below `data`
strict.

**Writes** (`data/_schemas.py::create_entry`, `save_entry_changes`):
1. resolve `schema` (class, binding, `SchemaPackage` → stored class, `"embed"`);
2. validate (`data/_validate.py`): dict values (unknown keys, strict kinds via
   `standard_type()`, units, subsections recursively), instance attributes not in the
   definition, `EntryData` base for `data`; local vs stored class field by field
   (`_field_differences`, module-name independent);
3. serialize with `_data_values`: attached to a temporary `EntryArchive` so internal
   references get `/data/...`, and references into other connected entries rewritten
   as `../upload/archive/<entry_id>#<path>` (nomad-lab would write `/data`);
4. `m_def`: schema-file reference (`SchemaRegistry.reference_for`), `#/definitions/...`
   for `"embed"`, or the importable class name; script-only classes raise;
5. upload as JSON or YAML (`ArchiveFormat`, bare names get the suffix);
6. `check_processed`: entry `process_status`/`processing_errors` → `ProcessingFailedError`.

nomad-lab converts values on attribute assignment and drops unknown constructor
arguments before the SDK sees them; type strictness therefore applies to dict input,
and instance checks cover unknown attributes.

**References** load only the slot they point into: `SdkContext.load_archive` returns a
`_LazyArchive` whose `m_resolve` delegates to `ArchiveRoot.m_resolve` (first path
segment only); `cache_archive` maps the target's real archive object to its URL so
writing references back still works. Loading `data` also requests `definitions` (same
request) so files with embedded definitions resolve.

**Schemas from anywhere.** `client.data.schema_package(source)` (`data/_packages.py`) turns
any starting point into one `SchemaPackage`. Facts it relies on, checked on Central: data
typed by a schema file stores `m_def: ../upload/raw/<file>#/definitions/section_definitions/<i>`;
NOMAD indexes such classes in `section_defs` as `entry_id:<schema entry>.<Section>` with a
`definition_id`. `/metainfo/{definition_id}` serves the package NOMAD stored when it processed
the schema file (149 of 150 sampled IDs on Central; packages it never stored give 404), so a
definition ID is resolved there first, else through `section_defs.definition_id` (search) → the
schema entry. Classes nomad-lab
builds while reading data live in the schema entry's loaded archive; `reference_for` derives
their file and fragment from the definition's own path (`_loaded_reference`).
`of_type` uses `section_defs.definition_qualified_name` (or a pinned `definition_id`), never the
short `entry_type` alone. Schema files nomad-lab cannot load (older versions) are recorded in
`SchemaRegistry.failures`, and their data stays untyped with that reason.

**Generated modules** (`SchemaPackage.to_module`, `schema_tools.generate_schema_bundle(
schema_documents=, origins=)`) embed the definitions and call `register_schema_origin`
(`data/_origins.py`, a weak registry; upstream classes are never touched). `schema=<Class>`
then resolves the stored package (`_schemas._schema_class`), and reads compare fields with the
class built from the file (`_entry._matches_origin`). `--cache` writes `nomad_schemas.<name>` to
`schema_tools.schema_cache_dir()`; `enable_schema_cache(permanent=True)` adds a `.pth`.

**Untyped data** (`data/_untyped.py`): `ArchiveRoot` wraps stored values of unavailable
models in `UntypedSection(dict)`; attribute access raises `ModelNotInstalledError`
(`AttributeError` subclass) with a fix chosen by the model's kind (plugin, unreadable or
unloadable schema file, pinned definition, unknown root slot); `.raw` gives dot access to raw
values.

**Plugin sync** (`data/_compat.sync_plugins`, `Deployment.sync_plugins`, `nomad-api plugins
sync`): requirements from the installed distribution, a known Central mapping, the repository
in `/info`, or the plugin name (unconfirmed); installs with pip or `uv pip --python`, refuses a
non-virtual environment unless allowed, never without `yes`. The CLI only parses, asks, and
prints; tokens come from the environment.

Writes refuse to replace an existing file unless `replace_existing=True` (`_refuse_existing`).

**One `schema=`** (`data/_schema_arg.py`): `for_create` (writes) and `check_read` (reads) turn
every accepted value into a class (+ package): classes, origins (`_origins.origin_for`: per-client
origins recorded by `schemas.create`, then generated-module origins of the same deployment),
packages, entries, definition IDs (`section_defs` search, else `/metainfo`), qualified names,
references, dotted names, `PluginScope`, bindings, `"embed"`. Reads of a plain local class compare
fields with the stored class (`_matches_fields`). Before writing a plugin class, its own fields are
compared with `/schemas/<class>` (`compare_with_deployment` → `SchemaCheck` with status `MATCH`/`MISMATCH`/`UNKNOWN`; an unreadable
`/schemas` — HTTP error or transport failure — is `UNKNOWN` with a reason, never an empty match;
`check_deployment=False` skips): names,
and per quantity `nomad_type` (= `quantity.type.standard_type()`, as NOMAD writes it), the unit
(pint equality; on the innermost value, or under `re` for complex numbers), and the shape (one
`array` level per dimension, fixed sizes as `minItems == maxItems`). Inner sections are skipped
(`/schemas` cannot resolve them by name). Checked on Central 2.0.1: 452 classes of the `[data]`
plugins match. `SchemaPackage.section_name` matches each stored section's `definition_id`
(`/metainfo` stores packages `with_def_id`); `snapshot_section_ids` is in file order by
construction (`PackageDefinition.create_new`), confirmed on 125 multi-section packages.
`check_schema` reuses the same comparisons and never raises for a mismatch.

**Namespaces** (`data/_namespaces.py`): `Plugins`/`PluginScope` import installed plugins by module
name; `CustomSchemas` imports the cache's `nomad_schemas/*.py` (once per file and mtime, also when
imported normally), filters by the client's endpoint, and resolves short name → module →
`entry_id:` key → definition ID, raising `LookupError` with the exact keys when ambiguous.
`Entry.data` warns once per client when a cached class differs from the stored one
(`warn_if_stale`; only when the cache folder exists). `check_processed` drops a rewritten file's
loaded archive.

**Stored classes** (`data/_schemas.py`): `_record_origins` records every class passed to
`schemas.create` except nomad-lab's and NOMAD plugins' (`_upstream`: importable and the root is
`nomad` or a `nomad.plugin` entry point), so a lab package importable only locally writes data that
refers to the stored file. `definitions_document` renumbers nomad-lab's `/section_definitions/<i>`
references (module-wide indices) to the file's order and refuses classes used but not passed;
`_data_values` drops a nested `m_def` that equals the declared subsection class and writes the
stored reference otherwise (`_nested_m_def`, decided by the schema registry, not by the name).
`_as_stored` writes an instance as is when its fingerprint equals the stored class's and every
nested class is declared, upstream, or has an origin.

**Cost of local classes** (`data/_namespaces.py`, `_identity.py`, `_archive.py`): each client keeps an
index of cached classes by `(project, schema file)` (`_cached_index`), rebuilt when this process writes
a module (`cache_changed()`, called by `to_module(cache=True)`) or when the folder's files change
(looked at most every 2 s, so a module generated in another process is picked up within that time).
Fingerprints are kept per class until its definition changes (`m_mod_count`); whether a top-level
module is installed and which modules are NOMAD plugins are looked up once per process; the schema
entry is remembered with the loaded schema file. `_marked` copies only the dicts on the path to a
section it marks and never walks value arrays.

Benchmarks (`tests/snippets/data/bench_schema_scale.py`, not in the default run:
`python -m pytest tests/snippets/data/bench_schema_scale.py -q -s -p no:cacheprovider`) read against
the in-process fake, so they show the SDK's own cost. On a Windows laptop: 1,000 entries read as a
cached class 4.2 ms each cold (before the index: 23.6 ms), 6.9 ms with 100 other cached modules (38.3 ms;
includes importing them once), the same as reading with no local classes (≈5 ms); a 20k-layer,
200k-value entry deserializes in ≈7 s with or without a local class (that time is nomad-lab's) and
26 MiB peak (31 MiB before, from copying); 8 threads give no speed-up against the in-process fake
(the GIL; against a real server they overlap network time); after `refresh()` of 1,000 entries
7 MiB stay: the `Entry` objects and their metadata (re-read by `refresh()`), not the archives.

**Checked against Central (write → read → restart → edit → save).** What the in-process fake did
not show, and the fake now reproduces:
- processing rewrites a data file's `m_def` to `../upload/<id>/raw/<file>#...` and adds `m_def_id`;
  `CUSTOM_REF` follows nomad-lab's `parse_path` grammar (`/uploads?/<id or nothing>/raw/`), and the
  context's class decisions are forgotten on `refresh()` (`m_def_id` makes nomad-lab ask for every
  section, also before a module is cached);
- right after processing, `rawdir` can answer 404 for the new file for 20 s or more;
  `check_processed` looks again for about 60 s (`_SETTLE_DELAYS`), only after NOMAD reported success;
- `Package.m_from_dict` leaves base sections and subsections as proxies, and `section_cls` on a
  proxy builds a new class: nested data was not the module's class, subclasses were not subclasses,
  and nomad-lab warned "is not derived from its definition". `resolve_definition_proxies`
  (`data/_metainfo.py`) runs for generated modules, the schema registry, and schema archives the
  context loads;
- `save_changes` serialized nested classes with `stable_references` as `<file>.Class@<local id>`,
  which NOMAD cannot resolve; nested `m_def`s are written as for new data (`_write_nested_m_defs`).

`NomadClient.data` is created under a lock: two threads touching a fresh client could each make a
`Data`, i.e. two identity maps (the `test_identity_threads` flake).

**Local classes at runtime** (`data/_archive.py`, `local_class_for`): nomad-lab's `from_dict` asks
`Context.fetch_section(m_def, m_def_id)` before resolving a reference, but only when a section
carries `m_def_id`. When local classes exist (per-client origins or a cache folder), `_store` marks
each `data` section whose `m_def` is a schema-file reference with `m_def_id` (an `m_` key, ignored
by deserialization; the raw response is not changed), and `SdkContext.fetch_section` returns the
one local class bound to the client's endpoint (classes without one only via `schema=`), from the
same project, file, schema entry and section, whose definition fingerprint (`data/_identity.py`)
equals the stored section's. NOMAD's `definition_id` cannot be used: it hashes the package path, and
schema files carry no IDs (checked on Central: recomputed `3a82…` vs deployed `86f6…`); the fingerprint
hashes the same content without the path. Field comparison (`_field_differences`, visited sections
tracked by definition identity) stays for messages; `structure_differences` names what else differs.
Several
candidates → the class passed as `schema=` (`Entry._read_as`: unchanged data read without a choice
is read again; data bound with an earlier `schema=` to another class, or with unsaved changes, raises
`SchemaBindingConflictError` instead of silently detaching it; `data_as_model` runs choice, check,
re-read and type check under the archive's load lock, and the archive itself is created once under
the client lock, so of two threads binding one entry to two classes exactly one wins); otherwise `None`, and nomad-lab resolves `m_def` as before. `SchemaRegistry.reference_for`
falls back to the class's origin, so saving and the read checks find the stored file.

Workflow graphs stay as they are; generic graph walking is planned for the separate
`nomad-workflow-api` library, which builds on these public fundamentals: `Entry`
slots, `client.data.resolve`/`context`/locators, slot-only reference loading, and
`show_path`.

## Loading state

Connected archives cache only complete top-level branches. This preserves native
semantics: `None` means absent, not “the SDK has not loaded that field”.

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> BranchCached: m_load("run")
    BranchCached --> BranchCached: repeated access
    Empty --> Complete: m_load("*")
    BranchCached --> Complete: m_load("*")
    Empty --> Projection: project(A.run.calculation.energy)
    Projection --> [*]: detached EntryArchive
```

`EntryQuery.prefetch` also accepts complete top-level branches. Narrow selections use
`ArchiveRoot.project`, which returns a detached native archive and never mutates the
connected cache.

## Reference resolution

`SdkContext` extends NOMAD's `Context` and routes same-deployment archive references
through the SDK identity map. It reuses cached targets, preserves credential and
endpoint binding, and rejects other deployments. Raw-file schema references resolve
through the owning project and processed entry.

SDK conveniences that need network access remain on resources or operation groups:

- relationship search is `entry.referenced_by(path=...)`, not an injected method on `MSection`;
- structure conversion is `client.entries.get_system/download_system`, not `System.download`;
- workflow traversal is `entry.workflow_graph`, over native workflow tasks.

The public navigation façade adds context without creating a second data model:

```mermaid
flowchart LR
    Section[Native MSection] -->|data.context| Context[SectionContext]
    Context --> Parent[parent / children]
    Context --> Identity[path / locator / portable reference]
    Context --> Reverse[referenced_by query]
    Proxy[Native MProxy or ReferenceTo T] -->|data.resolve| Target[Native target T]
    Link[Workflow LinkView T] -->|target or data.resolve| Target
    Target --> Cache[Entry identity map and archive branch cache]
```

`SectionContext` is deliberately external: upstream classes remain unmodified and
`context.value is section`. Context construction, containment traversal, paths, and
locators perform no I/O. Forward resolution may load a target archive. A workflow
`LinkView` caches its first successful target, while archive reuse remains governed
by the entry identity map and connected branch cache. Reverse lookup only builds an
`EntryQuery`; consuming the query performs the server-side search.

Generated local stubs express section-valued quantities as `ReferenceTo[T]`. This is
static information only; the runtime value is still NOMAD's native `MProxy`, and its
authenticated resolution is still owned by `SdkContext`.

## Central and Oasis compatibility

| Case | Representation | Developer action |
| --- | --- | --- |
| Core Central archive | Native `nomad-lab` class | Keep `[data]` pin compatible |
| Central simulation schemas | Native pinned plugin class | Upgrade with the SDK release |
| Oasis plugin installed locally | Native Oasis class | Install the deployment-matching wheel |
| Oasis plugin absent | Mapping, plus one `UntypedDataWarning` per class | Use raw fields or install the wheel |
| Stored custom schema | Native `Package`/definition class when resolvable | Keep its schema entry accessible |

`deployment.compatibility()` (`data/_compat.py`) compares `/info` (NOMAD version, plugin
packages) with the installed distributions by major.minor release line. Reading data
warns once per client (`DeploymentVersionWarning`) when an already read `/info` reports
another release line; neither warning sends a request.

Oasis developers should publish a versioned plugin wheel with the deployment and test
it against this SDK. Forking the SDK is reserved for REST-contract changes; schema
extensions alone belong in the plugin.

## Pipeline and transfers { #pipeline-transfers }

All data operations share the authenticated request pipeline and its pool, timeout,
redirect, retry, response-size, and streaming controls.

## Performance and reliability

- One client identity map avoids duplicate `Project` and `Entry` wrappers.
- Complete branches are fetched once per connected entry.
- Page prefetch batches archive reads.
- Narrow detached projections reduce bandwidth for HPC analysis.
- Response-size, phase-timeout, and overall-deadline controls stay in the pipeline.
- Large raw/archive downloads stream to atomic temporary files.
- No persistent cache stores credentials or private archive payloads.
- In-memory caches never expire on their own; `client.data.refresh()` forgets the
  deployment and schema caches, and each object has `refresh()`.

Request counts are fixed by `tests/unit/test_request_counts.py`:

| Pattern | Requests |
| --- | --- |
| `project.entries.prefetch("run", page_size=20)` over 45 entries, then reading every entry's `run` | 3 |
| `entry.run[0]`, then `.calculation[0]`, then `.program` | 1 |
| `Deployment` members and `describe()` | 1 (`/info`) |
| `schema.json_schema()` twice, then `definition_id` | 1 |

`tools/live/check_science_paths.py` measures time and requests for one public VASP
entry on a real deployment (read-only, not in CI). On NOMAD Central 2.0.1 (2 December
2026, entry `wCi9PHPpdVboKDh0uEWzRVOvdF_a`, 45 atoms):

| Step | Requests | Time |
| --- | --- | --- |
| `run[0].system[0]` (loads the whole `run` branch) | 1 | 3.0 s |
| `run[0].calculation[-1].energy.total` afterwards | 0 | < 0.01 s |
| `results.material` | 1 | 0.2–1.8 s |
| `workflow2` | 1 | 0.1–0.7 s |
| Structure as CIF (`/systems`) | 1 | 0.5 s |
| `deployment.compatibility()` | 1 | 1.3 s (about 0.8 s scanning installed distributions) |

Loading a whole branch dominates; for many entries use page prefetch, and for narrow
analysis `entry.archive.project(...)`.

## Security

- Remote archive and schema documents are data, never executable source.
- Plugin execution requires explicit local installation/import.
- CLI plugin modules and paths are explicit trusted local inputs; no working-directory scan occurs.
- Duplicate qualified definitions or export names fail instead of using precedence.
- References remain bound to the client's complete API endpoint.
- Cross-deployment resolution is explicit and uses another client.
- Unknown fields do not mutate native classes.
- Parser patterns from `/info` are compiled once; contents are matched only against the
  first 12,000 bytes, as NOMAD does. An invalid pattern never matches.
- Constructors go through `Data._intern` under one lock, so threads share one object per ID.
- Live-run reports (`LIVE_*.md`) are git-ignored: they contain account identifiers.

## Verification

The unit suite asserts exact upstream class identity, native package round-trips,
reference caching, branch/projection behavior, and mapping fallback. Documentation
snippets execute against the stateful fake deployment. `data/_objects.py` was split
into `_data.py` (`Data`, identity map, `_Bound`), `_project.py` and `_entry.py`. Packaging verification must
cover both a base-only environment and an environment with `[data]` installed.
