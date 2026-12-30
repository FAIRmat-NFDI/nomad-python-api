# Contributing

This guide covers how work is planned, committed, and reviewed in `nomad-python-api`. The detailed
rules for coding agents (exact checks, test conventions) are in [AGENTS.md](AGENTS.md).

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

Each commit does one task and passes the checks. This is the default commit message; for smaller
commits and fixes, it may not make sense to fill out all of these fields:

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

Keep pull requests narrow. Larger work can be split into *stacked* pull requests: each one targets the
branch of the one before, so its diff shows only its own step, and it is retargeted to `develop`
once the one before is merged.

## Tests

Tests run offline against a fake NOMAD deployment (`tests/fakes/`), except the live tests:

| Folder | What it checks | Runs by default |
| --- | --- | --- |
| `tests/unit/` | One module or feature at a time | Yes |
| `tests/docs/` | The code examples shown in the docs | Yes |
| `tests/live/` | Read-only calls to a real NOMAD deployment | Only with `NOMAD_TEST_PAT` set |

Run them with `uv run pytest`; live checks need a token, for example
`uv run --env-file .env pytest -m live`. CI does not run the live tests.

## Documentation

The docs site (`docs/`, built with MkDocs) is written for NOMAD users, and organised according to the [Diátaxis](https://diataxis.fr) framework:

| Section | Answers | Example |
| --- | --- | --- |
| Tutorials | "Teach me": a first result, step by step | Find materials and download their files |
| How-to guides | "How do I...": one task each | Page through search results |
| Reference | "What exactly is...": every public name | Rendered from docstrings by mkdocstrings |
| Explanation | "Why...": background and design | How a call is retried |

Code examples are not typed into the docs pages. Each one is a test in `tests/docs/`, and the page
includes it from there. CI runs those tests, so an example that stops working fails the checks.

The docs site is published to GitHub Pages from `develop`.

## Checks

CI runs the tests, lint and format checks, type checks, the package build, and a strict docs build
on Python 3.11 to 3.14. [AGENTS.md](AGENTS.md) lists the exact commands to run them locally.

## Versions

The package's version is the version of `nomad-lab` it targets on PyPI, so users can tell at a glance
which NOMAD a release fits:

| `nomad-lab` pin | Package version | When |
| --- | --- | --- |
| `nomad-lab[infrastructure]==2.0.1` | `2.0.1` | The first release for NOMAD 2.0.1 |
| `nomad-lab[infrastructure]==2.0.1` | `2.0.1.post1`, `2.0.1.post2`, ... | Fixes to this package only, for the same NOMAD |
| `nomad-lab[infrastructure]==2.1.0` | `2.1.0` | A new NOMAD release |

To move to a new NOMAD release:

1. Change the pin and `version` in `pyproject.toml`.
2. Run `uv lock`, then `uv run python tools/rest_wrap.py sync` to regenerate the operations.
3. Commit all of it together.

`tests/unit/test_package.py` fails when the version, the pin, the installed `nomad-lab`, and the
generated operations disagree.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
