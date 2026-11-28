import pytest

from nomad_python_api.data import Description
from nomad_python_api._describe import Row, first_sentence, preview
from nomad_python_api import units as u
from nomad_python_api.data import A, F
from nomad_python_api.models import eln, runschema
from nomad_python_api.models._definitions import _load_index, section_class


def test_first_sentence_keeps_abbreviations_and_shortens():
    assert first_sentence("Wall time, i.e. the real time. More text.") == "Wall time, i.e. the real time."
    assert first_sentence("One line\n  continues.\n\nSecond paragraph.") == "One line continues."
    assert first_sentence("x" * 50, 20) == "x" * 19 + "…"
    assert first_sentence("") == ""


def test_preview_shows_units_and_sizes():
    assert preview(u.Quantity(11.8, "mg")) == "11.8 mg"
    assert preview("a" * 60).endswith("…") and len(preview("a" * 60)) == 40
    assert preview({"a": 1, "b": 2}) == "{2 keys}" and preview(None) == ""


def test_description_text_markdown_and_data():
    d = Description("LabSample", "section", name="pkg.LabSample", text="A sample. Details.",
                    facts=(("extends", "EntryData"),),
                    groups=(("Quantities", (Row("mass", "float [mg]", text="The mass."), Row("id", "str"))),))
    text = str(d)
    assert text.splitlines()[:3] == ["LabSample (section) pkg.LabSample", "  A sample.", "  extends  EntryData"]
    assert "    mass  float [mg]  The mass." in text and repr(d) == text
    assert d.names == ["mass", "id"] and d.group("Quantities")[0].kind == "float [mg]"
    assert d.to_dict()["groups"]["Quantities"][1] == {"name": "id", "kind": "str"}
    assert "| mass | float [mg] | The mass. |" in d._repr_markdown_()
    with pytest.raises(KeyError, match="has no 'Values' table; it has Quantities"):
        d.group("Values")


def test_class_describe_lists_bases_quantities_and_subsections():
    d = eln.ELNSample.describe()
    assert (d.title, d.kind, d.name) == ("ELNSample", "section", "nomad.datamodel.metainfo.eln.ELNSample")
    assert dict(d.facts)["extends"].startswith("CompositeSystem, System, Entity")
    assert {r.name: r.kind for r in d.group("Subsections")}["elemental_composition"] == "ElementalComposition[]"
    assert {r.name: r.kind for r in d.group("Quantities")}["tags"] == "str[*]"
    assert eln.ELNSample.m_describe().names == d.names


def test_inherited_and_depth():
    own = runschema.Calculation.describe(inherited=False)
    assert set(own.names) < set(runschema.Calculation.describe().names)
    deep = eln.ELNSample.describe(depth=1)
    assert {c.title for c in deep.children} >= {"ElementalComposition", "ReadableIdentifiers"}
    with pytest.raises(ValueError, match="depth"):
        eln.ELNSample.describe(depth=-1)


def test_quantity_describe_has_type_unit_and_target():
    from nomad_python_api.models._definitions import QuantityDefinition

    d = QuantityDefinition("simulation", "reference", target="runschema.system.System").describe()
    assert dict(d.facts) == {"type": "reference", "references": "System"}
    energy = runschema.Energy._m_definition.all_quantities["fermi"].describe()
    assert dict(energy.facts) == {"type": "float", "unit": "joule"}


def test_no_generated_definition_uses_the_describe_names():
    for alias in _load_index():
        definition = section_class(alias)._m_definition
        assert not {"describe", "m_describe"} & (set(definition.quantities) | set(definition.sub_sections)), alias


def test_field_and_path_describe():
    elements = F.results.material.elements.describe()
    assert (elements.title, elements.kind) == ("results.material.elements", "search field")
    assert "allowed" in dict(elements.facts)
    material = F.results.material.describe()
    assert material.kind == "search fields" and "chemical_formula_hill" in material.names
    root = F.describe()
    assert root.title == "Entry metadata" and {"entry_type", "results", "upload_id"} <= set(root.names)
    energy = A.run.calculation.energy.total.value.describe()
    assert energy.title == "run.calculation.energy.total.value" and dict(energy.facts)["unit"] == "joule"
    workflow = A.workflow2.describe()
    assert dict(workflow.facts)["may also be"].startswith("BeyondDFT, ") and "in all)" in dict(workflow.facts)["may also be"]
