# Data

The Data API combines authenticated NOMAD operations with lazy resource objects and
NOMAD's own typed Metainfo classes.

```bash
pip install "nomad-python-api[data]"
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
