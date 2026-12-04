# Using schemas: every case

Every model the SDK works with — NOMAD's own classes, a plugin's, a schema file in your
project or in someone else's, a class in your notebook — is used the same way. There are
three levels; most work needs only the first two.

!!! tip "Three levels"

    1. **[Automatic](#automatic): omit `schema=`.** Install the deployment's plugins and cache
       the schema files you use, once (`nomad-api plugins sync`, `nomad-api schema generate … --cache`).
       Then `entry.data` is an instance of your plugin or cached class: `isinstance` works.
    2. **[Typed](#typed): pass a Python class.** `schema=YourClass` checks what you read, gives
       your editor the type (`Entry[YourClass]`), and says which schema to write with.
    3. **[Advanced](#advanced): everything else.** Definition IDs, qualified names, references,
       entries, packages, plugin scopes, cached-schema lookups, embedding, and data with no model
       at all. The complete list of `schema=` values is in the
       [API reference](api.md#schema-values).

## 1. Automatic: omit `schema=` { #automatic }

Set the environment up once; afterwards reading needs no `schema=`.

### Set up once: install and cache { #setup }

This is the recommended way. With the deployment's plugins installed and the schema files
you use cached, every entry you read is typed, also without `schema=`.

=== "Command line"

    ```bash
    export NOMAD_PAT=...      # never on the command line; plugins sync also works without it (public /info)
    nomad-api plugins sync --url https://nomad.example.org/nomad-oasis/api/v1
    nomad-api schema generate --url https://nomad.example.org/nomad-oasis/api/v1 \
        --entry <an entry that uses the schema> --cache --yes
    ```

=== "Python"

    ```python
    client.data.deployment.sync_plugins(yes=True)            # installs into this environment
    client.data.schema_package(entry).to_module(cache=True)  # nomad_schemas.<file>_<id>
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache(permanent=True)                      # importable in every new process
    ```

What you then have:

| Source | Import for static types | Short name |
| --- | --- | --- |
| A plugin | `from zeiss_lab.schema import ZeissSample` | `client.data.plugins.zeiss_lab.ZeissSample` |
| A cached schema file | `from nomad_schemas.lab import HisPy` | `client.data.custom_schemas.HisPy` |

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_cached"
```

Output:

```text
S-1 True
```

`plugins sync` reads the deployment's `/info`, picks each plugin's install command (see
[Install the deployment's plugins](plugins.md#plugins-sync)), shows it, and installs only
with `--yes` or your answer. `schema generate` downloads definitions only, never code; the
module records where each class came from. Restart running notebook kernels after
installing plugins.

### Read: the class you have { #read-auto }

Without `schema=`, `entry.data` is built from the schema the data was written with, as the
class you have for it:

| You have | `entry.data` is |
| --- | --- |
| NOMAD's or a plugin's class, installed | that class |
| One local class for the stored schema: cached (`schema generate --cache`) or stored in this session (`schemas.create`), the same schema version | that class: `isinstance` and `match` work |
| Several such classes (your class and a module generated from the same file) | the class you pass as `schema=`; without `schema=`, NOMAD's class from the stored file: the SDK never guesses |
| A cached class of another version (the schema changed since) | NOMAD's class from the stored file, with a warning once naming the difference ("generate it again … --cache --force") |
| A cached class with no recorded deployment (older or hand-made modules) | NOMAD's class; pass the class as `schema=` to use it |
| Nothing local | NOMAD's class from the stored file (read once) |

**Same schema version** means: the same deployment, project, schema file, schema entry and
section, and the same *definition fingerprint*. The fingerprint hashes what NOMAD's definition
ID hashes — field names and aliases, types with their enum values, shapes, units, defaults,
base sections, subsections, inner sections, reference targets — but not where the class lives.
NOMAD's own ID includes the package path, so a class in your notebook, a generated module, and
the stored file never share it; the fingerprint is the same for all three when their content
is. Descriptions and GUI annotations are not part of it: they do not change the data.

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_isinstance"
```

Output:

```text
True S-1
a HisPy sample: S-1
```

Editing and `entry.save_changes()` work the same with your class: the file keeps its
reference to the stored schema. Your editor still needs `schema=HisPy` (or an annotation) for
the static type, since a type checker cannot know an entry's schema before reading it.

## 2. Typed: pass a class { #typed }

A Python class as `schema=` is checked against the data and types the result for your editor.

### Write with your own class { #write-own }

Store your class once as a schema file; afterwards `schema=HisPy` (or no `schema=`) finds
it, in this session, without IDs.

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_own"
```

Output:

```text
S-1 120.0 nanometer
```

Pass every class the file needs (subsection classes, base sections, reference targets of
your own); a class that is used but not passed is named in a `ValueError` before anything is
uploaded. Nested sections are written so NOMAD resolves them: no `m_def` when the class is the
one the subsection declares, otherwise the reference to its place in the stored file.

**A lab package installed only here.** Classes from your own package (`pip install -e my_lab`)
that the deployment does not run work the same way: after `project.schemas.create(...)`,
data written with them refers to the stored file, not to `my_lab.schema…`, which the
deployment could not import. Classes of nomad-lab and of NOMAD plugins keep their names, since
the deployment resolves those itself.

A class NOMAD does not know yet is refused before anything is uploaded, with the options:

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_unknown"
```

Output (in a notebook the class is `__main__.Draft`):

```text
Draft: NOMAD cannot find test_using_schemas.Draft: it is not part of an installed package or of a schema file in a project. Choose one:
  - store it once, then use it everywhere: project.schemas.create(Draft, file_name=...), then schema=Draft
  - use a stored schema: schema='<definition ID>', schema='entry_id:<schema entry>.<Name>', an Entry, or a SchemaPackage (client.data.schema_package(...))
  - put the definition into the entry's own file: schema='embed'
```

### Write with a plugin class { #write-plugin }

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_plugins"
```

Output:

```text
ZeissSample 120.0 nanometer
```

Before writing, the SDK compares the fields your installed plugin class defines with the
deployment's (`/schemas/<class>`, read once per class and client): their names, and for each
quantity NOMAD's type, its unit (`nm` and `nanometer` are the same), and its shape. A
different plugin version is refused before upload:

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_plugin_differs"
```

Output:

```text
zeiss_lab.schema.ZeissSample does not match its schema in NOMAD: ZeissSample.orientation: only in the deployment's zeiss_lab; install the deployment's version: nomad-api plugins sync --url https://nomad-lab.eu/prod/v1/api/v1 --only zeiss_lab (or pass check_deployment=False)
False
```

| Compared | Not compared, and why |
| --- | --- |
| Field names of the class itself | Inherited fields: they come from nomad-lab, whose version [`compatibility()`](plugins.md#compatibility) compares |
| Each quantity's type (`float64`, `int32`, `str`, …), unit, and shape (dimensions and fixed sizes, also for complex numbers) | Normalizer code: a deployment publishes schemas, never code, so only the plugin version tells; `plugins sync` installs it |
| | Inner sections (classes defined inside another class): NOMAD cannot look them up by name; they are covered through the section that contains them |

Checked against Central: the 452 top-level classes of `runschema`, `simulationworkflowschema`,
and `nomad_simulations` in the versions `[data]` installs match exactly. A deployment that does
not run the plugin raises `SchemaNotStoredError`. `check_deployment=False` skips the check;
NOMAD then decides when it processes the file.

**When the deployment cannot be read.** Without permission for `/schemas`, on a server
error, or without a connection, nothing is compared, and the SDK does not pretend it was:
`check_schema` returns status `UNKNOWN` with the `reason` (`ok` is false), and a write goes
ahead with a warning, once per class, that NOMAD decides when it processes the file.

| `check.status` | Meaning | `check.ok` | Writing |
| --- | --- | --- | --- |
| `SchemaCheckStatus.MATCH` | Compared: the same | `True` | ✓ |
| `SchemaCheckStatus.MISMATCH` | Compared: `differences` lists how | `False` | `SchemaMismatchError` |
| `SchemaCheckStatus.UNKNOWN` | Not compared: `reason` says why | `False` | ✓, with a warning |

### Read with a class someone handed you { #read-handed-over }

A copy of a class (same name, same fields) is accepted; `check_schema` compares without
raising. A copy with other fields raises `SchemaMismatchError` listing the differences.

=== "Same fields"

    ```python
    --8<-- "tests/snippets/data/test_using_schemas.py:using_handed_over"
    ```

    Output:

    ```text
    S-1
    matches his_py.archive.json in project UP1
    ```

=== "Other fields"

    ```python
    --8<-- "tests/snippets/data/test_using_schemas.py:using_handed_over_changed"
    ```

    Output:

    ```text
    False ('HisPy.operator: only in your class', 'HisPy.thickness: only in the stored schema')
    SchemaMismatchError
    ```

Generate the class instead of copying it (`nomad-api schema generate --entry …`): a
generated class knows its file and is checked against it exactly.

### One entry, one class { #binding }

Once you chose a class with `schema=`, `schema=` with *another* class for the same stored
schema raises `SchemaBindingConflictError`, and so does any switch while the data has
unsaved changes. Both classes would fit, but the entry's data is one object: switching would
detach the object you hold, or lose the changes. Unchanged data read without a choice
(NOMAD's class, or the one local class found) is simply read again as the class you name.

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_binding_conflict"
```

Output:

```text
HisPy -> HisPy False
test_using_schemas
```

The message lists the choices: keep the class, save (`entry.save_changes()`) or discard
(`entry.refresh()`) the changes, then read again with the other class.

## 3. Advanced { #advanced }

Every other way to name a schema, for when you have no class: the full list of `schema=` values,
with what each gives for writing, reading, and the editor, is in the
[API reference](api.md#schema-values).

**Identity and version.** NOMAD names a class of a schema file
`entry_id:<schema entry>.<Name>`: the same short name in two projects is two different
schemas, and this name tells them apart on one deployment. The *definition ID* is a hash of
the definition's content, so it also pins the version: change the class and the ID changes.

### `schema=` in any form { #read-forms }

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_read_forms"
```

Output:

```text
S-1 S-1 S-1 S-1 S-1 S-1 S-1 S-1
```

Data that is not what `schema=` names raises `DataModelMismatchError` with both names.

### Write with someone else's schema { #write-shared }

Data in your project can use a schema file from another project you can read. Pick
whichever form you have; a dict of values is checked against the stored class, so no
local files are needed.

=== "No local files"

    ```python
    --8<-- "tests/snippets/data/test_using_schemas.py:using_no_files"
    ```

    Output:

    ```text
    his_py.archive.json 95.0 nanometer
    his_py.archive.json 95.0 nanometer
    his_py.archive.json 95.0 nanometer
    ```

=== "Generated module"

    ```python
    --8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_module"
    ```

    ```python
    --8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_inject"
    ```

=== "Cached module"

    ```bash
    nomad-api schema generate --definition-id 9f1e… --cache --name lab
    ```

    ```python
    from nomad_schemas.lab import HisPy

    Entry.create(project=mine, data=HisPy(sample_id="S-7"), schema=HisPy, file_name="s_7")
    ```

The new entry's `m_def` points to the stored file
(`../uploads/<their project>/raw/his_py.archive.json#/definitions/section_definitions/0`),
so NOMAD and every reader resolve the same schema.

### Embed the class in the entry { #write-embed }

`schema="embed"` writes the class into the entry's own file. Use it for one-off data; other
entries cannot reuse the class. See [Custom schemas](custom-schemas.md).

### Same name, many schemas { #same-name }

Two cached modules may both define `HisPy` (two projects, two users, two versions).
Short names work while they are unique; otherwise name the one you mean:

| Lookup | Unique |
| --- | --- |
| `custom_schemas.HisPy` | only when one cached schema defines `HisPy` |
| `custom_schemas.<module>.HisPy` | only when that module defines it once |
| `custom_schemas["entry_id:<schema entry>.HisPy"]` | always, on one deployment |
| `custom_schemas[<definition ID>]`, `custom_schemas.find(definition_id=…)` | the exact version |
| `custom_schemas.find(name="HisPy", project="UP1")` | a list |

```python
--8<-- "tests/snippets/data/test_using_schemas.py:using_namespace"
```

Output:

```text
his_py_e_up1 entry_id:E_UP1_his_py.HisPy
his_py_e_upl entry_id:E_UPL_his_py.HisPy
2 cached schemas define 'HisPy'; name one exactly:
HisPy True
```

The error lists each exact key with its file and project. `client.data.custom_schemas` lists
the cached schemas of the client's deployment; `nomad_python_api.data.custom_schemas` (no
client) lists all of them. Cached modules are named after the file and the start of the schema
entry's ID (`his_py_e_up1`), so two files of the same name never overwrite each other;
`--name` chooses the name, and an existing module is replaced only with `--force`.

Namespace attributes are `Any` for type checkers; import the module
(`from nomad_schemas.his_py_e_up1 import HisPy`) when you want static types.

### Without any model installed { #read-untyped }

The data is always readable — by key, by path, or with explicitly raw dot access. Typed
access explains what to install:

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_untyped"
```

See [When a model is not installed](typed-data.md#not-installed). The archive is also
available as JSON, as NOMAD sends it:

```python
archive = client.entries.get_archive("E1", required={"data": "*"})   # REST: plain JSON
```

## Find and describe schemas { #find }

| Question | Python | Command line |
| --- | --- | --- |
| Which schema does this entry use? | `client.data.schema_package(entry)`, `entry.describe()` | — |
| A schema from any starting point | `client.data.schema_package(id / entry / reference / file / project, path=…)` | `schema generate --definition-id / --entry / --reference / --project --path` |
| What does a class contain? | `entry.data.describe()`, `package.describe()`, `Schema(cls, client=c).describe()` | — |
| NOMAD's JSON Schema of an installed class | `Schema("pkg.Class", client=c).json_schema()` | — |
| A project's schema files | `project.schemas.packages`, `project.schemas.names()` | — |
| The deployment's plugins and versions | `client.data.deployment.compatibility()`, `deployment.schema_packages` | `plugins sync --dry-run` |
| Installed plugins and their classes | `client.data.plugins.list()`, `plugins.zeiss_lab.classes()` | — |
| Cached schemas | `client.data.custom_schemas.list()`, `.describe()` | — |
| Where did a generated class come from? | `origin_of(cls)` | — |
| Does my class match? | `client.data.check_schema(cls, source)` | — |
| Entries using a schema | `client.data.entries.of_type(cls / definition ID / "entry_id:…")` | — |

The resolver reaches the same package from every starting point:

```python
--8<-- "tests/snippets/data/test_schemas_anywhere.py:anywhere_resolve"
```

## Every command is also Python { #sdk-instead-of-cli }

| Command | Python |
| --- | --- |
| `nomad-api plugins sync [--only NAME] [--dry-run] [--yes] [--requirements FILE] [--allow-unconfirmed]` | `client.data.deployment.sync_plugins(only=…, dry_run=…, yes=…, requirements=…, allow_unconfirmed=…)` |
| `nomad-api schema generate --definition-id ID --output lab.py` | `client.data.schema_package(ID).to_module("lab.py")` |
| `… --entry E1` / `--reference REF` / `--project UP1 --path FILE` | `schema_package(client.data.entry("E1"))` / `schema_package(REF)` / `schema_package(project, path=FILE)` |
| `… --cache [--name lab] [--yes]` | `….to_module(cache=True, name="lab")`, then `enable_schema_cache(permanent=True)` |
| `nomad-api schema generate --plugin … --schema …` (local sources) | `schema_tools.generate_schema_bundle(...)` |

In Python nothing is installed or written to site-packages unless you pass `yes=True` or
`permanent=True`. See [Command line](api.md#cli) for every option.

## Options at a glance { #matrix }

| Situation | Write | Read typed | Read untyped | `of_type` | What to install | Static types |
| --- | --- | --- | --- | --- | --- | --- |
| Your own class | `schemas.create(HisPy)`, then `schema=HisPy` | ✓ | ✓ | `of_type(HisPy)` | — | ✓ |
| A class handed to you as code | after `schemas.create`, or by ID | ✓ fields match | ✓ | by ID or qualified name | — | ✓ |
| Someone else's schema, generated or cached | `schema=LabZeiss` | ✓ | ✓ | `of_type(LabZeiss)` | `schema generate` | ✓ |
| Someone else's schema, nothing local | `schema="<ID>"` / `"entry_id:…"` / entry + dict | ✓ stored class | ✓ | by ID or qualified name | — | `Any` |
| Plugin installed, same version | `schema=ZeissSample` | ✓ | ✓ | `of_type(ZeissSample)` | `plugins sync` | ✓ |
| Plugin installed, other version | refused when its fields differ (`check_deployment=False` to force); otherwise a version warning | ✓ | ✓ | ✓ | `plugins sync --only` | ✓ |
| Plugin not installed | — | `ModelNotInstalledError` with the fix | ✓ | by class name | `plugins sync` | — |
| Schema file not readable for you | — | the error names the project | ✓ | by qualified name | ask the owner | — |

## Errors { #errors }

| Error | When | Fix |
| --- | --- | --- |
| `SchemaNotStoredError` (a `ValueError`) | Writing a class NOMAD does not know, or a plugin the deployment lacks | Store it (`schemas.create`), use a stored schema, or `"embed"` |
| `SchemaMismatchError` | Your class's fields differ from the stored or deployed ones | Generate the class again, or `plugins sync` |
| `DataModelMismatchError` | The data is another class than `schema=` names | Pass the right schema, or none |
| `ModelNotInstalledError` | Typed access to data whose model is not here | The message names the command |
| `PluginNotInstalledError` | `plugins.<name>` for a plugin that is not installed | `nomad-api plugins sync --only <name>` |
| `SchemaBindingConflictError` | The data is already read as another class for the same stored schema, or has unsaved changes | Keep that class, or `entry.save_changes()` / `entry.refresh()` and read again |
| `LookupError` | A short name in `custom_schemas` is not unique | Use a key the message lists |
