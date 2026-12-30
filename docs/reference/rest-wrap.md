# rest-wrap

`tools/rest_wrap.py` writes the package's typed operations for every NOMAD route. It is a
developer script, not part of the installed package; [Where the operations come
from](../explanation/rest-wrap.md) explains why it exists.

```sh
uv run python tools/rest_wrap.py sync            # write src/nomad_python_api/api/, models/, docs/reference/api/
uv run python tools/rest_wrap.py sync --check    # exit 1 if the committed files are stale (CI runs this)
uv run python tools/rest_wrap.py routes          # every route as "METHOD /path", its file, reply, and overrides
```

The output has openapi-python-client's layout and calling style. The input is different: the tool
reads a FastAPI app itself, not an OpenAPI file, so it knows the exact Python class of every body
and reply. For this package that is NOMAD's app in the installed nomad-lab (`nomad.app.v1.main:app`);
nothing is downloaded and no model is copied. Everything NOMAD-specific is in `rest_wrap.toml`, so
the tool works on any FastAPI app given its own settings.

```mermaid
flowchart LR
    App["installed nomad-lab<br/>FastAPI app"] -->|"routes, parameters,<br/>scopes, NOMAD's classes"| Tool["rest_wrap.py sync"]
    Config["rest_wrap.toml<br/>settings and overrides"] --> Tool
    Tool --> Api["api/&lt;group&gt;/&lt;operation&gt;.py<br/>sync, sync_detailed"]
    Tool --> Models["models/<br/>NOMAD's classes, re-exported"]
    Tool --> Pages["docs/reference/api/<br/>one page per group"]
    Api -->|"ROUTE + parameters"| Client["NomadClient.call()"]
```

## What it writes

```text
src/nomad_python_api/
  api/
    __init__.py             # NOMAD_VERSION (the nomad-lab it came from), GROUPS
    datasets/
      __init__.py
      get_dataset.py        # ROUTE, _get_kwargs, sync_detailed, sync
      post_datasets.py
    entries/ ...
  models/
    __init__.py             # NOMAD's classes, imported from nomad-lab on first use
docs/reference/api/         # with [docs] reference set
  index.md                  # the groups, and the models table
  datasets.md               # the group's operations: a table, then mkdocstrings blocks
```

One operation, `api/datasets/get_dataset.py`:

```python
ROUTE = Route(key='datasets.get_dataset', method='GET', path='/datasets/{dataset_id}',
              scopes=frozenset({'datasets:read'}), login=False, response=_response_type, ...)


def _get_kwargs(dataset_id: str) -> dict[str, Any]:
    return {'path': {'dataset_id': dataset_id}}


def sync_detailed(dataset_id: str, *, client: Caller) -> Response[DatasetResponse]:
    kwargs = _get_kwargs(dataset_id=dataset_id)
    return cast('Response[DatasetResponse]', client.call(ROUTE, **kwargs))


def sync(dataset_id: str, *, client: Caller) -> DatasetResponse:
    return sync_detailed(dataset_id=dataset_id, client=client).parsed
```

| Part | Comes from |
| --- | --- |
| Group and operation name | The endpoint's router module (or its first tag, with `group_by = "tag"`) and its function name; a function bound to two paths gets the path's last segment (`post_upload_bundle_import`) |
| Path parameters (positional) | `{name}` in the path |
| Query, header, form parameters (keyword) | FastAPI's parameter list for the route, with NOMAD's types and descriptions |
| `body=` | The JSON body's NOMAD class |
| `files=` | Multipart uploads (`UploadFiles`) |
| `sink=` and `-> int` | Routes that reply with bytes, and the `streamed` overrides; the call streams to `sink` and returns the size |
| Return type | The route's `response_model`, else `responses={200: {"model": ...}}`, else the `response_types` override; `None` for 204; `Any` when nothing is declared or the model is built at runtime |
| `scopes`, `login` | FastAPI's `Security(dependency, scopes=[...])` and NOMAD's `Depends(get_current_user([...], allow_anonymous=...))`, as `security` in `rest_wrap.toml` selects |
| Docstrings | NOMAD's summary, description, and parameter descriptions, in openapi-python-client's Args/Raises/Returns form |

## NOMAD's classes in `models/`

`models/` re-exports classes of `models_package` (`nomad`); other classes are typed `Any`.

- A class NOMAD writes as `class Name(...)` is re-exported under its name; a second class with the
  same name gets its module as a prefix (`EntriesPagination`).
- A model NOMAD builds at runtime from its metainfo (`User = ...`) is imported from nomad-lab like
  the others and replies are parsed with it, but type checkers cannot see a class made at runtime,
  so operations returning it are typed `Any`. Nothing is hard-coded: the tool finds such models by
  looking for where nomad-lab assigns them.
- An enum NOMAD builds at runtime (`Enum("FormatEnum", ...)`) is written as its `Literal` values.

## `rest_wrap.toml`: settings and overrides

`[source]` says which app to read and how:

| Key | NOMAD's value | Meaning |
| --- | --- | --- |
| `app` | `"nomad.app.v1.main:app"` | The FastAPI app, as `module:attribute` |
| `distribution` | `"nomad-lab"` | The installed package the output is generated from; its version goes in `NOMAD_VERSION` |
| `group_by`, `routers` | `"module"`, `"nomad.app.v1.routers"` | Folder per router module below `routers`; or `"tag"` for the route's first tag |
| `models_package` | `"nomad"` | Whose classes `models/` re-exports |
| `security` | `["fastapi", "nomad"]` | Where scopes come from: FastAPI's `Security(scopes=...)`, NOMAD's `get_current_user([...])` |

`[overrides]` add what the app's declarations leave out. They are keyed by `"METHOD /path"`, as
`openapi.json` and the API docs write it, so they can be written before the first sync; `routes`
lists every key:

```text
POST /entries/query             api/entries/post_entries_metadata_query.py  -> MetadataResponse     scopes: entries:read; retry_safe; limit 16 MiB
GET /entries/{entry_id}/rawdir  api/entries/get_entry_rawdir.py             -> EntryRawDirResponse  scopes: entries:read; limit 16 MiB
```

In a path, `*` stands for one segment and `**` for any number (`"POST /**/query"`); `*` as the
method stands for any method. An exact key wins over a pattern; patterns that match one route with
different values stop the tool. NOMAD's file lists its routes one by one, so that a write route
NOMAD might add later is never caught by a pattern.

| Override | Meaning |
| --- | --- |
| `retry_safe` | POSTs that only read, so the client may replay them after a transport failure |
| `streamed` | Replies that are streams although declared as JSON (NOMAD's action events and logs): `sink=`, `-> int` |
| `file_path_params` | Path parameters holding a file path that the route does not declare as `{name:path}` |
| `response_limits` | Larger reply limits in MiB (archives, schemas, `/info`); replies with a list or mapping at the top get 16 MiB, others the client's 256 KiB |
| `response_types` | `"module:Class"` for a route that declares no reply model; empty for NOMAD today |

The tool stops on an unknown table, key, or value; on a key that is not `"METHOD /path"`; on a key
or pattern matching no route; and on an exact `response_types` entry for a route that declares its
reply or is streamed (a pattern skips those routes), so stale overrides are removed rather than kept.

`[docs]` is optional: `reference` is the folder, relative to the repository, for one reference
page per group. Each page has a table of the group's operations (route, reply, access) and a
mkdocstrings block per operation, so the reference is rendered from the generated docstrings.
Add new groups to `nav:` in `mkdocs.yml`; `tests/unit/test_docs_site.py` fails until they are.

## Rules

- Change the tool, never the generated files; `sync --check` fails while they differ.
- The output must not depend on the machine: sets are written sorted, files with LF line endings,
  and the files are formatted with `ruff --isolated`, given the project's style (single quotes,
  lines wrapped at 88), so the settings of the repository cannot change them. Every Python file
  starts with the SPDX header.
- After updating nomad-lab in `uv.lock`, run `sync` and commit the result with the lockfile.
