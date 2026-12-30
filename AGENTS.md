# AGENTS.md

Rules for coding agents working in this repository. The human-oriented process (issues, branches,
commit messages, pull requests) is in [CONTRIBUTING.md](CONTRIBUTING.md); follow it as well.

## Checks before every commit

Every commit must pass these, the same checks CI runs (`.github/workflows/ci.yml`, `docs.yml`).
The development tools are the `dev` extra and the docs tools the `docs` extra; without uv,
`pip install -e ".[dev,docs]"` installs both.

```sh
uv sync --extra dev                                     # once, and after dependency changes
uv run pytest -q                                        # unit tests and doc examples; integration tests skip
uv run ruff check . && uv run ruff format --check .     # lint and format
uv run ty check                                         # types; settings in pyproject.toml
uv run python tools/rest_wrap.py sync --check           # generated operations are current
uv lock --check && uv build                             # lockfile and package
uv run --python 3.12 --extra docs mkdocs build --strict        # docs site
```

## Code style

- ruff uses nomad-FAIR's rules and style: single quotes, lines wrapped at 88, sorted imports.
- Every Python file starts with nomad-FAIR's SPDX header (ruff's `CPY001` checks it):

  ```python
  # SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
  #
  # SPDX-License-Identifier: Apache-2.0
  ```

- Fix what ruff reports instead of adding ignores. The few per-file ignores in `pyproject.toml`
  say why they exist.

## Tests

- `tests/unit/` mirrors `src/`: one test file per module or feature.
- Use the `fake_nomad` fixture and register only the routes the test needs:

  ```python
  def test_reads_a_dataset(fake_nomad):
      fake_nomad.route(
          'GET',
          '/datasets/{dataset_id}',
          lambda request, dataset_id: {'dataset_id': dataset_id},
      )
      ...
      assert fake_nomad.last.method == 'GET'
  ```

- Use `fixtures.nomad_info(**fields)` for `GET /info` replies, so they keep every field NOMAD requires.
- Use `fixtures.fake_client(fake_nomad, **options)` for a `NomadClient` whose requests go to the fake
  (token `"test-token"` unless `credential=` is given), and `fixtures.fake_pipeline(fake_nomad)` (or
  the `pipeline` fixture) for the bare request pipeline.
- `tests/unit/tools/` covers the developer scripts; the guides' sample data is in
  `tests/fixtures/samples.py`.
- `{name}` in a fake route matches one path segment; `{name:path}` matches the rest, as in NOMAD.
- Retries never wait in tests: the `no_sleep` fixture records the delays instead.
- Tests in `tests/docs/` are marked `docs`, and tests in `tests/integration/` are marked
  `integration`, automatically.

## Integration tests

- They run only when `NOMAD_TEST_PAT` is set; `NOMAD_TEST_URL` picks the deployment (default:
  NOMAD Central).
- They only read: never create, edit, or delete anything on the deployment.
- Keep each test to a few small requests, and never print or log tokens or private payloads.

## Where code goes

- A new error: subclass the closest base in `errors.py` (`HttpResponseError`,
  `WriteOutcomeUnknownError`, ...), set its `guidance`, and add it to `__all__`.
- Shared HTTP behaviour goes in `_core/`, never in an operation. Nothing else talks to HTTP:
  calls to an identity service (sign-in, renewal, discovery) go through `_core/identity.py`.
- The request pipeline sends `Accept-Encoding: identity` and refuses compressed bodies, and never
  merges a borrowed `http_client`'s default headers, cookies, auth, or params into NOMAD requests.
  Keep both rules.
- Errors carry the operation and status, never NOMAD's reply body or the underlying httpx error.

## rest-wrap

- `tools/rest_wrap.py` and `tools/rest_wrap.toml` are documented in `docs/reference/rest-wrap.md`;
  update that page when the tool changes.
- A route's behaviour beyond what NOMAD declares (read-only POST, stream, size limit, reply type)
  goes in the overrides in `tools/rest_wrap.toml`, never in generated files.

## Docs

- A code example in the docs is a test in `tests/docs/`, between snippet markers; the page includes
  it with `--8<--`:

  ```python
  def test_get_a_dataset(central):
      central.route('GET', '/datasets/{dataset_id}', dataset)
      # --8<-- [start:get_dataset]
      ...  # the code the page shows
      # --8<-- [end:get_dataset]
      assert ...  # checks the page does not show
  ```

- Examples are written as a reader types them (`NomadClient()`, tokens from
  `os.environ["NOMAD_PAT"]`, never literals). The `central` fixture, or `serve(url)` for another
  deployment, answers every request with a fake, in an empty folder, with `NOMAD_PAT` set to a
  test token; a request to any other URL fails the test.
- Every page is listed in `nav:` in `mkdocs.yml`; `tests/unit/test_docs_site.py` checks it.
- `mkdocs build --strict` fails on broken links and anchors, missing snippets, and docstring
  warnings.
- Markdown follows the NOMAD documentation's markdownlint rules
  (`.github/workflows/configs/markdownlint.jsonc`); `docs.yml` also checks the web links.
- Document what exists. Don't describe planned features; add pages as features land.

## Secrets

- Never read, print, or commit `.env`. Integration test runs use `uv run --env-file .env ...`.
