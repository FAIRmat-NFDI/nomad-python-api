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
