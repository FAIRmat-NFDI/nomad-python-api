# Workflows

`workflow2` describes how a result was produced: its **inputs**, **outputs**, and, for
workflows made of several steps, its **tasks**. Inputs, outputs, and tasks are
references, so a workflow connects sections across entries and projects. With
the data objects you follow those links with `resolve()`.

The SDK reads workflows. Writing workflow files belongs to the separate
`nomad-workflow` library.

The examples use three entries:

| Entry | Project | Workflow |
| --- | --- | --- |
| `E_relax` | `UP1` | `GeometryOptimization`: one entry, inputs and outputs in its own archive |
| `E_dos` | `UPW` | `SinglePoint`: one static calculation |
| `E_workflow` | `UPW` | A custom `Workflow` linking the two: relax first, then compute the DOS |

```mermaid
flowchart LR
    input["E_relax<br/>run/0/system/0<br/>input structure"] --> relax["Task 1<br/>Geometry optimization<br/>(E_relax)"]
    relax --> relaxed["E_relax<br/>run/0/system/1<br/>relaxed structure"]
    relaxed --> dos["Task 2<br/>Density of states<br/>(E_dos)"]
    dos --> output["E_dos<br/>run/0/calculation/0<br/>DOS"]
```

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_workflows.py:wf_setup"
```

`E_workflow` comes from this file in project `UPW`; NOMAD turns it into an entry:

??? example "workflow.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_workflow/workflow.archive.yaml"
    ```

## The workflow of one entry { #single-entry }

Every simulation entry has a `workflow2` section that says what kind of calculation it
is. Its inputs and outputs point into the entry's own archive.

=== "Inputs and outputs"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_single"
    ```

    Prints:

    ```text
    simulationworkflowschema.GeometryOptimization | Geometry optimization
    input:  Input structure → /run/0/system/0
    output: Output calculation → /run/0/calculation/1
    ```

=== "Values of the output"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_single_values"
    ```

    Prints `-10.8003 eV after 2 steps`.

`m_def` names the workflow's type. For simulations it comes from
`simulationworkflowschema`, for example `SinglePoint`, `GeometryOptimization`,
`MolecularDynamics`, or `EquationOfState`.

## A workflow across entries { #tasks }

`E_workflow` has two tasks. Each task's `task` quantity references the workflow of the
entry that did the work.

=== "Tasks"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_tasks"
    ```

    Prints:

    ```text
    Si relaxation and density of states
    1. Geometry optimization: simulationworkflowschema.GeometryOptimization in entry E_relax
    2. Density of states: simulationworkflowschema.SinglePoint in entry E_dos
    ```

=== "Inputs and outputs of each task"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_links"
    ```

    Prints:

    ```text
    Geometry optimization  in  Input structure    E_relax:/run/0/system/0
    Geometry optimization  out Relaxed structure  E_relax:/run/0/system/1
    Density of states      in  Relaxed structure  E_relax:/run/0/system/1
    Density of states      out Density of states  E_dos:/run/0/calculation/0
    ```

=== "Check the chain"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_chain_check"
    ```

    Prints `the DOS starts from the relaxed structure: True`. Resolved sections compare
    equal when they are the same section of the same entry.

=== "Values through the workflow"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_results"
    ```

    Prints `band gap 0.60 eV for SiSi from UP1`: the output of task 2 and the input
    of task 1, read from two projects.

Each `resolve()` loads the referenced entry's section the first time it is needed.

## Walk a workflow graph { #graph }

Tasks can themselves be workflows with tasks. A short recursive function shows the
whole graph:

```python
--8<-- "tests/snippets/data/test_workflows.py:wf_graph"
```

The example prints:

```text
Si relaxation and density of states (Workflow, E_workflow)
  Geometry optimization (GeometryOptimization, E_relax)
  Density of states (SinglePoint, E_dos)
```

`"tasks" in workflow` checks whether a section has tasks without raising an error.

## The whole graph at once { #full-graph }

`entry.workflow_graph()` follows the tasks down to `max_depth` levels and returns a
graph. Entries of one level are read together in one archive request, and nothing
fails halfway: tasks that cannot be followed are kept and marked.

=== "Tree"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_full_graph"
    ```

    Prints the tree and `<WorkflowGraph 'Si relaxation and density of states': 3 nodes,
    0 not followed> | archive requests: 1`: both tasks' workflows came in one request.

=== "Nodes, inputs, outputs"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_graph_nodes"
    ```

    Prints each node with its depth, kind, entry, and the `(name, entry:path)` of its
    inputs and outputs, without reading the referenced sections.

=== "Depth limit"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_graph_depth"
    ```

    Prints the root with both tasks marked `[truncated]`.

=== "Diagram"

    ```python
    --8<-- "tests/snippets/data/test_workflows.py:wf_graph_mermaid"
    ```

    Prints a Mermaid flowchart of the tasks, inputs, and outputs, for notebooks or
    Markdown.

| `node.state` | Means |
| --- | --- |
| `ok` | Followed |
| `truncated` | Deeper than `max_depth`; not read |
| `inaccessible` | The entry does not exist or you cannot read it |
| `cycle` | The workflow contains itself; not followed again |
| `repeated` | Already in the graph through another task; not expanded twice |

`graph.problems` lists every node that was not followed.

## Find workflows { #find }

```python
--8<-- "tests/snippets/data/test_workflows.py:wf_find"
```

The example prints `E_workflow Si relaxation and density of states 2 tasks`.

## Reference forms { #reference-forms }

NOMAD writes references in several forms. `resolve()` understands all of them:

```python
--8<-- "tests/snippets/data/test_workflows.py:wf_reference_forms"
```

| Form | Points to |
| --- | --- |
| `#/run/0/system/0` | A section in the same entry |
| `../upload/archive/<entry_id>#/path` | An entry in the same project, by ID |
| `../upload/archive/mainfile/<path>#/path` | An entry in the same project, by its mainfile |
| `../uploads/<upload_id>/archive/<entry_id>#/path` | An entry in another project |
| `/uploads/<upload_id>/archive/<entry_id>#/path` | The same, as an absolute path |

`../upload/raw/<path>#…` points to a raw file, usually a schema definition; open it
with `project[path]` instead. Resolving needs read access to the referenced entry: an
unpublished entry of someone else raises `EntryNotFoundError`.
