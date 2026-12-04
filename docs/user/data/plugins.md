# Oasis plugins

!!! tip "Typed in Python, Jupyter, and HPC jobs"

    The SDK returns the plugin's own class when the plugin is installed locally.
    `Entry.get(entry_id, client=client, schema=MyModel)` checks the entry against it
    and types `entry.data` as `MyModel` for the editor and mypy. Optional `.pyi`
    generation adds field value types; it does not replace or execute the plugin.
    `client.data.plugins.<name>` reaches an installed plugin by name; see
    [Using schemas: every case](using-schemas.md#write-plugin).

An Oasis plugin is regular Python software installed alongside NOMAD. Install the same
plugin in your environment and inject its classes. To write your own models next to a
plugin's, see [Foundation and your models](typed-data.md#your-models).

## On an Oasis, step by step { #walkthrough }

1. **See what the Oasis runs:** `client.data.deployment.compatibility()` lists every
   plugin that provides schema packages, with a `pip install` command for each one you
   lack ([Check compatibility](#compatibility)).
2. **Install** those plugins (and `nomad-python-api[core]`, or `[data]` if you also read
   Central's simulation sections): `nomad-api plugins sync`
   ([Install the deployment's plugins](#plugins-sync)).
3. **Read** with the class injected: `Entry.get(entry_id, client=client, schema=ZeissMeasurement)`.
4. **Write** with the plugin's classes: `Entry.create(project=project, data=ZeissMeasurement(...), file_name="m1")`.
5. **Extend** a plugin class with your own fields and write that schema into your project:
   `project.schemas.create(MyMeasurement)`, then `Entry.create(..., schema=lab)`.

## Choose the matching workflow

The parser that created an entry and the schema of `archive.data` are separate
concerns. Standard simulation results normally live below `archive.run`; a custom
ELN or laboratory section normally lives at `archive.data`.

| Deployment and entry | Install locally | Recommended access |
| --- | --- | --- |
| Central, supported VASP entry | `nomad-python-api[data]` | `entry.run[0].calculation[-1]`; no model argument |
| Central, VASP plus project schema | `[data]` | standard branches directly; `Entry.get(id, client=client, schema=CustomModel)` |
| Oasis plugin | `[core]` plus the deployment's plugin | `Entry.get(id, client=client, schema=PluginModel)`, or `entry.data` |
| Oasis plugin plus project schema | `[core]`, the plugin, optionally a generated binding | `Entry.get(id, client=client, schema=Study_Data, prefetch="*")` |
| Plugin not installed locally | `[core]` only | mapping and `entry.at(path)`, with an `UntypedDataWarning` |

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
    measurement = Entry.get(entry.id, client=client, schema=VaspCustomMeasure).data

    print(calculation.energy.total.value)
    print(measurement.peaks[0].position)
```

`schema=` checks only `archive.data`; it does not search `run` for an arbitrary class
(use `entry.sections("run", schema=...)` for that slot). Use an explicit Metainfo reference declared by the custom schema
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
    entry = Entry.get("ENTRY_ID_FROM_OASIS", client=client, schema=ZeissMeasurement)
    print(entry.data.instrument_serial)
```

### Oasis: plugin plus a custom schema

Generate a reproducible local module from the installed plugin and the trusted
schema file. `OasisStudy_Data` is a binding for `archive.data`: inject it like a class.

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

from oasis_study import OasisStudy_Data
from nomad_python_api import NomadClient
from nomad_python_api.data import Entry
from nomad_python_api.identity import BearerTokenCredential

credential = BearerTokenCredential(
    os.environ["NOMAD_OASIS_PAT"],
    endpoint="https://nomad.example.org/oasis/api/v1",
)

with NomadClient(credential=credential) as client:
    entry = Entry.get("ENTRY_ID_FROM_OASIS", client=client, schema=OasisStudy_Data, prefetch="*")

    print(entry.data.peaks[0].position)
    print(entry.run[0].calculation[-1].energy.total.value)
    archive = entry.archive.native     # NOMAD's own EntryArchive, complete
```

Pipelines that receive the binding by dependency injection can also call
`OasisStudy_Data.bind(entry)` on an entry they already hold.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import"
```

`Schema(...).section` looks a class up by its full name and returns the installed class itself, not a generated substitute. A plugin imported later in the session is found on the next lookup:

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_lookup"
```

## Inject the expected model { #data-as-model }

Inject the class a notebook or pipeline expects. The check makes no extra request and
never converts a mapping into a look-alike model; a mismatch raises
`DataModelMismatchError` immediately.

=== "When opening the entry"

    ```python
    --8<-- "tests/snippets/data/test_custom_schemas.py:custom_get"
    ```

=== "On an entry you already hold"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:data_as_model"
    ```

=== "The whole archive"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:complete_archive"
    ```

For an Oasis plugin, inject its concrete class (`schema=ZeissMeasurement`); the editor,
Pyright, and mypy then know `entry.data` is a `ZeissMeasurement`.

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
entry = Entry.get(entry_id, client=client, schema=generated_schema.Study_Data)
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

1. Find the plugins and versions: `client.data.deployment.compatibility()`, or ask the
   Oasis maintainer.
2. Create an isolated environment for that Oasis.
3. Install `nomad-python-api[core]` and the plugins (`[data]` instead if you also read
   Central's simulation sections).
4. Import the schema classes before reading or constructing data.
5. Pin the environment for reproducible HPC jobs.

```bash
python -m venv .venv
.venv/bin/python -m pip install "nomad-python-api[core]" "institute-plugin==X.Y.Z"
```

Windows uses `.venv\Scripts\python.exe`.

## Safe import manifests

The SDK can describe import statements for classes that are already installed. It
does not generate class bodies from a server response.

```python
--8<-- "tests/snippets/data/test_plugins.py:plugins_import_source"
```

## Install the deployment's plugins { #plugins-sync }

`plugins sync` installs every plugin the deployment uses for its schemas, in the
deployment's versions, into the Python environment you run it from.

=== "Command line"

    ```bash
    export NOMAD_PAT=...      # optional: /info is public; a private Oasis needs it (never on the command line)
    nomad-api plugins sync --url https://nomad.example.org/nomad-oasis/api/v1 --dry-run
    nomad-api plugins sync --url https://nomad.example.org/nomad-oasis/api/v1          # shows, asks, installs
    nomad-api plugins sync --url ... --only hu_lab --yes --requirements requirements-oasis.txt
    nomad-api plugins sync --url ... --only hu_lab --allow-unconfirmed      # after checking the guess
    ```

=== "Python"

    ```python
    report = client.data.deployment.sync_plugins()           # plans only: nothing installed
    print(report)
    report = client.data.deployment.sync_plugins(yes=True)   # installs confirmed requirements
    print(report.ok, report.requirements)
    client.data.deployment.sync_plugins(yes=True, only=["hu_lab"], allow_unconfirmed=True)
    ```

For each plugin the report says `matching`, `planned`, `installed`, `failed` (with pip's
message), `skipped`, or `refused`, the requirement, and where the requirement comes from:

| Source of the install command | Example | Confirmed: installed with `--yes` |
| --- | --- | --- |
| The distribution already installed (another version) | `nomad-schema-plugin-run==1.1.2` | ✓ |
| Central's known plugins | `runschema` → `nomad-schema-plugin-run` | ✓ |
| The plugin's repository, from the deployment's `/info`, with the tag assumed from the version | `git+https://github.com/example/zeiss-lab@v1.4.0` | only with `--allow-unconfirmed`: the deployment names no commit, and a tag can be moved |
| Otherwise the plugin's name: the distribution name is a guess | `hu_lab==0.3.0` | only with `--allow-unconfirmed` |

**What the deployment reports is checked before it reaches pip.** A name, version, or
repository URL that is not valid is `refused` and never passed to the installer: names and
versions must be valid package names and versions (nothing starting with `-`, which pip would
read as an option); repositories must be `https://` or `git@` addresses on `github.com` or a
GitLab host, without credentials, query, or spaces (`git@host:path` becomes
`git+ssh://git@host/path`). `--requirements` writes only what is (or would be) installed. The
report names the deployment, and below its table lists each plugin's requirement, its source,
and why it was skipped or refused.

It installs with `pip` when available, otherwise `uv pip install --python <this Python>`,
and refuses a Python that is not a virtual environment unless `--allow-system`
(`allow_system=True`). Nothing is installed without `--yes`/`yes=True` or your answer.
Running notebooks see a new plugin after a kernel restart. Private plugins without a
public source are listed with the command to run by hand.

## Check compatibility { #compatibility }

Before reading an Oasis's data, compare your environment with the deployment. The
check lists nomad-lab and every plugin that provides schema packages, as the Oasis
reports them in `GET /info`, and gives a `pip install` command for each one that is
missing or from another major.minor release line (`info:read`, read once). Parsers,
normalizers, apps and NORTH tools run on the server and are not checked. NOMAD names
plugins by their import package (`runschema`); the command uses the installed
distribution's name (`nomad-schema-plugin-run`) when it can find it.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:check_compatibility"
    ```

=== "Chained"

    ```python
    --8<-- "tests/snippets/data/test_plugins.py:check_compatibility_chained"
    ```

Output:

```text
nomad-lab ok
hu_lab missing -> pip install "hu_lab==0.3.0"
runschema different_minor -> pip install "nomad-schema-plugin-run==1.1.2"
```

`compatibility.ok` is true when nothing differs; `compatibility.describe()` prints the
same as a table. A difference only in the patch version (2.0.1 against 2.0.3) counts
as `ok`.

## Compatibility and fallback

| Local state | Reading result |
| --- | --- |
| Exact compatible plugin installed | Native plugin class |
| Plugin missing | Mapping/raw REST payload, with one `UntypedDataWarning` per class naming the plugin to install |
| Plugin installed but schema incompatible | Native deserialization error; fix the environment |
| Deployment on another NOMAD release line | One `DeploymentVersionWarning` per client, once `/info` has been read |

The warnings never send a request: the plugin name and version appear in
`UntypedDataWarning` only when the deployment's `/info` was already read. Both
warning classes are in `nomad_python_api.exceptions`; silence them with
`warnings.filterwarnings("ignore", category=UntypedDataWarning)`.

NOMAD Central's supported schema plugins come from the `[data]` extra. A self-hosted
Oasis can install additional plugins, so its SDK environment must install those same
versions. Neither `schema=` checks nor stub generation download Python from a deployment.

This explicit fallback is safer than pretending that JSON Schema reproduces custom
normalizers, annotations, methods, and inheritance.

## Search { #search }

Use `F.of(InstalledPluginClass)` only when the exact plugin class is installed. For
unknown plugin fields, use the deployment's raw search quantity name explicitly.
