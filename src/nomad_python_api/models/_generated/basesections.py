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
from . import data as _data


class BaseSection(_data.ArchiveSection):
    """A generic abstract base section that provides a few commonly used properties. If you inherit from this section, but do not need some quantities, list those quantities in the `eln.hide` annotation of your inheriting section definition."""

    __slots__ = ()
    datetime: datetime
    description: str
    lab_id: str
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.BaseSection",
        {"datetime": Q("datetime", "datetime", description="The date and time associated with this section."),
        "description": Q("description", "str", description="Any information that cannot be captured in the other fields."),
        "lab_id": Q("lab_id", "str", description="An ID string that is unique at least for the lab that produced this data."),
        "name": Q("name", "str", description="A short human readable and descriptive name.")},
        {},
        "A generic abstract base section that provides a few commonly used properties. If you inherit from this section, but do not need some quantities, list those quantities in the `eln.hide` annotation of your inheriting section definition.",
    )

BaseSection._m_definition.cls = BaseSection


class Activity(BaseSection):
    """An action that has a temporal extension and for some time depends on some entity."""

    __slots__ = ()
    datetime: datetime
    location: str
    method: str
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Activity",
        {"datetime": Q("datetime", "datetime", description="The date and time when this activity was started."),
        "location": Q("location", "str", description="location of the experiment."),
        "method": Q("method", "str", description="A short consistent handle for the applied method.")},
        {"steps": S("steps", "nomad.datamodel.metainfo.basesections.v1.ActivityStep", True)},
        "An action that has a temporal extension and for some time depends on some entity.",
    )

Activity._m_definition.cls = Activity


class ActivityResult(_data.ArchiveSection):
    """A section for the results of an `Activity`."""

    __slots__ = ()
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ActivityResult",
        {"name": Q("name", "str", description="A short and descriptive name for the result.")},
        {},
        "A section for the results of an `Activity`.",
    )

ActivityResult._m_definition.cls = ActivityResult


class ActivityStep(_data.ArchiveSection):
    """Any dependant step of an `Activity`."""

    __slots__ = ()
    comment: str
    name: str
    start_time: datetime
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ActivityStep",
        {"comment": Q("comment", "str", description="Any additional information about the step not captured by the other fields."),
        "name": Q("name", "str", description="A short and descriptive name for this step."),
        "start_time": Q("start_time", "datetime", description="Optionally, the starting time of the activity step. If omitted, it is assumed to follow directly after the previous step.")},
        {},
        "Any dependant step of an `Activity`.",
    )

ActivityStep._m_definition.cls = ActivityStep


class Analysis(Activity):
    """A planned process that produces output data from input data. Synonyms: - data processing - data analysis"""

    __slots__ = ()
    inputs: SectionList
    outputs: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Analysis",
        {},
        {"inputs": S("inputs", "nomad.datamodel.metainfo.basesections.v1.SectionReference", True),
        "outputs": S("outputs", "nomad.datamodel.metainfo.basesections.v1.AnalysisResult", True)},
        "A planned process that produces output data from input data. Synonyms: - data processing - data analysis",
    )

Analysis._m_definition.cls = Analysis


class AnalysisResult(ActivityResult):
    """A section for the results of an `Analysis` process."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.AnalysisResult",
        {},
        {},
        "A section for the results of an `Analysis` process.",
    )

AnalysisResult._m_definition.cls = AnalysisResult


class CASExperimentalProperty(_data.ArchiveSection):
    """A section for experimental properties retrieved from the CAS API."""

    __slots__ = ()
    name: str
    property: str
    sourceNumber: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.CASExperimentalProperty",
        {"name": Q("name", "str", description="CAS experimental property name."),
        "property": Q("property", "str", description="CAS experimental property."),
        "sourceNumber": Q("sourceNumber", "str", description="CAS experimental property source.")},
        {},
        "A section for experimental properties retrieved from the CAS API.",
    )

CASExperimentalProperty._m_definition.cls = CASExperimentalProperty


class CASPropertyCitation(_data.ArchiveSection):
    """A section for citations of the experimental properties retrieved from the CAS API."""

    __slots__ = ()
    docUri: str
    source: str
    sourceNumber: int
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.CASPropertyCitation",
        {"docUri": Q("docUri", "str", description="CAS property citation document uri."),
        "source": Q("source", "str", description="CAS property citation source."),
        "sourceNumber": Q("sourceNumber", "int")},
        {},
        "A section for citations of the experimental properties retrieved from the CAS API.",
    )

CASPropertyCitation._m_definition.cls = CASPropertyCitation


class PureSubstanceSection(_data.ArchiveSection):
    """A sub section for describing any elemental, molecular or single phase pure substance."""

    __slots__ = ()
    canonical_smile: str
    cas_number: str
    inchi: str
    inchi_key: str
    iupac_name: str
    molar_mass: Quantity
    molecular_formula: str
    molecular_mass: Quantity
    monoisotopic_mass: Quantity
    name: str
    smile: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.PureSubstanceSection",
        {"canonical_smile": Q("canonical_smile", "str", description="Canonical smile."),
        "cas_number": Q("cas_number", "str", description="CAS number."),
        "inchi": Q("inchi", "str", description="Inchi."),
        "inchi_key": Q("inchi_key", "str", description="Inchi key."),
        "iupac_name": Q("iupac_name", "str", description="IUPAC name."),
        "molar_mass": Q("molar_mass", "float", unit="gram / mole", description="The molar mass is the sum of all atomic masses of the constituent atoms in a compound, measured in g/mol. In the absence of explicit isotope labelling, averaged natural abundance is assumed. If an atom bears an explicit isotope label,…"),
        "molecular_formula": Q("molecular_formula", "str", description="Molecular formula."),
        "molecular_mass": Q("molecular_mass", "float", unit="dalton", description="The mass of the most likely isotopic composition for a single molecule, corresponding to the most intense ion/molecule peak in a mass spectrum."),
        "monoisotopic_mass": Q("monoisotopic_mass", "float", unit="dalton", description="The mass of a molecule, calculated using the mass of the most abundant isotope of each element."),
        "name": Q("name", "str", description="A short name for the substance."),
        "smile": Q("smile", "str", description="Smile.")},
        {},
        "A sub section for describing any elemental, molecular or single phase pure substance.",
    )

PureSubstanceSection._m_definition.cls = PureSubstanceSection


class CASPureSubstanceSection(PureSubstanceSection):
    """A base section for any `PureSubstance` with a CAS number."""

    __slots__ = ()
    cas_name: str
    cas_number: str
    cas_synonyms: list[str]
    cas_uri: str
    image: str
    cas_experimental_properties: SectionList
    cas_property_citations: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.CASPureSubstanceSection",
        {"cas_name": Q("cas_name", "str", description="CAS name."),
        "cas_number": Q("cas_number", "str", description="CAS number."),
        "cas_synonyms": Q("cas_synonyms", "str", shape=('*',), description="CAS synonyms."),
        "cas_uri": Q("cas_uri", "str", description="CAS uri"),
        "image": Q("image", "str", description="CAS image.")},
        {"cas_experimental_properties": S("cas_experimental_properties", "nomad.datamodel.metainfo.basesections.v1.CASExperimentalProperty", True),
        "cas_property_citations": S("cas_property_citations", "nomad.datamodel.metainfo.basesections.v1.CASPropertyCitation", True)},
        "A base section for any `PureSubstance` with a CAS number.",
    )

CASPureSubstanceSection._m_definition.cls = CASPureSubstanceSection


class Entity(BaseSection):
    """An object that persists, endures, or continues to exist through time while maintaining its identity."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Entity",
        {},
        {},
        "An object that persists, endures, or continues to exist through time while maintaining its identity.",
    )

Entity._m_definition.cls = Entity


class Collection(Entity):
    """A section for grouping entities together into a collection."""

    __slots__ = ()
    entities: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Collection",
        {},
        {"entities": S("entities", "nomad.datamodel.metainfo.basesections.v1.EntityReference", True)},
        "A section for grouping entities together into a collection.",
    )

Collection._m_definition.cls = Collection


class Component(_data.ArchiveSection):
    """A section for describing a component and its role in a composite system."""

    __slots__ = ()
    mass: Quantity
    mass_fraction: float
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Component",
        {"mass": Q("mass", "float", unit="kilogram", description="The mass of the component."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of the component in the composite system."),
        "name": Q("name", "str", description="A short name for the component.")},
        {},
        "A section for describing a component and its role in a composite system.",
    )

Component._m_definition.cls = Component


class System(Entity):
    """A base section for any system of materials which is investigated or used to construct other systems."""

    __slots__ = ()
    elemental_composition: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.System",
        {},
        {"elemental_composition": S("elemental_composition", "nomad.datamodel.metainfo.basesections.v1.ElementalComposition", True)},
        "A base section for any system of materials which is investigated or used to construct other systems.",
    )

System._m_definition.cls = System


class CompositeSystem(System):
    """A base section for a material systems composed of components. Each component of the composite system is of a (sub)type of `System`."""

    __slots__ = ()
    components: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.CompositeSystem",
        {},
        {"components": S("components", "nomad.datamodel.metainfo.basesections.v1.Component", True)},
        "A base section for a material systems composed of components. Each component of the composite system is of a (sub)type of `System`.",
    )

CompositeSystem._m_definition.cls = CompositeSystem


class SectionReference(_data.ArchiveSection):
    """A section used for referencing another section."""

    __slots__ = ()
    name: str
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.SectionReference",
        {"name": Q("name", "str", description="A short descriptive name for the role of this reference."),
        "reference": Q("reference", "reference", description="A reference to a NOMAD archive section.")},
        {},
        "A section used for referencing another section.",
    )

SectionReference._m_definition.cls = SectionReference


class EntityReference(SectionReference):
    """A section used for referencing an Entity."""

    __slots__ = ()
    lab_id: str
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.EntityReference",
        {"lab_id": Q("lab_id", "str", description="The readable identifier for the entity."),
        "reference": Q("reference", "reference", description="A reference to a NOMAD `Entity` entry.")},
        {},
        "A section used for referencing an Entity.",
    )

EntityReference._m_definition.cls = EntityReference


class CompositeSystemReference(EntityReference):
    """A section used for referencing a CompositeSystem."""

    __slots__ = ()
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.CompositeSystemReference",
        {"reference": Q("reference", "reference", description="A reference to a NOMAD `CompositeSystem` entry.")},
        {},
        "A section used for referencing a CompositeSystem.",
    )

CompositeSystemReference._m_definition.cls = CompositeSystemReference


class ElementalComposition(_data.ArchiveSection):
    """A section for describing the elemental composition of a system, i.e. the element and its atomic fraction."""

    __slots__ = ()
    atomic_fraction: float
    element: str
    mass_fraction: float
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ElementalComposition",
        {"atomic_fraction": Q("atomic_fraction", "float", description="The atomic fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1."),
        "element": Q("element", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="The symbol of the element, e.g. 'Pb'."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1.")},
        {},
        "A section for describing the elemental composition of a system, i.e. the element and its atomic fraction.",
    )

ElementalComposition._m_definition.cls = ElementalComposition


class Experiment(Activity):
    """A section for grouping activities together into an experiment."""

    __slots__ = ()
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Experiment",
        {},
        {"steps": S("steps", "nomad.datamodel.metainfo.basesections.v1.ExperimentStep", True)},
        "A section for grouping activities together into an experiment.",
    )

Experiment._m_definition.cls = Experiment


class ExperimentStep(ActivityStep):
    """Any dependant step of an `Experiment`."""

    __slots__ = ()
    activity: ArchiveReference
    lab_id: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ExperimentStep",
        {"activity": Q("activity", "reference", description="The activity that makes up this step of the experiment."),
        "lab_id": Q("lab_id", "str", description="The readable identifier for the activity.")},
        {},
        "Any dependant step of an `Experiment`.",
    )

ExperimentStep._m_definition.cls = ExperimentStep


class HDF5Normalizer(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.basesections.v1.HDF5Normalizer``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.HDF5Normalizer",
        {},
        {},
        "",
    )

HDF5Normalizer._m_definition.cls = HDF5Normalizer


class Instrument(Entity):
    """A base section that can be used for instruments."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Instrument",
        {},
        {},
        "A base section that can be used for instruments.",
    )

Instrument._m_definition.cls = Instrument


class InstrumentReference(EntityReference):
    """A section used for referencing an Instrument."""

    __slots__ = ()
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.InstrumentReference",
        {"reference": Q("reference", "reference", description="A reference to a NOMAD `Instrument` entry.")},
        {},
        "A section used for referencing an Instrument.",
    )

InstrumentReference._m_definition.cls = InstrumentReference


class Measurement(Activity):
    """A planned process with the objective to produce information about the material entity that is the evaluant, by physically examining it or its proxies. [ obi : pppb ]"""

    __slots__ = ()
    instruments: SectionList
    results: SectionList
    samples: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Measurement",
        {},
        {"instruments": S("instruments", "nomad.datamodel.metainfo.basesections.v1.InstrumentReference", True),
        "results": S("results", "nomad.datamodel.metainfo.basesections.v1.MeasurementResult", True),
        "samples": S("samples", "nomad.datamodel.metainfo.basesections.v1.CompositeSystemReference", True)},
        "A planned process with the objective to produce information about the material entity that is the evaluant, by physically examining it or its proxies. [ obi : pppb ]",
    )

Measurement._m_definition.cls = Measurement


class MeasurementResult(ActivityResult):
    """A section for the results of an `Measurement` process."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.MeasurementResult",
        {},
        {},
        "A section for the results of an `Measurement` process.",
    )

MeasurementResult._m_definition.cls = MeasurementResult


class Process(Activity):
    """A planned process which results in physical changes in a specified input material. [ obi : prs obi : mc obi : fg obi : jf obi : bp ]"""

    __slots__ = ()
    end_time: datetime
    instruments: SectionList
    samples: SectionList
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.Process",
        {"end_time": Q("end_time", "datetime", description="The date and time when this process was finished.")},
        {"instruments": S("instruments", "nomad.datamodel.metainfo.basesections.v1.InstrumentReference", True),
        "samples": S("samples", "nomad.datamodel.metainfo.basesections.v1.CompositeSystemReference", True),
        "steps": S("steps", "nomad.datamodel.metainfo.basesections.v1.ProcessStep", True)},
        "A planned process which results in physical changes in a specified input material. [ obi : prs obi : mc obi : fg obi : jf obi : bp ]",
    )

Process._m_definition.cls = Process


class ProcessStep(ActivityStep):
    """Any dependant step of a `Process`."""

    __slots__ = ()
    duration: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ProcessStep",
        {"duration": Q("duration", "float", unit="second", description="The duration time of the process step.")},
        {},
        "Any dependant step of a `Process`.",
    )

ProcessStep._m_definition.cls = ProcessStep


class PubChemPureSubstanceSection(PureSubstanceSection):
    """A section for pure substances existing as "compounds" in the PubChem database."""

    __slots__ = ()
    pub_chem_cid: int
    pub_chem_link: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.PubChemPureSubstanceSection",
        {"pub_chem_cid": Q("pub_chem_cid", "int"),
        "pub_chem_link": Q("pub_chem_link", "str")},
        {},
        "A section for pure substances existing as \"compounds\" in the PubChem database.",
    )

PubChemPureSubstanceSection._m_definition.cls = PubChemPureSubstanceSection


class PublicationReference(_data.ArchiveSection):
    """A base section that can be used for references."""

    __slots__ = ()
    DOI_number: str
    journal: str
    publication_authors: list[str]
    publication_date: datetime
    publication_title: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.PublicationReference",
        {"DOI_number": Q("DOI_number", "str", description="The DOI number referring to the published paper or dataset where the data can be found. Examples: 10.1021/jp5126624 10.1016/j.electacta.2017.06.032"),
        "journal": Q("journal", "str", description="Name of the journal where the data is published. If the DOI number is given correctly, this will be extracted automatically from www.crossref.org"),
        "publication_authors": Q("publication_authors", "str", shape=('*',), description="The authors of the publication. If several authors, end with et al. If the DOI number is given correctly, this will be extracted automatically from www.crossref.org"),
        "publication_date": Q("publication_date", "datetime", description="Publication date. If the DOI number is given correctly, this will be extracted automatically from www.crossref.org"),
        "publication_title": Q("publication_title", "str", description="Title of the publication. If the DOI number is given correctly, this will be extracted automatically from www.crossref.org")},
        {},
        "A base section that can be used for references.",
    )

PublicationReference._m_definition.cls = PublicationReference


class PureSubstance(System):
    """A base section for any elemental, molecular, or single phase pure substance."""

    __slots__ = ()
    description: str
    lab_id: str
    name: str
    pure_substance: PureSubstanceSection
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.PureSubstance",
        {"description": Q("description", "str", description="A field for adding additional information about the substance that is not captured by the other quantities and subsections."),
        "lab_id": Q("lab_id", "str", description="A human readable substance ID that is at least unique for the lab."),
        "name": Q("name", "str", description="The name of the substance entry.")},
        {"pure_substance": S("pure_substance", "nomad.datamodel.metainfo.basesections.v1.PureSubstanceSection", False)},
        "A base section for any elemental, molecular, or single phase pure substance.",
    )

PureSubstance._m_definition.cls = PureSubstance


class PureSubstanceComponent(Component):
    """A section for describing a substance component and its role in a composite system."""

    __slots__ = ()
    substance_name: str
    pure_substance: PureSubstanceSection
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.PureSubstanceComponent",
        {"substance_name": Q("substance_name", "str", description="The name of the substance within the section where this component is contained.")},
        {"pure_substance": S("pure_substance", "nomad.datamodel.metainfo.basesections.v1.PureSubstanceSection", False)},
        "A section for describing a substance component and its role in a composite system.",
    )

PureSubstanceComponent._m_definition.cls = PureSubstanceComponent


class ReadableIdentifiers(_data.ArchiveSection):
    """A base section that can be used to generate readable IDs. If the `owner`, `short_name`, `institute`, and `datetime` quantities are provided, the lab_id will be automatically created as a combination of these four quantities."""

    __slots__ = ()
    datetime: datetime
    institute: str
    lab_id: str
    owner: str
    short_name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers",
        {"datetime": Q("datetime", "datetime", description="A datetime associated with the identified thing. In case of an `Activity`, this should be the starting time and, in case of an `Entity`, the creation time."),
        "institute": Q("institute", "str", description="Alias/short name of the home institute of the owner, i.e. *HZB*."),
        "lab_id": Q("lab_id", "str", description="Full readable id. Ideally a human readable id convention, which is simple, understandable and still have chances of becoming unique. If the `owner`, `short_name`, `ìnstitute`, and `datetime` are provided, this will be formed…"),
        "owner": Q("owner", "str", description="Alias for the owner of the identified thing. This should be unique within the institute."),
        "short_name": Q("short_name", "str", description="A short name of the the identified thing (e.g. the identifier scribed on the sample, the process number, or machine name), e.g. 4001-8, YAG-2-34. This is to be managed and decided internally by the labs, although we recommend to avoid…")},
        {},
        "A base section that can be used to generate readable IDs. If the `owner`, `short_name`, `institute`, and `datetime` quantities are provided, the lab_id will be automatically created as a combination of these four quantities.",
    )

ReadableIdentifiers._m_definition.cls = ReadableIdentifiers


class SynthesisMethod(Process):
    """A method used to synthesise a sample."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.SynthesisMethod",
        {},
        {},
        "A method used to synthesise a sample.",
    )

SynthesisMethod._m_definition.cls = SynthesisMethod


class SystemComponent(Component):
    """A section for describing a system component and its role in a composite system."""

    __slots__ = ()
    system: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v1.SystemComponent",
        {"system": Q("system", "reference", description="A reference to the component system.")},
        {},
        "A section for describing a system component and its role in a composite system.",
    )

SystemComponent._m_definition.cls = SystemComponent
