# Tests

Every test runs offline against a fake NOMAD unless it is a *live* test. Folders decide what kind
of test a file is:

| Folder | Kind | Network | Runs by default |
| --- | --- | --- | --- |
| `unit/` | Behaviour of one module or feature, mirroring `src/` (`unit/core/`, `unit/api/`, ...); `unit/tools/` covers the developer scripts | No, uses `fakes/` | Yes |
| `docs/` | The runnable examples shown in the guides; marked `docs` | No, uses `fakes/` | Yes |
| `live/` | Read-only checks against a real NOMAD deployment; marked `live` | Yes | Only with `NOMAD_TEST_PAT` set |
| `fakes/` | The fake NOMAD deployment, a client and a pipeline wired to it, reply builders, and the guides' sample data (`samples.py`) | n/a | n/a |

```mermaid
flowchart LR
    Unit["unit/ and docs/ tests"] --> Pkg["nomad_python_api"]
    Pkg -->|"HTTP (mock transport)"| Fake["fakes.FakeNomad"]
    Live["live/ tests"] --> Pkg2["nomad_python_api"]
    Pkg2 -->|HTTPS, read-only| Central["NOMAD Central<br/>(or NOMAD_TEST_URL)"]
```

## Running them

```sh
uv run pytest                       # unit and docs tests (live tests are skipped)
uv run pytest tests/unit/api        # one area
uv run pytest -m docs               # only the guide examples
uv run --env-file .env pytest -m live   # live checks; needs NOMAD_TEST_PAT in .env
```

## Writing a test

- Use the `fake_nomad` fixture and register only the routes the test needs:

  ```python
  def test_reads_a_dataset(fake_nomad):
      fake_nomad.route("GET", "/datasets/{dataset_id}", lambda request, dataset_id: {"dataset_id": dataset_id})
      ...
      assert fake_nomad.last.method == "GET"
  ```

- Use `fakes.fake_client(fake_nomad, **options)` for a `NomadClient` whose requests go to the fake
  (token `"test-token"` unless `credential=` is given), and `fakes.fake_pipeline(...)` for the bare
  request pipeline.
- `{name}` in a fake route matches one path segment; `{name:path}` matches the rest, as in NOMAD.
- Use `fakes.nomad_info(**fields)` for `GET /info` replies, so they keep every field NOMAD requires.
- Retries never wait in tests: the `no_sleep` fixture records the delays instead.
- Live tests only read. They never create, edit, or delete anything on the deployment, and they
  never print tokens.
- A guide example lives in `docs/` between `# --8<-- [start:name]` and `# --8<-- [end:name]`
  markers, so the guide includes exactly the code that was tested. Examples are written as a
  reader types them (`NomadClient()`, tokens from `os.environ`): the `central` fixture, or
  `serve(url)` for another deployment, answers every request with a fake, and a request to any
  other URL fails the test.
