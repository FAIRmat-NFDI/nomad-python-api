from datetime import datetime, timezone
from typing import Annotated, Literal

import pytest

from nomad_python_api import schema as schema_module
from nomad_python_api import units
from nomad_python_api.data import Section
from nomad_python_api.data._schemas import _Package, _type_of, definitions_document, stored_value
from nomad_python_api.models import data, eln, runschema
from nomad_python_api.schema import CustomSection, Ref, registered, unit
from nomad_python_api.units import Quantity


@pytest.fixture(autouse=True)
def fresh_registry():
    saved = dict(schema_module._REGISTRY)
    schema_module._REGISTRY.clear()
    yield
    schema_module._REGISTRY.clear()
    schema_module._REGISTRY.update(saved)


def test_declarations():
    class Peak(CustomSection):
        position: Annotated[Quantity, unit("degree")]
        count: int

    class Scan(CustomSection, data.EntryData, name="XRDScan"):
        """A scan."""

        method: Literal["XRD", "GIXRD"]
        when: datetime | None
        labels: list[str]
        peaks: list[Peak]
        best: Peak
        structure: Ref[runschema.System]
        energy: Annotated[float, unit("eV")]

    d = Scan._m_definition
    assert registered("XRDScan") is Scan and d.name == "XRDScan" and d.description == "A scan."
    q = d.quantities
    assert (q["method"].type, q["method"].values) == ("enum", ("XRD", "GIXRD"))
    assert q["when"].type == "datetime" and q["labels"].shape == ("*",)
    assert (q["structure"].type, q["structure"].target) == ("reference", "runschema.system.System")
    assert (q["energy"].type, q["energy"].unit) == ("float", "eV")
    assert d.sub_sections["peaks"].repeats and not d.sub_sections["best"].repeats
    assert issubclass(Scan, data.EntryData) and "datetime" not in d.all_quantities


def test_declaration_errors():
    with pytest.raises(TypeError, match="give the unit"):
        class A(CustomSection):
            mass: Quantity
    with pytest.raises(TypeError, match="unsupported annotation"):
        class B(CustomSection):
            mass: complex
    with pytest.raises(Exception):
        unit("not_a_unit")


def test_definitions_document():
    class Peak(CustomSection):
        position: Annotated[Quantity, unit("degree")]

    class Sample(CustomSection, data.EntryData):
        sample_id: str

    class Scan(CustomSection, data.EntryData):
        sample: Ref[Sample]
        peaks: list[Peak]
        when: datetime

    doc = definitions_document([Peak, Sample, Scan], "lab")
    peak, sample, scan = doc["section_definitions"]
    assert doc["name"] == "lab" and "base_sections" not in peak
    assert sample["base_sections"] == ["nomad.datamodel.data.EntryData"]
    types = {q["name"]: q["type"] for q in scan["quantities"]}
    assert types["sample"] == {"type_kind": "reference", "type_data": "#/definitions/section_definitions/1"}
    assert types["when"]["type_data"] == "nomad.metainfo.data_type.Datetime"
    assert scan["sub_sections"] == [{"name": "peaks", "sub_section": "#/definitions/section_definitions/0",
                                     "repeats": True}]
    assert peak["quantities"][0]["unit"] == "degree"
    with pytest.raises(ValueError, match="same call"):
        definitions_document([Scan], "lab")


def test_serialized_types_are_read_back():
    assert _type_of({"type": {"type_kind": "numpy", "type_data": "float64"}})[0] == "float"
    assert _type_of({"type": {"type_kind": "python", "type_data": "str"}})[0] == "str"
    assert _type_of({"type": "np.int32"})[0] == "int"
    assert _type_of({"type": {"type_kind": "enum", "type_data": ["a", "b"]}})[:2] == ("enum", ("a", "b"))
    assert _type_of({"type": {"type_kind": "custom", "type_data": "nomad.metainfo.data_type.Datetime"}})[0] == "datetime"
    assert _type_of({"type": {"type_kind": "reference", "type_data": "#/x"}}) == ("reference", (), "#/x")
    package = _Package(None, "UP1", "s.archive.json", {"section_definitions": {"A": {}, "B": {}}})
    assert package.index_of("/definitions/section_definitions/B") == 1 and package.index_of("/x/5") is None
    assert package.reference(0, relative_to="UP1") == "../upload/raw/s.archive.json#/definitions/section_definitions/0"
    assert package.reference(0).startswith("../uploads/UP1/raw/")


def test_stored_values_and_drafts():
    class Sample(CustomSection, data.EntryData):
        sample_id: str
        mass: Annotated[Quantity, unit("mg")]
        grade: Literal["A", "B"]
        when: datetime

    draft = Sample(sample_id="S1", mass=units.Quantity(0.0131, "g"), grade="A",
                   when=datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert draft._values == {"sample_id": "S1", "mass": pytest.approx(13.1), "grade": "A",
                             "when": "2026-01-01T00:00:00+00:00"}
    assert repr(draft) == "<Sample (new): sample_id, mass, grade, when>" and draft.mass.mg == pytest.approx(13.1)
    definition = Sample._m_definition
    with pytest.raises(AttributeError, match="has no quantity or subsection 'colour'"):
        stored_value(definition, "colour", "red")
    with pytest.raises(ValueError, match="not an allowed value"):
        stored_value(definition, "grade", "C")
    with pytest.raises(ValueError, match="has no unit"):
        stored_value(definition, "sample_id", units.Quantity(1, "mg"))
    from nomad_python_api.models import basesections

    reference = basesections.CompositeSystemReference._m_definition
    with pytest.raises(ValueError, match="stored in NOMAD"):
        stored_value(reference, "reference", Sample(sample_id="x"))      # a draft cannot be referenced
    builtin = eln.ELNSample(name="W", tags=["a"])
    assert builtin._values == {"name": "W", "tags": ["a"]} and isinstance(builtin, Section)


def test_repeating_subsections_need_lists():
    class Peak(CustomSection):
        intensity: float

    class Scan(CustomSection):
        peaks: list[Peak]

    with pytest.raises(TypeError, match="pass a list"):
        Scan(peaks=Peak(intensity=1.0))
    assert Scan(peaks=[Peak(intensity=1.0)])._values == {"peaks": [{"intensity": 1.0}]}
