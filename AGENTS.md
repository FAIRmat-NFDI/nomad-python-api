# AGENTS.md

Rules for coding agents working in this repository. The human-oriented process (issues, branches,
commit messages, pull requests) is in [CONTRIBUTING.md](CONTRIBUTING.md); follow it as well.

## Checks before every commit

Every commit must pass these, the same checks CI runs (`.github/workflows/ci.yml`, `docs.yml`).
The development tools are the `dev` extra and the docs tools the `docs` extra; without uv,
`pip install -e ".[dev,docs]"` installs both.

```sh
uv sync --extra dev                                     # once, and after dependency changes
uv run pytest -q                                        # unit tests and doc examples; live tests skip
uv run ruff check . && uv run ruff format --check .     # lint and format
uv run ty check                                         # types; settings in pyproject.toml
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

- Use `fakes.nomad_info(**fields)` for `GET /info` replies, so they keep every field NOMAD requires.
- Tests in `tests/docs/` are marked `docs`, and tests in `tests/live/` are marked `live`,
  automatically.

## Live tests

- They run only when `NOMAD_TEST_PAT` is set; `NOMAD_TEST_URL` picks the deployment (default:
  NOMAD Central).
- They only read: never create, edit, or delete anything on the deployment.
- Keep each test to a few small requests, and never print or log tokens or private payloads.

## Docs

- A code example in the docs is a test in `tests/docs/`, between snippet markers; the page includes
  it with `--8<--`:

  ```python
  def test_get_a_dataset(fake_nomad):
      # --8<-- [start:get_dataset]
      ...  # the code the page shows
      # --8<-- [end:get_dataset]
      assert ...  # checks the page does not show
  ```

- Examples read tokens from the environment (`os.environ["NOMAD_PAT"]`), never from literals.
- Every page is listed in `nav:` in `mkdocs.yml`; `tests/unit/test_docs_site.py` checks it.
- `mkdocs build --strict` fails on broken links, missing snippets, and docstring warnings.
- Document what exists. Don't describe planned features; add pages as features land.

## Secrets

- Never read, print, or commit `.env`. Live runs use `uv run --env-file .env ...`.
