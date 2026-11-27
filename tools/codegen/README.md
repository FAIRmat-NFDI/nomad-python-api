# Typed models: code generation

The SDK's typed archive classes (`src/nomad_python_api/models/_generated/`) are generated from
NOMAD's own definitions in two steps:

```text
NOMAD wheels ──export_metainfo.py──▶ snapshot/metainfo-<version>.json.gz ──generate.py──▶ models/_generated/*.py
 (separate venv)                       (committed, ~150 KB)                  (SDK venv)       (committed)
```

1. **Export** (once per NOMAD release, needs NOMAD): imports every `nomad.datamodel` module and the
   schema plugins pinned in `requirements.txt`, and records every section definition: base
   sections, own quantities (type, unit, shape, allowed values, description), subsections, and
   the names archives use in `m_def`.
2. **Generate** (no NOMAD needed): writes one module per package group and `_index.py`, which maps
   every `m_def` name to its class. The output is deterministic.

## Regenerate for a new NOMAD release

```powershell
uv venv --python 3.12 .codegen-venv
uv pip install --python .codegen-venv\Scripts\python.exe -r tools/codegen/requirements.txt
.codegen-venv\Scripts\python.exe -I tools/codegen/export_metainfo.py tools/codegen/snapshot/metainfo-<version>.json.gz
uv run --no-sync python tools/codegen/generate.py tools/codegen/snapshot/metainfo-<version>.json.gz
```

Update the pins in `requirements.txt` first, remove the old snapshot, and review the diff of the
generated code. `tests/unit/test_codegen.py` fails when the committed code does not match the
snapshot, so the regular test run catches stale or hand-edited generated files.

## Current inputs

| Distribution | Version | Provides |
| --- | --- | --- |
| `nomad-lab` | 2.0.1 | `nomad.datamodel` (EntryArchive, results, basesections v1/v2, ELN, workflow, legacy simulation) |
| `nomad-schema-plugin-run` | 1.0.5 | `runschema` |
| `nomad-schema-plugin-simulation-workflow` | 1.0.12 | `simulationworkflowschema` |
| `nomad-simulations` | 0.10.0 | `nomad_simulations` |
