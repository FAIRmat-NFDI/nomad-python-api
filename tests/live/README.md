# Live tests

Read-only checks against a real NOMAD deployment. They are marked `live` automatically and skipped
unless `NOMAD_TEST_PAT` is set.

| Variable | Meaning |
| --- | --- |
| `NOMAD_TEST_PAT` | A personal access token for the test account; read from the environment, never printed |
| `NOMAD_TEST_URL` | The API base URL (default: NOMAD Central) |

```sh
uv run --env-file .env pytest -m live
```

Rules: only read, never create, edit, or delete; keep each test to a few small requests; and never
log tokens or private payloads.
