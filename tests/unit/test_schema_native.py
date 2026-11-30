import numpy as np
from nomad.datamodel.data import EntryData
from nomad.metainfo import Package, Quantity, Section

from nomad_python_api import NomadClient
from nomad_python_api.data._schemas import _Package, definitions_document
from nomad_python_api.identity import BearerTokenCredential


class NativeSample(EntryData):
    m_def = Section(description="A schema declared with NOMAD Metainfo.")
    sample_id = Quantity(type=str)
    mass = Quantity(type=np.float64, unit="milligram")


def test_definition_document_round_trips_through_nomad():
    document = definitions_document([NativeSample], "lab")
    package = Package.m_from_dict(document)
    assert package.name == "lab"
    assert package.section_definitions[0].name == "NativeSample"
    assert str(package.section_definitions[0].all_quantities["mass"].unit) == "milligram"


def test_stored_package_uses_native_section_classes():
    with NomadClient(credential=BearerTokenCredential("token")) as client:
        wrapper = _Package(client.data, "UP1", "schema.archive.yaml", definitions_document([NativeSample], "lab"))
        cls = wrapper.section(0)
        assert cls.m_def is wrapper.native.section_definitions[0]
        assert cls(sample_id="S-1").sample_id == "S-1"
