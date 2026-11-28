"""CI-tested examples for "Workflows"."""

import pytest

from nomad_python_api.data import Entry

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:wf_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entry
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:wf_setup]
    with client:
        yield client
    capsys.readouterr()


# ── the workflow of one entry ──────────────────────────────────────────────────
def test_single_entry(client, capsys):
    # --8<-- [start:wf_single]
    workflow = Entry("E_relax", client=client).workflow2
    print(workflow.m_def, "|", workflow.name)
    for item in workflow.inputs:
        print("input: ", item.name, "→", item.section.resolve().m_path())
    for item in workflow.outputs:
        print("output:", item.name, "→", item.section.resolve().m_path())
    # --8<-- [end:wf_single]
    assert lines(capsys) == ["simulationworkflowschema.GeometryOptimization | Geometry optimization",
                             "input:  Input structure → /run/0/system/0",
                             "output: Output calculation → /run/0/calculation/1"]


def test_single_entry_values(client, capsys):
    # --8<-- [start:wf_single_values]
    workflow = Entry("E_relax", client=client).workflow2
    final = workflow.outputs[0].section.resolve()             # the output calculation
    print(f"{final.energy.total.value.eV:.4f} eV after {workflow.results.optimization_steps} steps")
    # --8<-- [end:wf_single_values]
    assert lines(capsys) == ["-10.8003 eV after 2 steps"]


# ── a workflow across entries ──────────────────────────────────────────────────
def test_tasks(client, capsys):
    # --8<-- [start:wf_tasks]
    workflow = Entry("E_workflow", client=client).workflow2
    print(workflow.name)
    for number, task in enumerate(workflow.tasks, start=1):
        target = task.task.resolve()                          # the task's own workflow, in another entry
        print(f"{number}. {task.name}: {target.m_def} in entry {target.m_entry.id}")
    # --8<-- [end:wf_tasks]
    assert lines(capsys) == ["Si relaxation and density of states",
                             "1. Geometry optimization: simulationworkflowschema.GeometryOptimization in entry E_relax",
                             "2. Density of states: simulationworkflowschema.SinglePoint in entry E_dos"]


def test_links(client, capsys):
    # --8<-- [start:wf_links]
    workflow = Entry("E_workflow", client=client).workflow2
    for task in workflow.tasks:
        for item in task.inputs:
            section = item.section.resolve()
            print(f"{task.name:22} in  {item.name:18} {section.m_entry.id}:{section.m_path()}")
        for item in task.outputs:
            section = item.section.resolve()
            print(f"{task.name:22} out {item.name:18} {section.m_entry.id}:{section.m_path()}")
    # --8<-- [end:wf_links]
    assert lines(capsys) == [
        "Geometry optimization  in  Input structure    E_relax:/run/0/system/0",
        "Geometry optimization  out Relaxed structure  E_relax:/run/0/system/1",
        "Density of states      in  Relaxed structure  E_relax:/run/0/system/1",
        "Density of states      out Density of states  E_dos:/run/0/calculation/0",
    ]


def test_chain_check(client, capsys):
    # --8<-- [start:wf_chain_check]
    relax_task, dos_task = Entry("E_workflow", client=client).workflow2.tasks
    produced = relax_task.outputs[0].section.resolve()
    consumed = dos_task.inputs[0].section.resolve()
    print("the DOS starts from the relaxed structure:", produced == consumed)
    # --8<-- [end:wf_chain_check]
    assert lines(capsys) == ["the DOS starts from the relaxed structure: True"]


def test_results_through_workflow(client, capsys):
    # --8<-- [start:wf_results]
    workflow = Entry("E_workflow", client=client).workflow2
    dos_calculation = workflow.outputs[0].section.resolve()
    structure = workflow.inputs[0].section.resolve()
    print(f"band gap {dos_calculation.band_gap[0].value.eV:.2f} eV for",
          "".join(structure.atoms.labels), "from", structure.m_entry.project.id)
    # --8<-- [end:wf_results]
    assert lines(capsys) == ["band gap 0.60 eV for SiSi from UP1"]


def test_reference_forms(client, capsys):
    # --8<-- [start:wf_reference_forms]
    workflow = Entry("E_workflow", client=client).workflow2
    print(workflow.tasks[0].task)                             # other project, by entry ID
    print(workflow.tasks[1].task)                             # same project, by mainfile
    print(Entry("E_relax", client=client).workflow2.inputs[0].section)    # same entry
    # --8<-- [end:wf_reference_forms]
    assert lines(capsys) == ["../uploads/UP1/archive/E_relax#/workflow2",
                             "../upload/archive/mainfile/dos/vasprun.xml#/workflow2",
                             "#/run/0/system/0"]


def test_graph(client, capsys):
    # --8<-- [start:wf_graph]
    def show(workflow, depth=0):
        print("  " * depth + f"{workflow.name} ({workflow.m_def.rsplit('.', 1)[-1]}, {workflow.m_entry.id})")
        for task in workflow.tasks if "tasks" in workflow else []:
            show(task.task.resolve(), depth + 1)

    show(Entry("E_workflow", client=client).workflow2)
    # --8<-- [end:wf_graph]
    assert lines(capsys) == ["Si relaxation and density of states (Workflow, E_workflow)",
                             "  Geometry optimization (GeometryOptimization, E_relax)",
                             "  Density of states (SinglePoint, E_dos)"]


def test_find_workflows(client, capsys):
    # --8<-- [start:wf_find]
    for metadata in client.entries.iter_query(owner="visible", query={"entry_type": "Workflow"},
                                              required={"include": ["entry_id"]}):
        workflow = Entry(metadata["entry_id"], client=client).workflow2
        print(metadata["entry_id"], workflow.name, len(workflow.tasks), "tasks")
    # --8<-- [end:wf_find]
    assert lines(capsys) == ["E_workflow Si relaxation and density of states 2 tasks"]


# ── graphs ─────────────────────────────────────────────────────────────────────
def test_full_graph(client, nomad_data, capsys):
    # --8<-- [start:wf_full_graph]
    graph = Entry("E_workflow", client=client).workflow_graph(max_depth=5)
    print(graph)
    print(repr(graph), "| archive requests:", graph.requests)
    # --8<-- [end:wf_full_graph]
    assert lines(capsys) == [
        "Si relaxation and density of states (Workflow, E_workflow)",
        "  Geometry optimization (GeometryOptimization, E_relax)",
        "  Density of states (SinglePoint, E_dos)",
        "<WorkflowGraph 'Si relaxation and density of states': 3 nodes, 0 not followed> | archive requests: 1",
    ]


def test_graph_nodes(client, capsys):
    # --8<-- [start:wf_graph_nodes]
    graph = Entry("E_workflow", client=client).workflow_graph()
    for node in graph.walk():
        print(f"{node.depth} {node.kind:22} {node.entry_id:11} in={node.inputs} out={node.outputs}")
    # --8<-- [end:wf_graph_nodes]
    assert lines(capsys) == [
        "0 Workflow               E_workflow  in=[('Input structure', 'E_relax:/run/0/system/0')] "
        "out=[('Density of states', 'dos/vasprun.xml:/run/0/calculation/0')]",
        "1 GeometryOptimization   E_relax     in=[('Input structure', 'E_relax:/run/0/system/0')] "
        "out=[('Output calculation', 'E_relax:/run/0/calculation/-1')]",
        "1 SinglePoint            E_dos       in=[('Input structure', 'E_dos:/run/0/system/0')] "
        "out=[('Output calculation', 'E_dos:/run/0/calculation/0')]",
    ]


def test_graph_depth(client, capsys):
    # --8<-- [start:wf_graph_depth]
    graph = Entry("E_workflow", client=client).workflow_graph(max_depth=0)
    print(graph)
    print([node.state for node in graph.problems])
    # --8<-- [end:wf_graph_depth]
    assert lines(capsys) == ["Si relaxation and density of states (Workflow, E_workflow)",
                             "  Geometry optimization (…, E_relax)  [truncated]",
                             "  Density of states (…, E_dos)  [truncated]", "['truncated', 'truncated']"]


def test_graph_mermaid(client, capsys):
    # --8<-- [start:wf_graph_mermaid]
    print(Entry("E_workflow", client=client).workflow_graph().to_mermaid())
    # --8<-- [end:wf_graph_mermaid]
    out = lines(capsys)
    assert out[0] == "flowchart LR" and 'n0["Si relaxation and density of states<br/>Workflow"]' in out[1]
    assert "    n0 --> n1" in out and "    n0 --> n2" in out
