"""Executable ELN examples using NOMAD's own classes."""

from nomad.datamodel.metainfo.eln import ELNSample

from nomad_python_api.data import Entry


def test_builtin_eln_class():
    # --8<-- [start:eln_builtin]
    sample = ELNSample(name="Silicon wafer", lab_id="sample-001")

    print(sample.name)
    print(sample.lab_id)
    print(sample.m_def.qualified_name())
    # --8<-- [end:eln_builtin]

    assert sample.lab_id == "sample-001"


def test_deployment_eln_data(client):
    # --8<-- [start:eln_entry]
    data = Entry("E_sample", client=client).data

    if isinstance(data, dict):
        print(data.get("sample_id") or data.get("lab_id"))
    else:
        print(data.m_def.qualified_name())
    # --8<-- [end:eln_entry]

    assert data is not None
