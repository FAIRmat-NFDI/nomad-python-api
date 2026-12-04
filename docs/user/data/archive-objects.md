# Navigate native archive objects

The SDK's `Entry` is a network-aware resource object. Values below its archive are
native NOMAD `MSection`, `MSubSectionList`, `MProxy`, and Pint objects.

## Read { #read }

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_chain"
```

## Archive slots { #slots }

An entry's archive has fixed top-level **slots**; every step below a slot is defined by
the model in it.

| Slot | Access | Holds |
| --- | --- | --- |
| `data` | `entry.data` | ELN, custom schema, or plugin data (an `EntryData`) |
| `results` | `entry.results` | NOMAD's summary used for search |
| `workflow2` | `entry.workflow2` | A `Workflow` or subclass |
| `run` | `entry.run` | Central's simulation runs (needs `[data]`) |
| `measurement`, `tabular_tree`, `definitions` | `entry.measurement`, … | NOMAD's measurement, tabular, and schema sections |
| any slot a plugin adds | `entry.WKlogic` | Read from the installed model when used |

`entry.section("WKlogic", schema=WKlogic)` returns a slot checked against an injected
class (`entry.sections(...)` for repeating slots such as `run`). A misspelled slot raises
`AttributeError` listing the slots defined here, with a suggestion. If the deployment
returns a slot whose plugin is not installed locally, it is kept as a mapping and an
`UntypedDataWarning` names it; reading it is covered in
[When a model is not installed](typed-data.md#not-installed). See
[Foundation and your models](typed-data.md#slots).

## Resolve an exact archive path { #exact-path }

When a path is known, `entry.at()` is the simple object-oriented entry point. It
accepts either NOMAD's local `#/...` fragment or the SDK's absolute `/...` path and
returns the native section or terminal value. It loads only the path's top-level
branch and reuses the entry cache on later access.

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_at"
```

## Find a section by name { #find-by-name }

When the path is unknown, use `entry.find()` with an explicit top-level branch.
The explicit branch keeps the request cost visible: this example loads and searches
`run`, not the complete archive. Multiple matches are returned because a field such
as `system` can occur in several runs or calculations.

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_find"
```

## Paths, definitions, and containment

Use `node = entry.context(section)` (or `client.data.context(section)`) for its path,
definition, parent, direct children, owning entry/project, and portable identity.
Context creation does not perform a request and `node.value is section`.
`show_path(section)` prints the same as text, with the section's references
([Show where a section sits](navigation.md#show-where-a-section-sits)).

| Value | Scientist-facing operation |
| --- | --- |
| `MSection` | `context.path`, `.definition`, `.parent`, `.children` |
| Repeating subsection | indexing, slicing, iteration |
| Pint quantity | `units`, `magnitude`, `to(...)` |
| Native reference | `client.data.resolve(reference)` |

Use `section.m_to_dict(with_meta=False)` when a plain representation is genuinely
needed. Native `m_*` methods are the [advanced escape hatch](navigation.md#advanced-native-metainfo-escape-hatch).

## Reuse a native object in another operation { #context-locator }

Every connected native section has an SDK context: its deployment, project/upload,
entry, archive path, and definition. The SDK can turn that context into a safe,
serializable `SectionLocator`. This is useful when a worker or another query needs
to refer to a section without manually reconstructing a `#/...` reference.

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_locator"
```

`locator()` and `resolve()` do not contain credentials. Resolving a locator uses the
bound client's deployment and cache. A locator from another deployment is rejected;
bind it explicitly to a client for that deployment instead. The native object is
still the scientific model—`SectionLocator` is only its identity and transport-safe
context.

## References

### Portable references { #portable-references }

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_reference"
```

Reference resolution uses the entry's authenticated SDK context and identity map.
Cross-deployment references are rejected; bind a separate client explicitly.

## Relationships { #relationships }

Searching for entries that reference one native section stays on the SDK `Entry`
rather than injecting methods into upstream NOMAD classes:

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_referenced_by"
```

The same native object can be passed directly to the project-wide data query:

```python
system = entry.run[0].system[0]
referencing_entries = client.data.entries_referencing(system)
```

The SDK derives the owning entry and archive path from the native context and uses
NOMAD's indexed `entry_references` search; it does not scan every archive.

See [Navigate relationships and references](navigation.md) for containment,
workflow links, portable HPC references, Central/Oasis behavior, request costs, and
all friendly/native equivalents.

## Loading behavior { #loading }

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> BranchCached: entry.run / prefetch("run")
    BranchCached --> BranchCached: repeated access
    Unloaded --> DetachedProjection: archive.project(A.run...)
    DetachedProjection --> [*]
```

Unknown Oasis plugin data remains a mapping when its package is not installed. The
SDK does not mutate native classes or create an imitation class to hide that fact.

Call `entry.refresh()` when another process may have changed the archive. This
invalidates the connected native branches; the next property access fetches them
again. Ordinary repeated access remains cached and does not refresh implicitly.
