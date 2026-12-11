# Generated: do not edit

Every file in this folder is written by `tools/codegen/rest_generate.py` from the pinned
nomad-lab (2.0.1) with openapi-python-client (0.28.4). Edits here are lost on the next
regeneration, and the drift test (`tests/unit/test_rest_layer.py`) fails while the files differ
from what the generator writes.

| Path | What it is |
| --- | --- |
| `api/<group>/<route>.py` | One module per NOMAD route: `sync`, `sync_detailed`, `asyncio`, `asyncio_detailed` |
| `models/` | attrs classes for NOMAD's request and reply schemas |
| `client.py`, `types.py`, `errors.py` | The generated client's support code |
| `openapi.json` | NOMAD's OpenAPI spec, operations named after NOMAD's route functions and tagged by router group |
| `routes.json` | Per route: group, name, method, path, status, NOMAD's declared scopes, login, body kind, binary reply |

Call routes through the SDK so the credential, scope policy, retries, and limits apply:
`client.rest.datasets.get_dataset("DS1")`, or, with static types,
`get_dataset.sync("DS1", client=client.rest.http_client)`.

Customize somewhere else:

- route policy the routes do not declare (retry-safe POSTs, size caps): `nomad_python_api/rest/overrides.py`;
- how calls are sent (credential, scopes, retries, limits): `nomad_python_api/rest/transport.py`;
- behaviour (paging, waiting, objects): the feature modules (`uploads.py`, `datasets.py`, ...)
  and `nomad_python_api/data/`.

Regenerate after changing the nomad-lab or openapi-python-client pin:

```
uv sync --group codegen
python tools/codegen/rest_generate.py          # write
python tools/codegen/rest_generate.py --check  # verify
```
