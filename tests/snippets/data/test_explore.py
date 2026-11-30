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
    system = calculation.system_ref.m_proxy_resolve()

    print(system.m_path())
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
