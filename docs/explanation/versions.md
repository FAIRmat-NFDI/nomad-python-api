# Which NOMAD it works with

The package has a version number of its own; it does not follow NOMAD's. What ties it to NOMAD is
where its operations come from:

- **The operations and models are generated from `nomad-lab`**, NOMAD's own code. The release they
  were generated from is in `nomad_python_api.api.NOMAD_VERSION`.
- **A deployment running that release, or one with the same API, answers every operation** as the
  [reference](../reference/index.md) describes. `get_info.sync(client=client).version` tells you
  which NOMAD a deployment runs.
- **Installing the package installs `nomad-lab` with it**, any release from 2.0.1 on, because
  replies are parsed into NOMAD's own models.

## When NOMAD changes

The package follows nomad-FAIR, where NOMAD is developed: when NOMAD's API changes, the operations
are generated again from the new `nomad-lab`, and the next release of the package has them.
