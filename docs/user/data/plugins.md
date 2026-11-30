# Oasis plugins

An Oasis plugin is regular Python software installed alongside NOMAD. For exact
typing, install that same plugin in the SDK environment and import its class.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import"
```

The lookup helper returns the installed class itself, not a generated substitute:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_lookup"
```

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

This explicit fallback is safer than pretending that JSON Schema reproduces custom
normalizers, annotations, methods, and inheritance.

## Search { #search }

Use `F.of(InstalledPluginClass)` only when the exact plugin class is installed. For
unknown plugin fields, use the deployment's raw search quantity name explicitly.
