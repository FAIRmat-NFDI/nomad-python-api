# Workflows

## Tasks { #tasks }

`entry.workflow2` is a native NOMAD workflow section. Tasks contain native section
references and retain the schema plugin's exact types.

```python
--8<-- "tests/snippets/data/test_workflows.py:workflow_native"
```

## Full graph { #full-graph }

Use `task.section.m_proxy_resolve()` to follow one reference. For an overview across
entries, the SDK provides a bounded graph helper on `Entry`:

```python
--8<-- "tests/snippets/data/test_workflows.py:workflow_graph"
```

`max_depth` and `max_nodes` protect notebooks and HPC processes from cycles and very
large graphs. Nodes report `ok`, `inaccessible`, `truncated`, `cycle`, or `repeated`.
The helper batches each graph level to reduce redundant archive requests.
