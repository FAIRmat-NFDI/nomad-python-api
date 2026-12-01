# Workflows

## Project overview { #project-overview }

For a quick scientist-facing view, use the project collection. It loads only entry
metadata and `workflow2`; it does not fetch systems, calculations, or large data:

```python
print(project.workflows)
```

The result is a compact text overview such as:

```text
Si relaxation and density of states: Geometry optimization -> Density of states
```

Use `entry.workflow_graph()` below when you need links, paths, states, or referenced
entries.

The same summary can be exported without archive payloads:

```python
print(project.workflows.to_mermaid())
summary = project.workflows.to_dict()
```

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
