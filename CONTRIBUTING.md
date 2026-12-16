# Contributing

This guide covers how work is planned, committed, and reviewed in `nomad-python-api`.

## How work flows

```mermaid
flowchart LR
    I["Issue<br/>(one pull request)"] --> S["Sub-issues<br/>(one or more commits each)"]
    S --> B["Branch dev/feat/&lt;name&gt;<br/>from develop"]
    B --> C["Commits, each green"]
    C --> PR["Pull request into develop"]
    PR --> R["Review"] --> M["Merge commit"]
    M -.->|release point| Main["main"]
```

An issue describes one piece of work that lands as one pull request. Its sub-issues split it into
steps, and commits reference the sub-issue they belong to.

## Branches

- `develop` is the default branch and receives every pull request.
- `main` receives `develop` at release points only.
- Feature branches are `dev/feat/<name>`, fix branches `dev/fix/<name>`.
- `dev/deprecated` and the `archive/*` tags keep the earlier work. Don't commit to them.

## Commits

Each commit does one task, passes the checks below, and explains itself:

```text
feat(rest): send generated calls through the request pipeline

What
- The change, in a few bullets.

Why
- The problem it solves or the need behind it.

How
- Design and patterns used; anything a reviewer should look at first.

Tests
- What was added or run, with results.

Refs #27
```

- The subject follows [Conventional Commits](https://www.conventionalcommits.org): `feat`, `fix`,
  `refactor`, `docs`, `test`, `ci`, `chore`, with the area in parentheses.
- Commits reference their sub-issue (`Refs #N`); the pull request closes the issue and its sub-issues.
- Never commit secrets: `.env` stays local, and examples read tokens from the environment.

## Pull requests

Use the template. It asks for what changed and where, how it works (with a diagram where it helps),
example snippets, test evidence, a suggested review order, and API changes. Pull requests are
merged with a merge commit, so the step-by-step history stays visible.

Keep pull requests narrow. Larger work is split into *stacked* pull requests: each one targets the
branch of the one before, so its diff shows only its own step, and it is retargeted to `develop`
once the one before is merged.

## Documentation

The docs site (`docs/`, built with MkDocs) is written for scientists using NOMAD, and organised by
[Diátaxis](https://diataxis.fr):

| Section | Answers | Example |
| --- | --- | --- |
| Tutorials | "Teach me": a first result, step by step | Find materials and download their files |
| How-to guides | "How do I...": one task each | Page through search results |
| Reference | "What exactly is...": every public name | Rendered from docstrings by mkdocstrings |
| Explanation | "Why...": background and design | How a call is retried |

- Every code example is a test in `tests/docs/`, included with `--8<--` markers (see that
  folder's README), so the docs only show code that runs.
- Every page is listed in `nav:` in `mkdocs.yml`; a unit test checks it.
- `mkdocs build --strict` fails on broken links, missing snippets, and docstring warnings.

## Checks before every commit

CI (`.github/workflows/ci.yml`) runs these on every push and pull request to `develop` and `main`,
on Python 3.10 and 3.12; run them locally first:

```sh
uv sync --group typing                                  # once, and after dependency changes
uv run pytest -q                                        # unit tests and doc examples; live tests skip
uv run ruff check . && uv run ruff format --check .     # lint and format
uv run mypy                                             # types; strict, settings in pyproject.toml
uv run python tools/rest_wrap.py sync --check           # generated operations are current
uv lock --check && uv build                             # lockfile and package
uv run --python 3.12 --only-group docs mkdocs build --strict   # docs site
```

Read-only live checks against NOMAD Central are marked `live` and need `NOMAD_TEST_PAT` (for
example `uv run --env-file .env pytest tests/live`); CI does not run them.

The docs site is published to GitHub Pages from `develop` (`.github/workflows/pages.yml`).

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
