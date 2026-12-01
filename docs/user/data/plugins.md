# Oasis plugins

!!! tip "Typed in Python, Jupyter, and HPC jobs"

    The SDK returns the plugin's native `nomad.metainfo.MSection` class when the
    compatible plugin wheel is installed. `entry.data_as_model(MyModel)` validates that
    runtime identity and gives static tools an exact return type. Optional `.pyi`
    generation adds editor completion when a plugin publishes incomplete type
    information; it does not replace or execute the plugin.

An Oasis plugin is regular Python software installed alongside NOMAD. For exact
typing, install that same plugin in the SDK environment and import its class.

## Choose the matching workflow

The parser that created an entry and the schema of `archive.data` are separate
concerns. Standard simulation results normally live below `archive.run`; a custom
ELN or laboratory section normally lives at `archive.data`.

| Deployment and entry | Install locally | Recommended access |
| --- | --- | --- |
| Central, supported VASP entry | `nomad-python-api[data]` | `entry.run[0].calculation[-1]`; no model argument |
| Central, VASP plus project schema | `[data]` plus the trusted local schema module | standard branches directly; `entry.data_as_model(CustomModel)` |
| Oasis plugin | `[data]` plus the deployment-matching plugin wheel | automatic `entry.data`, or `data_as_model(PluginModel)` for an explicit type gate |
| Oasis plugin plus project schema | matching plugin plus the trusted schema file/module | generate bindings; use `archive_as_model()` when one typed complete archive is useful |
| Deployment-only plugin unavailable locally | `[data]` only | mapping and `entry.at(path)`; no false static type |

The methods return native NOMAD objects. They do not merge plugin and project
models, copy archive data, or download Python from the deployment.

### Central: supported VASP data

The `[data]` extra installs the Central schema packages supported by this SDK
release. VASP output uses normal archive branches, so no class needs to be passed:

```python
import os

from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(os.environ["NOMAD_PAT"])

with NomadClient(credential=credential) as client:
    # Replace this label with the generated entry ID shown by NOMAD.
    entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
    calculation = entry.run[0].calculation[-1]
    energy = calculation.energy.total.value
    print(energy)
```

### Central: VASP plus a custom schema

The standard calculation and custom `archive.data` are two sections of the same
entry. Import only the custom model for explicit IDE typing:

```python
import os

from my_project_schema import VaspCustomMeasure
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(os.environ["NOMAD_PAT"])

with NomadClient(credential=credential) as client:
    entry = client.data.entry("ENTRY_ID_FROM_NOMAD")
    calculation = entry.run[0].calculation[-1]
    measurement = entry.data_as_model(VaspCustomMeasure)

    print(calculation.energy.total.value)
    print(measurement.peaks[0].position)
```

`data_as_model()` validates only `archive.data`; it does not search `run` for an
arbitrary class. Use an explicit Metainfo reference declared by the custom schema
when a measurement points to one particular calculation instead of guessing that
the last calculation is related.

### Oasis: deployment plugin

Install the exact compatible plugin wheel published by the Oasis maintainer. The
credential's endpoint selects that Oasis; Central remains the default when it is
omitted.

```python
import os

from institute_plugin.schema import ZeissMeasurement
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(
    os.environ["NOMAD_OASIS_PAT"],
    endpoint="https://nomad.example.org/oasis/api/v1",
)

with NomadClient(credential=credential) as client:
    entry = client.data.entry("ENTRY_ID_FROM_OASIS")
    measurement = entry.data_as_model(ZeissMeasurement)
    print(measurement.instrument_serial)
```

### Oasis: plugin plus a custom schema

Generate a reproducible local module from the installed plugin and the trusted
schema file. `OasisStudy_Data` types only `archive.data`; `OasisStudy_Archive`
types the complete native archive and validates its data section.

```powershell
nomad-api schema generate `
  --plugin institute_plugin `
  --schema .\vasp_custom_measure.archive.yaml `
  --root-model VaspCustomMeasure `
  --binding-name OasisStudy `
  --output .\oasis_study.py `
  --stubs
```

```python
import os

from oasis_study import OasisStudy_Archive, OasisStudy_Data
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(
    os.environ["NOMAD_OASIS_PAT"],
    endpoint="https://nomad.example.org/oasis/api/v1",
)

with NomadClient(credential=credential) as client:
    entry = client.data.entry("ENTRY_ID_FROM_OASIS")

    measurement = entry.data_as_model(OasisStudy_Data)
    archive = entry.archive_as_model(OasisStudy_Archive)

    print(measurement.peaks[0].position)
    print(archive.run[0].calculation[-1].energy.total.value)
```

The binding-oriented shorthand is equivalent:

```python
archive = OasisStudy_Archive.bind(entry)
```

It is useful in reusable pipelines that receive the binding through dependency
injection. `archive_as_model()` remains the primary, discoverable API.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import"
```

The lookup helper returns the installed class itself, not a generated substitute:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_lookup"
```

## Validate the expected model { #data-as-model }

Use `data_as_model()` where a notebook or pipeline expects one schema. It makes no
extra request and never converts a mapping into a parallel SDK model. A mismatch
raises `DataModelMismatchError` immediately.

```python
--8<-- "tests/snippets/data/test_plugins.py:data_as_model"
```

For an Oasis plugin, import its concrete class instead of `EntryData`:

```python
from institute_plugin.schema import ZeissMeasurement

measurement = entry.data_as_model(ZeissMeasurement)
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

## Combine a plugin and a local schema { #schema-bundle }

!!! tip "Advanced: local typing bundle"

    Most scientists only install the deployment-matching plugin and use
    `entry.data`. Generate a bundle when a project combines an installed plugin
    with a standalone local YAML/JSON schema, or when an Oasis developer wants a
    reproducible import module and optional IDE declarations.

An installed plugin may come from PyPI, Git, or an editable local checkout. Install
it first, then name its Python import package—not its parser—in the command:

```powershell
pip install git+https://github.com/example/my-oasis-plugin.git

nomad-api schema generate `
  --plugin my_oasis_plugin `
  --schema .\custom_schema.archive.yaml `
  --root-model VaspZeiss `
  --binding-name Study `
  --output .\generated_schema.py `
  --stubs
```

Expected files:

```text
generated_schema.py     exact imports for installed plugin models plus native models
                        created from the trusted local schema definition
generated_schema.pyi    optional editor declarations
```

Import the generated module once before reading entries. Unique class names are
exported directly; every model is also keyed by its qualified definition:

```python
import generated_schema

VaspZeiss = generated_schema.MODELS["institute.zeiss.VaspZeiss"]
data = entry.data_as_model(generated_schema.Study_Data)
archive = entry.archive_as_model(generated_schema.Study_Archive)
```

If two packages use the same short class name, neither receives an arbitrary short
alias; select it through `MODELS[m_def]`. Two different classes claiming the same
qualified `m_def` remain an error.

Use `--plugin-path` for a trusted local package directory or `.py` module:

```powershell
nomad-api schema generate `
  --plugin-path ..\my_oasis_plugin `
  --schema .\custom_schema.archive.yaml `
  --output .\generated_schema.py
```

The generated structure follows the archive. A direct quantity remains
`data.theta_x`; a real `measurement` subsection is `data.measurement.value`. The
generator never adds package-name wrappers such as `data.vasp`.

For all models already registered in the current environment:

```powershell
nomad-api schema generate-full-local `
  --output .\all_local_schemas.py `
  --stubs
```

The equivalent Python method is local despite being available from the data object:

```python
files = client.data.generate_full_schema_local(
    "all_local_schemas.py",
    schema_files=["custom_schema.archive.yaml"],
    stubs=True,
    root_model="VaspCustomMeasure",
    binding_name="LocalStudy",
)
```

It does not call the deployment. Server schema definitions remain inspectable through
`Schema(...).json_schema()` and project schema packages, but remote Python is never
downloaded or executed.

An uploaded project schema referenced as `../upload/raw/...` is deployment data. Read
it with `entry.data` or obtain its exact native class from `project.schemas`; a locally
generated class does not replace that processed package's runtime identity. Local
generation is most useful for installed/qualified Oasis schemas, authoring new data,
and editor declarations.

### Configure generation in `pyproject.toml`

```toml
[tool.nomad_api.schema]
output = "src/my_project/generated_schema.py"
plugins = ["my_oasis_plugin"]
plugin_paths = ["../local_plugin"]
schemas = ["custom_schema.archive.yaml"]
stubs = true
root_model = "VaspCustomMeasure"
binding_name = "Study"
```

```powershell
nomad-api schema generate --config pyproject.toml
```

Generation fails if two sources claim the same qualified `m_def`. Reused short names
remain available through the qualified `MODELS` mapping instead of source-order
precedence.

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
same compatible wheels. Neither `data_as_model()` nor stub generation downloads Python
from a deployment.

This explicit fallback is safer than pretending that JSON Schema reproduces custom
normalizers, annotations, methods, and inheritance.

## Search { #search }

Use `F.of(InstalledPluginClass)` only when the exact plugin class is installed. For
unknown plugin fields, use the deployment's raw search quantity name explicitly.
