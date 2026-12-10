# Schemas, parsers, and Python imports

A **parser** turns a raw file into an archive; a **schema** defines the shape of that
archive. Both run on the NOMAD server. The SDK transports archives and, with a schema
installed locally, gives you its real Python classes. It never reproduces a parser or a
schema of its own. For the concepts behind this, start with
[Foundation and your models](typed-data.md).

## Terms { #terms }

| Term | What it is | Where it runs | Do you install it locally? |
| --- | --- | --- | --- |
| **Plugin** | A Python distribution installed on a deployment; adds schema packages, parsers, normalizers, apps, or NORTH tools | Server | Only if it provides schema packages you read |
| **Schema package** | A set of section definitions (classes) | Server, and your machine for typed data | Yes, for typed data |
| **Project schema file** | A schema package as a `*.archive.yaml`/`*.archive.json` file with `definitions:` in one project | Server (read by the SDK at runtime) | No — the SDK reads it from the project |
| **Parser** | Turns raw files (e.g. `vasprun.xml`) into archives | Server only | No |
| **Normalizer** | Computes derived values (e.g. `results`) after parsing | Server; locally only if you call `normalize()` | No |

A project schema file can only define data; Python code (normalizers, methods) reaches
a deployment only as a plugin installed by its administrator.

## Choose an install { #install }

| Install | Archive data | Typed sections | `entry.run` | Use when |
| --- | --- | --- | --- | --- |
| `pip install nomad-python-api` | `client.data`, `Entry`, `Project`, …, and `client.rest` | nomad-lab's concepts + your models | — (explains how to add it) | An Oasis with its own models; custom schemas; REST scripts |
| `pip install "nomad-python-api[data]"` | as the base install | + Central's simulation plugins | ✓ `list[Run]` | Central, simulations |
| `pip install nomad-python-api <your-plugin>` | as the base install | + your plugin's models | only if your plugin needs `runschema` | One Oasis plugin, nothing else |

The base install depends on nomad-lab: the SDK's records inherit NOMAD's own models, and
`client.rest` is generated from NOMAD's routes. nomad-lab is one package, so its concepts
come too (`ELNSample`, `Workflow`, base sections). The SDK assumes nothing beyond the
metamodel and the archive root, and Central's plugins are not installed. The `[core]`
extra is now the same as the base install and is kept so existing install commands work.

## NOMAD Central { #central }

`[data]` pins NOMAD's core and the Central simulation schemas this SDK release supports.
The classes are the ones NOMAD uses:

```python
--8<-- "tests/snippets/data/test_typed_models.py:typed_import"
```

## An Oasis { #oasis }

1. Ask what the Oasis runs: `client.data.deployment.compatibility()` lists every plugin
   that provides schema packages, with the `pip install` command for each one you lack.
2. Install those plugins in your environment.
3. Read and write with the classes injected: `Entry.get(id, client=client, schema=…)`.

```python
--8<-- "tests/snippets/data/test_plugins.py:check_compatibility"
```

Output:

```text
nomad-lab ok
hu_lab missing -> pip install "hu_lab==0.3.0"
runschema different_minor -> pip install "nomad-schema-plugin-run==1.1.2"
```

If a plugin is not installed locally, its data is kept as a plain mapping and an
`UntypedDataWarning` names the plugin to install. Building a Python class from the
deployment's JSON Schema would not reproduce the plugin's normalizers or behaviour, so
the SDK does not.

## Project schema files { #schema-files }

A project's schema files are read at runtime through NOMAD's own `Package` and
`Section` definitions — not SDK dataclasses. Write them with
`project.schemas.create(...)`, upload existing ones with `project.schemas.upload(...)`,
and list them with `project.schemas.packages`; see
[Custom schemas and ELN data](custom-schemas.md).

## Security boundary { #security }

The SDK reads archive JSON and schema metadata. It never imports source code from a
deployment: only packages you install or import run in your Python process.
