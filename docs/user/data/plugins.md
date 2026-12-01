# Oasis plugins

!!! tip "Typed in Python, Jupyter, and HPC jobs"

    The SDK returns the plugin's native `nomad.metainfo.MSection` class when the
    compatible plugin wheel is installed. `entry.data_as(MyModel)` validates that
    runtime identity and gives static tools an exact return type. Optional `.pyi`
    generation adds editor completion when a plugin publishes incomplete type
    information; it does not replace or execute the plugin.

An Oasis plugin is regular Python software installed alongside NOMAD. For exact
typing, install that same plugin in the SDK environment and import its class.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import"
```

The lookup helper returns the installed class itself, not a generated substitute:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_lookup"
```

## Validate the expected model { #data-as }

Use `data_as()` where a notebook or pipeline expects one schema. It makes no
extra request and never converts a mapping into a parallel SDK model. A mismatch
raises `DataModelMismatchError` immediately.

```python
--8<-- "tests/snippets/data/test_plugins.py:data_as"
```

For an Oasis plugin, import its concrete class instead of `EntryData`:

```python
from institute_plugin.schema import ZeissMeasurement

measurement = entry.data_as(ZeissMeasurement)
print(measurement.instrument_serial)
```

The concrete import lets an IDE, Pyright, or mypy infer `ZeissMeasurement`.

## Optional editor stubs { #editor-stubs }

Some Metainfo plugins are fully typed at runtime but do not ship `.pyi` files.
Generate local stubs only from classes explicitly imported from a trusted,
installed wheel:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugin_stubs"
```

Equivalent CLI:

```bash
python -m nomad_python_api.stubs \
  institute_plugin.schema:ZeissMeasurement \
  --output .nomad-stubs
```

Add `.nomad-stubs` to the editor's stub search path. For VS Code/Pylance:

```json
{
  "python.analysis.stubPath": ".nomad-stubs"
}
```

Restart the Jupyter language server after generation. The kernel still uses the
real plugin class; stubs are editor-only declarations. Generate them in the same
locked environment used by each HPC job, pin the plugin version, and regenerate
after an intentional upgrade. Existing files are not overwritten unless
`overwrite=True` or `--force` is explicit. Related subsection models are included
by default and bounded by `max_models=256`; use `include_related=False` or
`--no-related` for one class.

## Deployment workflow

1. Ask the Oasis maintainer for the plugin package name and compatible version.
2. Create an isolated environment for that Oasis.
3. Install `nomad-python-api[data]` and the plugin wheel.
4. Import the schema classes before reading or constructing data.
5. Pin the environment for reproducible HPC jobs.

```bash
python -m venv .venv
.venv/bin/python -m pip install "nomad-python-api[data]" "institute-plugin==X.Y.Z"
```

Windows uses `.venv\Scripts\python.exe`.

## Safe import manifests

The SDK can describe import statements for classes that are already installed. It
does not generate class bodies from a server response.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import_source"
```

## Compatibility and fallback

| Local state | Reading result |
| --- | --- |
| Exact compatible plugin installed | Native plugin class |
| Plugin missing | Mapping/raw REST payload |
| Plugin installed but schema incompatible | Native deserialization error; fix the environment |

NOMAD Central's supported schema wheels come from the `data` extra. A self-hosted
Oasis can install additional plugins, so its SDK environment must install those
same compatible wheels. Neither `data_as()` nor stub generation downloads Python
from a deployment.

This explicit fallback is safer than pretending that JSON Schema reproduces custom
normalizers, annotations, methods, and inheritance.

## Search { #search }

Use `F.of(InstalledPluginClass)` only when the exact plugin class is installed. For
unknown plugin fields, use the deployment's raw search quantity name explicitly.
