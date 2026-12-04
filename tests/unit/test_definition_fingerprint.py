"""The definition fingerprint: path-independent, and sensitive to what NOMAD's definition ID hashes."""

from nomad.datamodel.data import EntryData
from nomad.metainfo import MEnum, MSection, Package, Quantity, Reference, Section, SubSection

from nomad_python_api.data._identity import definition_fingerprint, structure_differences
from nomad_python_api.data._schemas import _field_differences


def _package(name: str, *classes: type) -> None:
    """Put classes into their own package, as a schema file or a generated module does."""
    package = Package(name=name)
    for cls in classes:
        package.section_definitions.append(cls.m_def)


def _sample(*, kind=("thin", "thick"), default=None, description="A sample.", unit="nm"):
    class Sample(EntryData):
        m_def = Section(description=description)
        sample_id = Quantity(type=str)
        thickness = Quantity(type=float, unit=unit, default=default)
        form = Quantity(type=MEnum(*kind))

    return Sample


def test_same_content_in_two_places_has_one_fingerprint():
    mine, stored = _sample(), _sample(description="Written in the schema file.")
    _package("notebook", mine)
    _package("his_py", stored)
    assert mine.m_def.definition_id != stored.m_def.definition_id   # NOMAD's ID includes the package path
    assert definition_fingerprint(mine) == definition_fingerprint(stored)


def test_enum_values_default_and_unit_change_the_fingerprint():
    base = definition_fingerprint(_sample())
    for changed in (_sample(kind=("thin", "thick", "film")), _sample(default=1.0), _sample(unit="um")):
        assert definition_fingerprint(changed) != base
    assert not _field_differences(_sample(kind=("thin", "thick", "film")), _sample())   # fields alone miss it
    assert structure_differences(_sample(kind=("thin", "thick", "film")), _sample()) == [
        'Sample.form.type_data: yours is ["film", "thick", "thin"], stored is ["thick", "thin"]']


def test_base_sections_and_reference_targets_count():
    def build(default):
        class Base(EntryData):
            temperature = Quantity(type=float, default=default)

        class Holder(MSection):
            label = Quantity(type=str, default=str(default))

        class Child(Base):
            holder = Quantity(type=Reference(Holder.m_def))

        return Child

    assert not _field_differences(build(1.0), build(2.0))       # same names and types everywhere
    assert definition_fingerprint(build(1.0)) != definition_fingerprint(build(2.0))
    assert definition_fingerprint(build(1.0)) == definition_fingerprint(build(1.0))


def test_installed_bases_are_named_not_expanded():
    from nomad_python_api.data._identity import definition_structure

    assert definition_structure(_sample())["base_sections"] == [{"class": "nomad.datamodel.data.EntryData"}]


def test_nested_sections_with_the_same_name_are_compared_separately():
    def build(first, second):
        class Run(EntryData):
            class Step(MSection):
                value = Quantity(type=first)

            class Other(MSection):
                class Step(MSection):
                    value = Quantity(type=second)

                step = SubSection(sub_section=Step)

            step = SubSection(sub_section=Step)
            other = SubSection(sub_section=Other)

        return Run

    problems = _field_differences(build(str, str), build(str, int))
    assert problems and all("other.step.value" in problem for problem in problems)


def test_self_references_terminate():
    class Node(EntryData):
        label = Quantity(type=str)

    Node.m_def.sub_sections.append(SubSection(name="child", sub_section=Node.m_def))
    assert len(definition_fingerprint(Node)) == 40
