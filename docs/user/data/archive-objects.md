# Navigate native archive objects

The SDK's `Entry` is a network-aware resource object. Values below its archive are
native NOMAD `MSection`, `MSubSectionList`, `MProxy`, and Pint objects.

## Read { #read }

```python
--8<-- "tests/snippets/data/test_archive_objects.py:objects_chain"
```

## Native paths and definitions

Use `section.m_path()` for its archive path, `section.m_def` for its canonical
definition, and `section.m_to_dict(with_meta=False)` for a plain representation.

| Native value | Useful members |
| --- | --- |
| `MSection` | `m_def`, `m_path()`, `m_to_dict()` |
| Repeating subsection | indexing, slicing, iteration |
| Pint quantity | `units`, `magnitude`, `to(...)` |
| `MProxy` reference | `m_proxy_value`, `m_proxy_resolve()` |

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
