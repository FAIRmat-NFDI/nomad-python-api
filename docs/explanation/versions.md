# Versions

The package's version is the version of NOMAD it fits: `nomad-python-api 2.0.2` is made for NOMAD
2.0.2. Pick the release that matches your deployment; `get_info.sync(client=client).version` tells you
which NOMAD a deployment runs.

```sh
pip install "nomad-python-api==2.0.2"      # for a NOMAD 2.0.2 deployment
```

## Why

The operations and models are taken from one NOMAD release (nomad-lab on PyPI). A route added,
renamed, or changed in another release does not match them, so the package states the release it
was built from instead of a version of its own.

| Release | When |
| --- | --- |
| `2.0.2` | The first release for NOMAD 2.0.2 |
| `2.0.2.post1`, `2.0.2.post2`, ... | Fixes to this package only, for the same NOMAD |
| `2.1.0` | A new NOMAD release |
