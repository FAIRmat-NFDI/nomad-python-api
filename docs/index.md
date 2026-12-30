# NOMAD Python API

`nomad-python-api` lets you use [NOMAD](https://nomad-lab.eu) from Python: search entries,
download raw files and archives, and manage your datasets and uploads, on NOMAD Central or on
your own NOMAD Oasis.

```python
--8<-- "test_home.py:home"
```

Every NOMAD route is one Python function, and requests and replies are NOMAD's own data models,
so what you read here matches NOMAD's API documentation.

## Where to go

<div class="grid cards" markdown>

- **[Tutorials](tutorials/index.md)**: new here? Find materials and download their files, step
  by step.
- **[How-to guides](how-to/index.md)**: connect with a token or to an Oasis, search and page
  through results, download files, manage datasets, handle errors.
- **[Reference](reference/index.md)**: every operation, grouped as NOMAD groups its API, with
  parameters, replies, and required permissions.
- **[Explanation](explanation/index.md)**: how a call is sent, retried, and checked; where the
  operations come from; how versions work.

</div>

```mermaid
flowchart LR
    Code["Your script or notebook"] --> Pkg["nomad_python_api"]
    Pkg -->|HTTPS| NOMAD["NOMAD API<br/>Central or Oasis"]
```

!!! note "Work in progress"
    The package is being rebuilt step by step; pages are added as each part lands.
