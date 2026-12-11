# NOMAD Python API

A Python SDK for the [NOMAD](https://nomad-lab.eu) REST API, for NOMAD Central and NOMAD Oasis
deployments.

!!! note "Work in progress"
    The SDK is being rebuilt step by step. Guides are added here as each feature lands.

```mermaid
flowchart LR
    Code["Your code"] --> SDK["nomad_python_api"]
    SDK -->|HTTPS| NOMAD["NOMAD REST API<br/>Central or Oasis"]
```

## Building these docs

```sh
uv run --group docs mkdocs serve       # live preview at http://127.0.0.1:8000
uv run --group docs mkdocs build       # static site in site/
```

Pages are Markdown files in `docs/`. Code examples come from tested files in `tests/docs/`,
included with snippet markers (`--8<--`), so every example shown here has been run.
