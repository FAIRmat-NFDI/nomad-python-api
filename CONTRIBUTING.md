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

## Checks before every commit

```sh
uv run pytest tests/unit tests/docs -q          # offline tests and doc examples
uv run ruff check src tests                      # lint
uv run mypy --strict <changed files>             # types
```

Before a pull request, also run `uv run --group docs mkdocs build --strict`,
`uv lock --check`, and `uv build`. Read-only live checks against NOMAD Central are marked `live` and
need `NOMAD_TEST_PAT`.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
