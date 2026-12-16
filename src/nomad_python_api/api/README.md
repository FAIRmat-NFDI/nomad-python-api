# Generated: do not edit

Written by `tools/rest_wrap.py sync` from nomad-lab 2.0.1: 104 operations in 17 router
groups, in openapi-python-client's layout. Edits are lost on the next sync, and
`tools/rest_wrap.py sync --check` (run in CI) fails while the files differ from what the tool writes.

Each `api/<group>/<operation>.py` has `sync(...)` (NOMAD's model) and `sync_detailed(...)`
(`Response[...]` with the status code and headers), and takes the client as `client=`:

```python
from nomad_python_api.api.datasets import get_dataset

get_dataset.sync("DS1", client=client)  # DatasetResponse
```

Change the tool (`tools/rest_wrap.py`) or its overrides (`tools/rest_wrap.toml`), never these
files.
