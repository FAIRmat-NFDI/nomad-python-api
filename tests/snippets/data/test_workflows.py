"""Executable workflow examples with native references."""

from nomad.metainfo import MProxy

from nomad_python_api.data import Entry


def test_native_workflow(client, capsys):
    # --8<-- [start:workflow_native]
    workflow = Entry("E_workflow", client=client).workflow2

    print(workflow.name)
    for task in workflow.tasks:
        if isinstance(task.section, MProxy):
            print(task.name, task.section.m_proxy_value)
    # --8<-- [end:workflow_native]

    assert capsys.readouterr().out


def test_workflow_graph(client):
    # --8<-- [start:workflow_graph]
    graph = Entry("E_workflow", client=client).workflow_graph(max_depth=2)

    for node in graph.walk():
        print(node.depth, node.name, node.state)
    # --8<-- [end:workflow_graph]

    assert graph.walk()
