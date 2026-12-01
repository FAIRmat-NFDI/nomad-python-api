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
    Archive --> Native[EntryArchive and MSection from nomad-lab]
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
`ArchiveModelBinding[T]` optionally carries a data binding and asks `ArchiveRoot` to
load every top-level branch before returning its native `EntryArchive`. Generated
`.pyi` files may refine the archive's `data` attribute for the editor; runtime class
identity remains `nomad.datamodel.EntryArchive`. Binding shorthand delegates back to
the entry, so both call forms share one validation and cache path.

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

## Central and Oasis compatibility

| Case | Representation | Developer action |
| --- | --- | --- |
| Core Central archive | Native `nomad-lab` class | Keep `[data]` pin compatible |
| Central simulation schemas | Native pinned plugin class | Upgrade with the SDK release |
| Oasis plugin installed locally | Native Oasis class | Install the deployment-matching wheel |
| Oasis plugin absent | Mapping | Use raw fields or install the wheel |
| Stored custom schema | Native `Package`/definition class when resolvable | Keep its schema entry accessible |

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

## Security

- Remote archive and schema documents are data, never executable source.
- Plugin execution requires explicit local installation/import.
- CLI plugin modules and paths are explicit trusted local inputs; no working-directory scan occurs.
- Duplicate qualified definitions or export names fail instead of using precedence.
- References remain bound to the client's complete API endpoint.
- Cross-deployment resolution is explicit and uses another client.
- Unknown fields do not mutate native classes.

## Verification

The unit suite asserts exact upstream class identity, native package round-trips,
reference caching, branch/projection behavior, and mapping fallback. Documentation
snippets execute against the stateful fake deployment. Packaging verification must
cover both a base-only environment and an environment with `[data]` installed.
