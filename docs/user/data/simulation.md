# Simulation data

Simulation archives use the native `runschema`, `simulationworkflowschema`, and
`nomad_simulations` classes installed by the `data` extra.

```python
--8<-- "tests/snippets/data/test_simulation.py:simulation_read"
```

Use native references (`m_proxy_resolve`) to follow the calculation's system and
explicit Pint conversions for physical quantities.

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
    print(calculation.m_path(), calculation.m_def.qualified_name())
```

Detailed computational methods are available through the matching lazy collection:

```python
for method in project.methods:
    print(method.m_path(), method.m_def.qualified_name())
```

`run.method` is the detailed parser-produced method. It is distinct from the
normalized `entry.results.method` summary; the SDK does not claim that they are the
same native object.

For normalized, code-independent summaries, iterate `project.results`:

```python
for results in project.results:
    print(results.m_path(), results.m_def.qualified_name())
```

This collection skips entries without a populated `results` branch and does not load
the detailed `run` branch.

For a single entry, direct navigation is more selective:

```python
calculation = entry.run[0].calculation[-1]
```
