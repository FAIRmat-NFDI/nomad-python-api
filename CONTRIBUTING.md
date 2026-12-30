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
    PR --> R["Review"] --> M["Squash merge<br/>into develop"]
    M -.->|"release/vX.Y.Z"| Main["main"]
```

An issue describes one piece of work that lands as one pull request. Its sub-issues split it into
steps, and commits reference the sub-issue they belong to.

## Branches

The branching model is the one of pynxtools and the core NOMAD packages (see the
[pynxtools development guide](https://github.com/FAIRmat-NFDI/pynxtools/blob/develop/docs/tutorial/contributing.md)):

| Branch | Role |
| --- | --- |
| `develop` | Default branch. Every feature and fix pull request targets it. |
| `main` | Released versions only. Only `release/*` branches are merged here. |
| `release/vX.Y.Z` | Temporary release branch: from `develop` for a major or minor release, from `main` for a patch release. Merged into `main`. |
| `sync/vX.Y.Z` | Temporary branch that brings a release from `main` back into `develop`. |
| `dev/feat/<name>`, `dev/fix/<name>` | Feature and fix branches, from `develop`. |

Each pair of branches uses one merge method:

| From | Into | Merge method |
| --- | --- | --- |
| Feature or fix branch | `develop` | Squash |
| `develop` | `release/vX.Y.Z` | Cherry-pick (patch release only) |
| `release/vX.Y.Z` | `main` | Merge commit |
| `sync/vX.Y.Z` | `develop` | Fast-forward push by a repo admin |

Squash merges give one commit per pull request on `develop`, so a patch release can pick a change
as a single commit.

`dev/deprecated` and the `archive/*` tags keep the earlier work. Don't commit to them.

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
example snippets, test evidence, a suggested review order, and API changes. Pull requests into
`develop` are squash-merged; the commits of a pull request stay readable in the pull request.

Keep pull requests narrow. Larger work can be split into *stacked* pull requests: each one targets the
branch of the one before, so its diff shows only its own step, and it is retargeted to `develop`
once the one before is merged.

## Tests

Tests run offline against a fake NOMAD deployment (`tests/fixtures/`), except the integration tests:

| Folder | What it checks | Runs by default |
| --- | --- | --- |
| `tests/unit/` | One module or feature at a time | Yes |
| `tests/docs/` | The code examples shown in the docs | Yes |
| `tests/integration/` | Read-only calls to a real NOMAD deployment | Only with `NOMAD_TEST_PAT` set |

Run them with `uv run pytest`; integration tests need a token, for example
`uv run --env-file .env pytest -m integration`. CI does not run the integration tests.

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

The docs site is published to GitHub Pages from `develop`, as a single version. It uses the theme
of the [NOMAD documentation](https://github.com/FAIRmat-NFDI/nomad-docs): `docs/stylesheets/extra.css`,
the logo in `overrides/.icons/`, and the favicon are copied from there.

## Checks

CI runs the tests, lint and format checks, type checks, the package build, and a strict docs build
on Python 3.11 to 3.14. [AGENTS.md](AGENTS.md) lists the exact commands to run them locally.

## Versions

The package's version is the version of `nomad-lab` it targets on PyPI, so users can tell at a glance
which NOMAD a release fits:

| `nomad-lab` pin | Package version | When |
| --- | --- | --- |
| `nomad-lab[infrastructure]==2.0.2` | `2.0.2` | The first release for NOMAD 2.0.2 |
| `nomad-lab[infrastructure]==2.0.2` | `2.0.2.post1`, `2.0.2.post2`, ... | Fixes to this package only, for the same NOMAD |
| `nomad-lab[infrastructure]==2.1.0` | `2.1.0` | A new NOMAD release |

To move to a new NOMAD release:

1. Change the pin and `version` in `pyproject.toml`.
2. Run `uv lock`, then `uv run python tools/rest_wrap.py sync` to regenerate the operations.
3. Commit all of it together.

`tests/unit/test_package.py` fails when the version, the pin, the installed `nomad-lab`, and the
generated operations disagree.

## Releases

There are two kinds of release:

- **Release for a NOMAD release** (`vX.Y.Z`, the `nomad-lab` version it targets): everything on
  `develop`. The release branch is created from `develop`.
- **Fix release** (`vX.Y.Z.postN`): selected fixes to this package only, for the same NOMAD. The
  release branch is created from `main`, which holds the last release, and the fixes are
  cherry-picked from `develop`.

The steps:

1. Create `release/vX.Y.Z`, from `develop` (NOMAD release) or from `main` (fix release). For a fix,
   list the changes not yet on `main` with
   `git log --reverse --no-merges --cherry-pick --right-only --format='%h %s' origin/main...origin/develop`
   and cherry-pick the selected ones with `git cherry-pick -x`.
2. Check that `version` in `pyproject.toml` is the release's version (see [Versions](#versions)),
   and commit any change on the release branch.
3. Push the release branch, and open a pull request from it into `main` that lists the pull
   requests the release contains.
4. Create a GitHub release with the tag `vX.Y.Z`, targeting `release/vX.Y.Z`.
5. Once CI passes, merge the pull request into `main` with a merge commit.
6. Bring the release back into `develop`: create `sync/vX.Y.Z` from `develop`, merge `main` into it
   with the message `Merge vX.Y.Z into develop`, and open a pull request into `develop`. When the
   checks pass, a repo admin fast-forwards `develop` to it
   (`git push origin origin/sync/vX.Y.Z:refs/heads/develop`) instead of merging it in the GitHub UI.
7. Delete the `release/vX.Y.Z` and `sync/vX.Y.Z` branches.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
