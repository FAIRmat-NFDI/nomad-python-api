# Load archive data

An entry's archive is large. Connected SDK entries cache complete top-level branches,
while narrow selections return a detached native `EntryArchive`.

## Connected branch { #read-part }

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_prefetch"
```

`entry.prefetch("run", "results")` performs one bounded request and merges complete
branches into `entry.archive.native`. Later access reuses them. Complete branches
avoid an ambiguous state where native `None` could mean either “absent” or “not loaded”.

## Narrow detached projection

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_project"
```

Use `entry.archive.project(A.run.calculation.energy)` when bandwidth matters and you
only need selected paths. The result is native but detached; accessing an omitted
field does not trigger another request.

| API | Connected | Completeness | Best for |
| --- | --- | --- | --- |
| `entry.run`, `entry.results` | Yes | Complete top-level branch | Interactive and repeated work |
| `entry.prefetch("run")` | Yes | Complete top-level branch | Avoiding later latency |
| `entry.prefetch("*")` | Yes | Complete archive | Small archives only |
| `entry.archive.project(A.… )` | No | Requested projection | HPC batches and narrow analysis |
| `client.entries.get_archive(...)` | No, raw response | Requested REST shape | REST-level control |

## Raw REST form

```python
--8<-- "tests/snippets/data/test_archive_data.py:archive_rest_json"
```

Archive responses retain the configured response-size and overall-deadline safeguards.
For bulk work, request only required branches and process pages incrementally.

## Schema package { #schema-package }

Stored schema packages are exposed through native `nomad.metainfo.Package` objects.

## Schema definitions { #schema }

Read `section.m_def` for the canonical native definition and its quantities,
subsections, bases, annotations, and qualified name.
