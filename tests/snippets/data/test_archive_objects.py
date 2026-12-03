"""Executable examples for native archive objects behind SDK entries."""

from nomad.metainfo import MSection

from nomad_python_api.data import Entry


def test_chain_native_objects(client, capsys):
    # --8<-- [start:objects_chain]
    from nomad_python_api import units as u

    entry = Entry("E_relax", client=client)
    calculation = entry.run[0].calculation[-1]
    node = client.data.context(calculation)

    print(isinstance(calculation, MSection))
    print(node.path)
    print(calculation.energy.total.value.to(u.eV))
    # --8<-- [end:objects_chain]

    output = capsys.readouterr().out
    assert "True" in output and "/run/0/calculation/1" in output


def test_native_reference(client):
    # --8<-- [start:objects_reference]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]
    reference = calculation.system_ref

    system = client.data.resolve(reference)
    print(client.data.context(system).path)
    # --8<-- [end:objects_reference]

    assert client.data.context(system).path.startswith("/run/0/system/")


def test_reference_search_stays_on_entry(client):
    # --8<-- [start:objects_referenced_by]
    entry = Entry("E_relax", client=client)
    system = entry.run[0].system[-1]
    query = client.data.context(system).referenced_by()

    print(query.as_rest_request())
    # --8<-- [end:objects_referenced_by]

    assert "and" in query.query


def test_context_locator(client):
    # --8<-- [start:objects_locator]
    from nomad_python_api.data import Entry, SectionLocator

    entry = Entry("E_relax", client=client)
    system = entry.run[0].system[-1]
    locator = client.data.context(system).locator

    print(locator.path)
    print(locator.definition)
    restored = client.data.resolve(locator)
    assert restored is system
    assert SectionLocator.model_validate_json(locator.model_dump_json()) == locator
    # --8<-- [end:objects_locator]


def test_exact_archive_path(client):
    # --8<-- [start:objects_at]
    from nomad_python_api import units as u
    from nomad_python_api.data import Entry

    entry = Entry("E_relax", client=client)
    energy = entry.at("#/run/0/calculation/1/energy/total/value")

    print(energy.to(u.eV))
    # --8<-- [end:objects_at]

    assert energy.to(u.eV).magnitude < 0


def test_find_named_sections(client):
    # --8<-- [start:objects_find]
    from nomad_python_api.data import Entry

    entry = Entry("E_relax", client=client)
    systems = entry.find("system", branches=("run",))

    for system in systems:
        print(system.m_path())
    # --8<-- [end:objects_find]

    assert systems
