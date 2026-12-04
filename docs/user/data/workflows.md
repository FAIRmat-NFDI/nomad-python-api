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

The same information has several representations:

=== "Readable text"

    ```python
    print(project.workflows)
    ```

    Best for notebooks, logs, and a quick scientific overview.

=== "Mermaid diagram"

    ```python
    print(project.workflows.to_mermaid())
    ```

    Best for reports and documentation.

=== "Structured dictionary"

    ```python
    summary = project.workflows.to_dict()
    ```

    Best for JSON export or further visualization. None of these overview forms loads
    systems, methods, or calculation payloads.

The same summary can therefore be exported without archive payloads:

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

Use the contextual workflow view to inspect one task and follow its inputs or outputs.
`target` resolves lazily and then reuses that target on repeated access:

```python
--8<-- "tests/snippets/data/test_explore.py:workflow_target"
```

The following forms resolve the same workflow link:

=== "Property (recommended)"

    ```python
    target = input_link.target
    ```

    Best during interactive traversal.

=== "Explicit link method"

    ```python
    target = input_link.resolve()
    ```

    Best when a function receives a `LinkView` and wants to make the I/O boundary
    obvious.

=== "Universal resolver"

    ```python
    target = client.data.resolve(input_link)
    ```

    Best in generic code that also accepts native references and portable locators.

For an overview across entries, the SDK provides a bounded graph helper on `Entry`:

```python
--8<-- "tests/snippets/data/test_workflows.py:workflow_graph"
```

`max_depth` and `max_nodes` protect notebooks and HPC processes from cycles and very
large graphs. Nodes report `ok`, `inaccessible`, `truncated`, `cycle`, or `repeated`.
The helper batches each graph level to reduce redundant archive requests.

| Need | Prefer |
| --- | --- |
| One project summary | `project.workflows` |
| Native task schema and exact values | `entry.workflow2` |
| Convenient predecessor/successor traversal | `entry.workflow_view()` |
| One resolved input/output | `link.target` |
| Bounded cross-entry graph | `entry.workflow_graph(...)` |
| Raw advanced Metainfo behavior | Native `workflow2` sections and references |
