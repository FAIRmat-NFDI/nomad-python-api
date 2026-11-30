# Schemas and parsers

A parser turns a raw file into an archive. A schema defines the Python/Metainfo
shape of that archive. The SDK transports archives; it does not reproduce parser or
schema implementations.

The packages have separate responsibilities:

| Component | Package owner | SDK role |
| --- | --- | --- |
| Core archive and Metainfo classes | `nomad.*` from `nomad-lab` | Load them through authenticated REST resources |
| Central simulation schemas | `runschema.*`, `simulationworkflowschema.*`, `nomad_simulations.*` | Return their native installed classes |
| Oasis parser and schema classes | The institute's plugin distribution | Return them after that compatible wheel is installed |
| REST orchestration | `nomad_python_api.*` | Simplify requests, paging, selections, caching, files, and failures |

```mermaid
flowchart TB
    raw[Raw scientific file] --> parser[Parser on Central or Oasis]
    parser --> json[Archive JSON with m_def]
    json --> loader[SDK authenticated loader]
    loader --> native{Matching package installed?}
    native -->|yes| section[Native MSection subclass]
    native -->|no| mapping[Explicit mapping]
```

The SDK is the middle layer, not a second schema implementation:

```mermaid
flowchart LR
    scientist[Scientist's typed Python] --> sdk[nomad_python_api resources and operations]
    sdk --> rest[NOMAD REST API on Central or an Oasis]
    rest --> sdk
    sdk --> core[nomad.* native objects]
    sdk --> plugins[Installed schema-plugin objects]
```

## NOMAD Central

Install the data extra. It pins the NOMAD core and the Central simulation schema
packages supported by this SDK release.

```bash
pip install "nomad-python-api[data]"
```

Then import the same classes used by NOMAD:

```python
from nomad.datamodel import EntryArchive
from runschema.calculation import Calculation

entry = client.data.entry("ENTRY_ID").prefetch("run")
assert isinstance(entry.archive.native, EntryArchive)
assert isinstance(entry.run[0].calculation[-1], Calculation)
```

## An Oasis with custom plugins

Ask the Oasis maintainer for its plugin wheel and compatible version, install it in
the same environment, and import it normally:

```bash
pip install "nomad-python-api[data]" your_institute_nomad_plugin
```

```python
from your_institute_nomad_plugin.schema import Measurement

value = client.data.entry("ENTRY_ID").data
assert isinstance(value, Measurement)
```

The filename and package name are institution-defined; `schema.py` is only a common
example, not a requirement.

If the wheel is unavailable, use the returned mapping or raw REST response. This is
intentional: fabricating a Python class from JSON Schema would not reproduce plugin
normalizers, annotations, validation, or behavior.

## Stored custom schemas

Stored YAML/JSON schema packages are deserialized through NOMAD's native `Package`
and `Section` definitions. They are not SDK dataclasses. Advanced users can inspect
`entry.definitions` or `client.metainfo.get_package(definition_id)`.

## Security boundary

The SDK may read archive JSON and schema metadata. It never imports source code from
an endpoint. Only packages explicitly installed or imported by the user execute in
the local Python process.
