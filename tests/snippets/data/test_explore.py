"""Executable inspection examples for scientists."""

from nomad.metainfo import MSection

from nomad_python_api.data import Entry, F


def test_inspect_entry_data(client):
    # --8<-- [start:explore_data]
    entry = Entry("E_sample", client=client)
    data = entry.data

    if isinstance(data, MSection):
        print(data.m_def.qualified_name())
        print(data.sample_id)
    else:
        print(data)
    # --8<-- [end:explore_data]

    assert data is not None


def test_follow_native_reference(client):
    # --8<-- [start:explore_reference]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]
    system = client.data.resolve(calculation.system_ref)

    print(client.data.context(system).path)
    print(system.atoms.labels)
    # --8<-- [end:explore_reference]

    assert system.atoms.labels


def test_find_related_entries(client):
    # --8<-- [start:explore_related]
    source = Entry("E_relax", client=client)
    related = source.referenced_by(path="/run/0/system/0")

    print(related.as_rest_request())
    print(F.entry_id.path)
    # --8<-- [end:explore_related]

    assert "and" in related.query


def test_friendly_section_context(client, capsys):
    # --8<-- [start:section_context]
    entry = Entry("E_relax", client=client)  # Example label; real entry IDs are generated.
    calculation = entry.run[0].calculation[-1]
    node = client.data.context(calculation)

    print(node.path)
    print(node.model_name)
    print(node.parent.value.program.name)
    print(node.entry.id)
    print(node.project.id)
    print([child.value.m_def.name for child in node.children])
    # --8<-- [end:section_context]

    output = capsys.readouterr().out
    assert "/run/0/calculation/1" in output and "VASP" in output


def test_unified_reference_resolution(client, capsys):
    # --8<-- [start:unified_resolve]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]

    system = client.data.resolve(calculation.system_ref)
    method = client.data.resolve(calculation.method_ref)

    print(system.atoms.labels)
    print(method.m_def.name)
    # --8<-- [end:unified_resolve]

    assert capsys.readouterr().out.splitlines() == ["['Si', 'Si']", "Method"]


def test_workflow_target_property(client, capsys):
    # --8<-- [start:workflow_target]
    entry = Entry("E_workflow", client=client)
    task = entry.workflow_view().tasks[0]
    input_link = task.inputs[0]

    system = input_link.target

    print(input_link.name)
    print(system.atoms.labels)
    assert input_link.target is system  # Repeated access reuses the resolved object.
    # --8<-- [end:workflow_target]

    assert capsys.readouterr().out.splitlines() == ["Input structure", "['Si', 'Si']"]


def test_portable_context_reference(client, capsys):
    # --8<-- [start:portable_context]
    system = Entry("E_relax", client=client).run[0].system[-1]
    node = client.data.context(system)

    portable_reference = node.reference
    restored = client.data.resolve(portable_reference)

    print(portable_reference)
    print(restored.atoms.labels)
    assert restored is system
    # --8<-- [end:portable_context]

    assert "nomad:/uploads/UP1/archive/E_relax#/run/0/system/1" in capsys.readouterr().out


def test_hpc_reference_batch(client, capsys):
    # --8<-- [start:hpc_reference_batch]
    entry = Entry("E_relax", client=client)
    work_items = [client.data.context(system).reference for system in entry.run[0].system]

    # In a real HPC worker, create a fresh authenticated client in that process.
    for portable_reference in work_items:
        system = client.data.resolve(portable_reference)
        print(system.atoms.labels)
    # --8<-- [end:hpc_reference_batch]

    assert capsys.readouterr().out.splitlines() == ["['Si', 'Si']", "['Si', 'Si']"]


def test_context_reverse_lookup(client):
    # --8<-- [start:context_reverse]
    system = Entry("E_relax", client=client).run[0].system[-1]
    referring_entries = client.data.context(system).referenced_by()

    print(referring_entries.as_rest_request())
    # --8<-- [end:context_reverse]

    assert "entry_references" in str(referring_entries.as_rest_request())


def test_native_escape_hatch(client, capsys):
    # --8<-- [start:native_escape_hatch]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]

    # Advanced: native NOMAD Metainfo remains available when needed.
    print(calculation.m_path())
    print(calculation.m_parent.m_def.name)
    print(calculation.system_ref.m_proxy_resolve().m_def.name)
    # --8<-- [end:native_escape_hatch]

    assert capsys.readouterr().out.splitlines()[-2:] == ["Run", "System"]
