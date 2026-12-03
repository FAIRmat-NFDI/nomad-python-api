# Navigate relationships and references

## Summary

NOMAD archives are containment trees connected by typed references. The SDK keeps
NOMAD's native objects but provides friendly operations for scientists who do not
need to learn `m_path`, `m_parent`, `MProxy`, or Metainfo contexts.

```text
Entry
├── contained data: run → calculation → energy
├── references: calculation → system
├── workflow links: task input/output → target section
└── cross-entry references: one archive → another archive
```

Use these as the default interface:

| Goal | Scientist-facing API |
| --- | --- |
| Read contained data | Normal attributes and indices |
| Resolve a native reference | `client.data.resolve(reference)` |
| Resolve a workflow link | `link.target` or `client.data.resolve(link)` |
| Explain where an object came from | `client.data.context(section)` |
| Go to a containing section | `context.parent` |
| List direct contained sections | `context.children` |
| Make a portable reference | `context.reference` |
| Restore a portable reference | `client.data.resolve(text)` |
| Find entries pointing to a section | `context.referenced_by()` |
| Read an exact known path | `entry.at("#/path")` |

!!! info "Network behavior"

    Creating a context, reading its path, parent, definition, entry, or children
    does not perform a request. Resolving a reference may load its target archive.
    `referenced_by()` constructs a query; iterating or counting it calls NOMAD.
    Repeated reads reuse the client's entry identity map and archive caches.

## Prerequisites

Install the data support and create a client as shown in
[Getting started](getting-started.md). Examples use readable fixture labels such as
`E_relax`; real NOMAD entry and upload IDs are generated strings.

```python
import os

from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(os.environ["NOMAD_PAT"])

with NomadClient(credential=credential) as client:
    entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
```

For an Oasis, pass its complete API v1 endpoint to the credential and install/import
the matching plugin package before reading plugin-specific entries.

## Examples { #examples }

The examples are grouped by the relationship being traversed. Each snippet is
executable in CI and uses readable fixture labels; real NOMAD IDs are generated.

### Containment: values inside an archive { #containment-examples }

#### Follow contained data

Containment is ordinary OO navigation. No resolver is involved:

```python
entry = client.data.entry("ENTRY_ID_FROM_NOMAD")

run = entry.run[0]
calculation = run.calculation[-1]
energy = calculation.energy.total.value

print(run.program.name)
print(energy)
```

Each contained native section has one parent and a stable path inside its archive.

#### Explain an object with `context()`

Use `context()` when a notebook has reached an object and the scientist wants to
know where it lives, what model defines it, or how to move around it:

```python
--8<-- "tests/snippets/data/test_explore.py:section_context"
```

Expected shape:

```text
/run/0/calculation/1
runschema.calculation.Calculation
VASP
E_relax
UP1
['Energy', 'Forces', ...]
```

`node.value` and `node.native` are the original object:

```python
node = client.data.context(calculation)

assert node.value is calculation
assert node.native is calculation
```

The context is an external façade. It does not copy the section or add methods to
NOMAD's upstream classes.

#### Move upward and downward

```python
calculation_node = client.data.context(calculation)

run_node = calculation_node.parent
assert run_node is not None

run = run_node.value
systems = run.system
methods = run.method

for child in calculation_node.children:
    print(child.model_name, child.path)
```

`children` includes populated direct subsections only. It does not resolve reference
quantities, so merely inspecting a node cannot unexpectedly fetch another entry.

### Forward references: one section points to another { #forward-reference-examples }

#### Resolve simulation references

A calculation commonly points to the exact system and method it used. The friendly
resolver hides native proxy mechanics:

```python
--8<-- "tests/snippets/data/test_explore.py:unified_resolve"
```

This is preferable to guessing that `system[-1]` belongs to `calculation[-1]`.

```text
Calculation
├── system_ref ─────► exact System
└── method_ref ─────► exact Method
```

When a plugin or generated stub declares a reference as `ReferenceTo[Sample]`, the
generic resolver returns `Sample` to static type checkers. Unknown target types remain
native sections at runtime but cannot offer exact editor completion.

#### Resolve a custom-schema reference

The same API applies to ELN and Oasis models:

```python
from institute_plugin.schema import Measurement
from nomad_python_api.data import Entry

measurement = Entry.get(entry_id, client=client, schema=Measurement).data

if measurement.sample is not None:
    sample = client.data.resolve(measurement.sample)
    print(sample.name)
    print(sample.lab_id)
```

A reference into another entry loads only the section it points into: following
`measurement.sample` to `../upload/archive/<id>#/data` reads that entry's `data`, not
its whole archive. The same holds for references into a plugin's own top-level section
([pure-metamodel models](typed-data.md#metamodel)).

#### Show where a section sits

`show_path(section)` prints the entry, each step's path and class, and the section's
references as stored; `resolve=True` follows each once. It needs only the section's
definition, so it works for any model:

```python
--8<-- "tests/snippets/data/fixtures/oasis_plugins/wk_demo.py:wk_show_path"
```

```text
entry E_wk (project UPW)
/WKlogic  WKlogic  (wk_lab.schema.WKlogic)
  /WKlogic/chains/0  Chain  (wk_lab.schema.Chain)
    target -> ../upload/archive/E_wk2#/WKlogic/methods/0  =  Mths at /WKlogic/methods/0
```

`entry.context(section)` is the short form of `client.data.context(section)`.

There is no SDK-specific reference format inside the model. The plugin/custom schema
declares the target; NOMAD Metainfo stores and resolves it; the SDK provides the
authenticated client context.

#### Resolve workflow inputs and outputs

Workflow links are small named objects whose `section` points to a native target.
The SDK exposes both explicit and property styles:

```python
--8<-- "tests/snippets/data/test_explore.py:workflow_target"
```

Equivalent forms:

```python
target1 = input_link.resolve()
target2 = input_link.target
target3 = client.data.resolve(input_link)

assert target1 is target2 is target3
```

The first resolution may load a target entry. The `LinkView` caches the successful
target, and the client's archive cache prevents duplicate target archives.

### Portable identities: notebooks and HPC workers { #portable-examples }

#### Create a portable reference

Use a portable reference when passing an object identity to another function,
notebook cell, process, or job. It contains no token and no archive payload:

```python
--8<-- "tests/snippets/data/test_explore.py:portable_context"
```

Example:

```text
nomad:/uploads/UP1/archive/E_relax#/run/0/system/1
```

The receiving process creates its own authenticated client and resolves the text:

```python
system = worker_client.data.resolve(portable_reference)
```

This makes locators suitable for HPC task messages. Do not send live clients, native
sections, or credentials through a job queue.

#### Serialize a structured locator

Use `SectionLocator` when a structured, validated representation is preferable:

```python
from nomad_python_api.data import SectionLocator

node = client.data.context(system)
serialized = node.locator.model_dump_json()

restored_locator = SectionLocator.model_validate_json(serialized)
restored_system = client.data.resolve(restored_locator)
```

A locator records deployment, upload ID, entry ID, path, and optional definition. A
client rejects a locator belonging to another deployment.

#### Pass several section identities to workers

Use strings or structured locators as job inputs. Each worker creates its own client,
so credentials, connection pools, and live native objects are never serialized:

```python
--8<-- "tests/snippets/data/test_explore.py:hpc_reference_batch"
```

For a process pool, construct `worker_client` inside the process initializer or task.
For threads, a shared client is supported; portable references are still useful when
the work must be checkpointed or resumed.

### Reverse relationships: who points here? { #reverse-reference-examples }

#### Find incoming references

Forward resolution answers “what does this object point to?” Reverse lookup answers
“which entries point to this object?” and therefore uses NOMAD's search index:

```python
--8<-- "tests/snippets/data/test_explore.py:context_reverse"
```

Iterate the query to read the entries:

```python
for related_entry in referring_entries:
    print(related_entry.id, related_entry.mainfile)
```

Use `owner="public"`, `"user"`, or another supported owner filter to control the
search visibility:

```python
public_references = node.referenced_by(owner="public")
```

### Dynamic paths and unavailable plugins { #dynamic-examples }

#### Read a known path directly

Advanced users and deployment-specific scripts sometimes already know the path:

```python
system = entry.at("#/run/0/system/0")
theta_x = entry.at("#/data/instrument/theta_x")
```

`entry.at()` works for native sections and for mappings preserved when an Oasis
plugin is unavailable locally. String paths are dynamic: misspellings are found only
at runtime and cannot provide reliable IDE completion.

#### Unknown Oasis plugin fallback

When a deployment-specific plugin is not installed locally, the SDK never imports a
module named by server data. It preserves the wire mapping:

```python
data = entry.data

if isinstance(data, dict):
    serial = entry.at("#/data/instrument/serial")
    theta_x = entry.at("#/data/instrument/theta_x")
```

Install and import the deployment-matching plugin to recover native class identity,
inheritance, references, units, and IDE typing.

## Edge cases and recovery { #edge-cases }

### Optional or absent references

NOMAD quantities can be unset. Check for `None` before resolving an optional
reference. This is different from a present reference whose target is inaccessible:

```python
reference = calculation.system_ref

if reference is None:
    print("This calculation does not declare a system.")
else:
    system = client.data.resolve(reference)
```

### Inaccessible cross-entry targets

A cross-entry reference can be structurally valid while its target is private,
deleted, or outside the credential's visibility. Resolution raises the SDK's typed
authorization/not-found error. It never silently returns a partial target. In batch
analysis, catch the specific error per reference, record the portable reference, and
continue only if missing data is acceptable to the scientific method.

### Detached native sections

A section created locally with `ModelClass()` has no owning entry, upload, deployment,
or authenticated context. Scientific fields still work, but `context()`, portable
references, reverse lookup, and cross-entry resolution require a section loaded from
an SDK `Entry`. Upload or attach the model before requesting deployment context.

### Stale data after another process writes

Connected branches are cached. If another notebook or NOMAD process changes the
entry, call `entry.refresh()` and read the branch again. The SDK does not poll and
replace native objects behind the notebook's back.

### Very large archives

Do not call `entry.prefetch("*")` merely to navigate one relationship. Read the
required top-level branch, use a narrow archive projection for bulk analysis, and
resolve references only when their targets are needed. This keeps memory, response
size, and shared connection usage bounded.

### Reference from another deployment

A Central locator cannot be resolved by an Oasis client, or vice versa. Create a
client for the locator's deployment and authenticate there. This endpoint binding
prevents a valid token or cached object from crossing its intended trust boundary.

## Advanced: native Metainfo escape hatch

!!! warning "Advanced NOMAD internals"

    Most scientists should use `context()`, `resolve()`, and `entry.at()`. Native
    methods remain available for plugin developers and Metainfo debugging.

```python
--8<-- "tests/snippets/data/test_explore.py:native_escape_hatch"
```

Friendly and native equivalents:

| Friendly SDK | Native Metainfo |
| --- | --- |
| `client.data.context(section).path` | `section.m_path()` |
| `client.data.context(section).parent.value` | `section.m_parent` |
| `client.data.context(section).definition` | `section.m_def` |
| `client.data.resolve(reference)` | `reference.m_proxy_resolve()` |
| `entry.at("#/path")` | `entry.archive.m_resolve("/path")` |

## Failure cases

| Situation | Result |
| --- | --- |
| `context()` receives a scalar, mapping, or detached section | `TypeError` or `ValueError` |
| Locator belongs to another deployment | `ValueError`; create a client for that deployment |
| Target entry is inaccessible | Typed authorization/not-found error from the SDK pipeline |
| Target schema plugin is unavailable | Mapping fallback where possible; no fake native class |
| Reference path is invalid | Native reference/path error with the requested path |
| Reverse lookup lacks visibility | Query returns only entries visible to the credential |

## Choosing the operation

```text
Do you already have the object?
├── Yes
│   ├── Need its origin/path/parent? → client.data.context(object)
│   ├── Need incoming references?   → context.referenced_by()
│   └── Need portable identity?     → context.reference / context.locator
└── No
    ├── Have a native reference?    → client.data.resolve(reference)
    ├── Have a workflow link?       → link.target
    ├── Have a portable reference?  → client.data.resolve(text)
    └── Know an archive path?       → entry.at(path)
```
