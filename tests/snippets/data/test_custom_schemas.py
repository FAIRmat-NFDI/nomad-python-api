"""Executable examples for native stored and local NOMAD schemas."""

import numpy as np
from nomad.datamodel.data import EntryData
from nomad.metainfo import MSection, Package, Quantity, Section

from nomad_python_api.data._schemas import definitions_document


class LabSample(EntryData):
    """A local native Metainfo class, as an Oasis plugin would distribute it."""

    m_def = Section(description="A sample defined with NOMAD Metainfo.")
    sample_id = Quantity(type=str)
    mass = Quantity(type=np.float64, unit="milligram")


def test_native_schema_class(capsys):
    # --8<-- [start:custom_native]
    from nomad_python_api import units as u

    sample = LabSample(sample_id="sample-001", mass=12.5)

    print(isinstance(sample, MSection))
    print(sample.sample_id)
    print(sample.mass.to(u.gram))
    print(sample.m_def.qualified_name())
    # --8<-- [end:custom_native]

    assert capsys.readouterr().out.splitlines()[:3] == ["True", "sample-001", "0.0125 gram"]


def test_schema_package_round_trip():
    # --8<-- [start:custom_package]
    document = definitions_document([LabSample], "laboratory")
    package = Package.m_from_dict(document)
    sample_definition = package.section_definitions[0]

    print(sample_definition.name)
    print(sample_definition.all_quantities["mass"].unit)
    # --8<-- [end:custom_package]

    assert sample_definition.name == "LabSample"
    assert str(sample_definition.all_quantities["mass"].unit) == "milligram"


def test_unknown_oasis_schema_is_explicit_mapping(client):
    # --8<-- [start:custom_unknown]
    data = client.data.entry("E_sample").data

    if isinstance(data, dict):
        print(data.get("sample_id"))
        print("Install the Oasis plugin wheel for native Python types.")
    else:
        print(type(data).__name__)
    # --8<-- [end:custom_unknown]

    assert isinstance(data, (dict, MSection))
