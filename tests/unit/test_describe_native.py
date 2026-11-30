from nomad.datamodel.metainfo import eln
from runschema.calculation import Energy

from nomad_python_api.data._metainfo import describe_quantity, describe_section


def test_native_section_description_uses_m_def():
    description = describe_section(eln.ELNSample.m_def)
    assert description.title == "ELNSample"
    assert any(name == "Quantities" for name, _ in description.groups)


def test_native_quantity_description_reports_unit():
    quantity = Energy.m_def.all_quantities["fermi"]
    description = describe_quantity(quantity)
    assert dict(description.facts)["unit"] == str(quantity.unit)
