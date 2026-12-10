# Generated: do not edit

Every file in this folder is written by `tools/codegen/rest_manifest.py` from the routes of the
pinned nomad-lab (2.0.1). Edits here are lost on the next regeneration, and the drift test
(`tests/unit/test_rest_layer.py`) fails while the files differ from what the generator writes.

| File | What it is |
| --- | --- |
| `manifest.json` | One record per NOMAD route: group, name, method, path, parameters, body, response, scopes |
| `api.pyi` | Static types for `client.rest` (NOMAD's own model classes) |
| `api.py` | Runtime alias of the dynamic client that `api.pyi` describes |

Customize somewhere else:

- route policy the routes do not declare (retry-safe POSTs, size caps, typed errors):
  `nomad_python_api/rest/overrides.py`;
- behaviour (paging, waiting, objects): the feature modules (`uploads.py`, `datasets.py`, ...)
  and `nomad_python_api/data/`.

Regenerate after changing the nomad-lab pin:

```
python tools/codegen/rest_manifest.py          # write
python tools/codegen/rest_manifest.py --check  # verify
```
