# Simulation data

Simulation archives use Central's `runschema`, `simulationworkflowschema`, and
`nomad_simulations` plugins, installed by `pip install "nomad-python-api[data]"`.
With `[core]` only, `entry.run` raises `AttributeError` explaining that install, and
`workflow2` holds NOMAD's base `Workflow`. An Oasis can extend these classes
(`Run2(Run)`, `Calc2(Calculation)`); see [Extending a Central plugin](typed-data.md#subclasses).

```python
--8<-- "tests/snippets/data/test_simulation.py:simulation_read"
```

Use `client.data.resolve(calculation.system_ref)` to follow the calculation's exact
system and explicit Pint conversions for physical quantities. This avoids assuming
that the last system belongs to the last calculation.

## Structure files { #structure-file }

File conversion is an SDK operation because it calls NOMAD's `/systems` endpoint;
it is not injected as a method on `runschema.system.System`.

```python
--8<-- "tests/snippets/data/test_simulation.py:simulation_download"
```

| Parameter | Values |
| --- | --- |
| `format` | `StructureFormat.CIF`, `XYZ`, `PDB` |
| `wrap_mode` | `ORIGINAL`, `WRAP`, `UNWRAP` |
| `destination` | Optional local path; omitted returns bytes |

For batch analysis, prefetch complete `run`/`results` branches per page or use a
detached projection for only the required energies and structures.
# Simulation

## Project calculations

Use the project collection when you need every native computational calculation.
It loads `run` one entry page at a time and yields native NOMAD calculation objects;
it does not build a duplicate SDK calculation model.

```python
for calculation in project.calculations:
    node = client.data.context(calculation)
    print(node.path, node.model_name)
```

Detailed computational methods are available through the matching lazy collection:

```python
for method in project.methods:
    node = client.data.context(method)
    print(node.path, node.model_name)
```

`run.method` is the detailed parser-produced method. It is distinct from the
normalized `entry.results.method` summary; the SDK does not claim that they are the
same native object.

For normalized, code-independent summaries, iterate `project.results`:

```python
for results in project.results:
    node = client.data.context(results)
    print(node.path, node.model_name)
```

This collection skips entries without a populated `results` branch and does not load
the detailed `run` branch.

For a single entry, direct navigation is more selective:

```python
calculation = entry.run[0].calculation[-1]
```
