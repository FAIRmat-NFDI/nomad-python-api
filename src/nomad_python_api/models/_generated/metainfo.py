"""Generated from NOMAD 2.0.1 by tools/codegen/generate.py. Do not edit."""

# ruff: noqa
# fmt: off
from __future__ import annotations

from datetime import datetime
from typing import Any

from ...data._archive import ArchiveReference, Section, SectionList
from ...units import Quantity
from .._definitions import QuantityDefinition as Q
from .._definitions import SectionDefinition as D
from .._definitions import SubSectionDefinition as S


class Definition(Section):
    """:class:`Definition` is the common base class for all metainfo definitions. All metainfo `definitions` (sections, quantities, subsections, packages, ...) share some common properties."""

    __slots__ = ()
    aliases: list[str]
    all_attributes: Any
    categories: list[ArchiveReference]
    deprecated: str
    description: str
    label: str
    links: list[str]
    more: dict[str, Any]
    name: str
    variable: bool
    attributes: SectionList
    _m_definition = D(
        "nomad.metainfo.metainfo.Definition",
        {"aliases": Q("aliases", "str", shape=('0..*',), description="A list of alternative names. For quantities and subsections these can be used to access the respective property with a different name from its containing section. Package aliases will be considered when resolving Python references, e.g.…"),
        "all_attributes": Q("all_attributes", "other", description="A virtual convenient property that provides all attributes as a dictionary from attribute name to attribute. This includes meta attributes (starting with m_) that are defined for all properties of the same kind (sub_section or quantity)."),
        "categories": Q("categories", "reference", shape=('0..*',), description="All metainfo definitions can be put into one or more `categories`. Categories allow to organize the definitions themselves. It is different from sections, which organize the data (e.g. quantity values) and not the definitions of data…"),
        "deprecated": Q("deprecated", "str", description="If set this definition is marked deprecated. The value should be a string that describes how to replace the deprecated definition."),
        "description": Q("description", "str", description="The description can be an arbitrary human-readable text that explains what a definition is about. For section definitions you do not have to set this manually as it will be derived from the classes doc string. Quantity and subsection…"),
        "label": Q("label", "str", description="Each `definition` can have an optional label. Label are like names, but do not have to adhere to the Python identifier syntax."),
        "links": Q("links", "str", shape=('0..*',), description="Each definition can be accompanied by a list of URLs. These should point to resources that further explain the definition."),
        "more": Q("more", "json", description="A dictionary that contains additional definition properties that are not part of the metainfo. Those can be passed as additional kwargs to definition constructors. The values must be JSON serializable."),
        "name": Q("name", "str", description="Each `definition` has a name. Names have to be valid Python identifier. They can contain letters, numbers and _, but must not start with a number. This also qualifies them as identifier in most storage formats, databases, makes them URL…"),
        "variable": Q("variable", "bool", description="A boolean that indicates this property has variable parts in its name. If this is set to true, all capital letters in the name can be replaced with arbitrary strings. However, variable names work similar to aliases and can be considered…")},
        {"attributes": S("attributes", "nomad.metainfo.metainfo.Attribute", True)},
        ":class:`Definition` is the common base class for all metainfo definitions. All metainfo `definitions` (sections, quantities, subsections, packages, ...) share some common properties.",
    )

Definition._m_definition.cls = Definition


class Property(Definition):
    """A common base-class for section properties: subsections and quantities."""

    __slots__ = ()
    _m_definition = D(
        "nomad.metainfo.metainfo.Property",
        {},
        {},
        "A common base-class for section properties: subsections and quantities.",
    )

Property._m_definition.cls = Property


class Quantity(Property):
    """To define quantities, instantiate :class:`Quantity` as a class attribute values in a `section classes`. The name of a quantity is automatically taken from its `section class` attribute. You can provide all other attributes to the…"""

    __slots__ = ()
    cached: bool
    default: Any
    derived: Any
    dimensionality: str
    flexible_unit: bool
    is_scalar: bool
    shape: list[Any]
    type: Any
    unit: Any
    use_full_storage: bool
    virtual: bool
    _m_definition = D(
        "nomad.metainfo.metainfo.Quantity",
        {"cached": Q("cached", "bool", description="A bool indicating that derived values should be cached unless the underlying section has changed."),
        "default": Q("default", "other"),
        "derived": Q("derived", "other", description="A Python callable that takes the containing section as input and outputs the value for this quantity. This quantity cannot be set directly, its value is only derived by the given callable. The callable is executed when this quantity is…"),
        "dimensionality": Q("dimensionality", "str"),
        "flexible_unit": Q("flexible_unit", "bool", description="A boolean to indicate if this quantity may have a unit that is not the default unit. In this case, the quantity will be stored in full storage mode as a `MQuantity`."),
        "is_scalar": Q("is_scalar", "bool"),
        "shape": Q("shape", "other", shape=('0..*',)),
        "type": Q("type", "other"),
        "unit": Q("unit", "other"),
        "use_full_storage": Q("use_full_storage", "bool", description="A derived boolean that indicates if this quantity should be stored in full storage mode. It will be set to True if `flexible_unit` is True, or `variable` is True, or it has attributes."),
        "virtual": Q("virtual", "bool", description="A boolean that determines if this quantity is virtual. Virtual quantities can be got/set like regular quantities, but their values are not (de-)serialized, hence never permanently stored.")},
        {},
        "To define quantities, instantiate :class:`Quantity` as a class attribute values in a `section classes`. The name of a quantity is automatically taken from its `section class` attribute. You can provide all other attributes to the…",
    )

Quantity._m_definition.cls = Quantity


class Attribute(Definition):
    """Attributes can be used to qualify all properties (subsections and quantities) with simple primitive values."""

    __slots__ = ()
    shape: list[Any]
    type: Any
    _m_definition = D(
        "nomad.metainfo.metainfo.Attribute",
        {"shape": Q("shape", "other", shape=('0..*',), description="The shape of the attribute. Need to be a list, similar to the shape of a quantity."),
        "type": Q("type", "other", description="The type of the attribute. Needs to be a primitive type that is a subclass of `Datatype`.")},
        {},
        "Attributes can be used to qualify all properties (subsections and quantities) with simple primitive values.",
    )

Attribute._m_definition.cls = Attribute


class Category(Definition):
    """Categories allow to organize metainfo definitions (not metainfo data like sections do) Each definition, including categories themselves, can belong to a set of categories. Categories therefore form a hierarchy of concepts that…"""

    __slots__ = ()
    _m_definition = D(
        "nomad.metainfo.metainfo.Category",
        {},
        {},
        "Categories allow to organize metainfo definitions (not metainfo data like sections do) Each definition, including categories themselves, can belong to a set of categories. Categories therefore form a hierarchy of concepts that…",
    )

Category._m_definition.cls = Category


class Package(Definition):
    """Packages organize metainfo definitions alongside Python modules Each Python module with metainfo Definition (explicitly or implicitly) has a member ``m_package`` with an instance of this class. Definitions (categories, sections) in…"""

    __slots__ = ()
    all_definitions: Any
    dependencies: Any
    category_definitions: SectionList
    section_definitions: SectionList
    _m_definition = D(
        "nomad.metainfo.metainfo.Package",
        {"all_definitions": Q("all_definitions", "other", description="A helper attribute that provides all section and category definitions by name and aliases."),
        "dependencies": Q("dependencies", "other", description="All packages that provide definitions needed by this package. Being 'needed' includes categories, base sections, and referenced definitions.")},
        {"category_definitions": S("category_definitions", "nomad.metainfo.metainfo.Category", True),
        "section_definitions": S("section_definitions", "nomad.metainfo.metainfo.Section", True)},
        "Packages organize metainfo definitions alongside Python modules Each Python module with metainfo Definition (explicitly or implicitly) has a member ``m_package`` with an instance of this class. Definitions (categories, sections) in…",
    )

Package._m_definition.cls = Package


class Section(Definition):
    """Instances of the class :class:`Section` are created by writing Python classes that extend :class:`MSection` like this:"""

    __slots__ = ()
    all_aliases: Any
    all_base_sections: Any
    all_inheriting_sections: Any
    all_inner_section_definitions: Any
    all_properties: Any
    all_quantities: Any
    all_sub_sections: Any
    all_sub_sections_by_section: Any
    base_sections: list[ArchiveReference]
    constraints: list[str]
    event_handlers: list[Any]
    extending_sections: list[ArchiveReference]
    extends_base_section: bool
    has_variable_names: Any
    inherited_sections: Any
    inheriting_sections: list[ArchiveReference]
    path: Any
    inner_section_definitions: SectionList
    quantities: SectionList
    sub_sections: SectionList
    _m_definition = D(
        "nomad.metainfo.metainfo.Section",
        {"all_aliases": Q("all_aliases", "other", description="A helper attribute that gives all aliases for all properties including inherited properties and properties form extending sections as a dictionary with aliases and the definitions."),
        "all_base_sections": Q("all_base_sections", "other", description="A helper attribute that gives direct and indirect base sections."),
        "all_inheriting_sections": Q("all_inheriting_sections", "other", description="A helper attribute that gives direct and indirect inheriting sections."),
        "all_inner_section_definitions": Q("all_inner_section_definitions", "other", description="A helper attribute that gives all inner_section_definitions including their aliases by name."),
        "all_properties": Q("all_properties", "other", description="A helper attribute that gives all properties (subsection and quantity) definitions including inherited properties and properties from extending sections as a dictionary with names and definitions."),
        "all_quantities": Q("all_quantities", "other", description="A helper attribute that gives all quantity definition including inherited ones and ones from extending sections as a dictionary that maps names (strings) to :class:`Quantity`."),
        "all_sub_sections": Q("all_sub_sections", "other", description="A helper attribute that gives all subsection definition including inherited ones and ones from extending sections as a dictionary that maps names (strings) to :class:`SubSection`."),
        "all_sub_sections_by_section": Q("all_sub_sections_by_section", "other", description="A helper attribute that gives all subsection definition including inherited ones and ones from extending sections as a dictionary that maps section classes (i.e. Python class objects) to lists of :class:`SubSection`."),
        "base_sections": Q("base_sections", "reference", shape=('0..*',)),
        "constraints": Q("constraints", "str", shape=('0..*',)),
        "event_handlers": Q("event_handlers", "other", shape=('0..*',), description="Event handler are functions that get called when the section data is changed. There are two types of events: ``set`` and ``add_sub_section``. The handler type is determined by the handler (i.e. function) name: ``on_set`` and…"),
        "extending_sections": Q("extending_sections", "reference", shape=('0..*',)),
        "extends_base_section": Q("extends_base_section", "bool"),
        "has_variable_names": Q("has_variable_names", "other"),
        "inherited_sections": Q("inherited_sections", "other", description="A helper attribute that gives direct and indirect base sections and extending sections including this section. These are all sections that this sections gets its properties from."),
        "inheriting_sections": Q("inheriting_sections", "reference", shape=('0..*',)),
        "path": Q("path", "other", description="Shortest path from a root section to this section. This is not the path in the metainfo schema (`m_path`) but an archive path in potential data.")},
        {"inner_section_definitions": S("inner_section_definitions", "nomad.metainfo.metainfo.Section", True),
        "quantities": S("quantities", "nomad.metainfo.metainfo.Quantity", True),
        "sub_sections": S("sub_sections", "nomad.metainfo.metainfo.SubSection", True)},
        "Instances of the class :class:`Section` are created by writing Python classes that extend :class:`MSection` like this:",
    )

Section._m_definition.cls = Section


class SubSection(Property):
    """Like quantities, subsections are defined in a `section class` as attributes of this class. Unlike quantities, each subsection definition becomes a property of the corresponding `section definition` (parent). A subsection definition…"""

    __slots__ = ()
    key_quantity: str
    repeats: bool
    sub_section: ArchiveReference
    _m_definition = D(
        "nomad.metainfo.metainfo.SubSection",
        {"key_quantity": Q("key_quantity", "str"),
        "repeats": Q("repeats", "bool", description="A boolean that determines whether this subsection can appear multiple times in the parent section."),
        "sub_section": Q("sub_section", "reference", description="A :class:`Section` or Python class object for a `section class`. This will be the child `section definition`. The defining section the child `section definition`.")},
        {},
        "Like quantities, subsections are defined in a `section class` as attributes of this class. Unlike quantities, each subsection definition becomes a property of the corresponding `section definition` (parent). A subsection definition…",
    )

SubSection._m_definition.cls = SubSection
