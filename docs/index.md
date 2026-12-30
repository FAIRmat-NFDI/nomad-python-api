# NOMAD Python API

`nomad-python-api` lets you use [NOMAD](https://nomad-lab.eu) from Python, on NOMAD Central or on
your own NOMAD Oasis.

!!! note "Work in progress"
    The package is being rebuilt step by step; pages are added as each part lands.

The site follows [Diátaxis](https://diataxis.fr):

- **[Tutorials](tutorials/index.md)**: lessons that take you to a first result.
- **[How-to guides](how-to/index.md)**: recipes for one task each.
- **[Reference](reference/index.md)**: every public name, generated from the code.
- **[Explanation](explanation/index.md)**: background and design.

```mermaid
flowchart LR
    Code["Your script or notebook"] --> Pkg["nomad_python_api"]
    Pkg -->|HTTPS| NOMAD["NOMAD API<br/>Central or Oasis"]
```
