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


class BaseSection(_data.EntryData):
    """A generic abstract base section that provides a few commonly used properties. If you inherit from this section, but do not need some quantities, list those quantities in the `eln.hide` annotation of your inheriting section definition."""

    __slots__ = ()
    datetime: datetime
    description: str
    lab_id: str
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.BaseSection",
        {"datetime": Q("datetime", "datetime", description="The date and time associated with the activity or entity described by the section."),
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
    datetime_end: datetime
    location: str
    method: str
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Activity",
        {"datetime": Q("datetime", "datetime", description="The date and time when this activity was started."),
        "datetime_end": Q("datetime_end", "datetime", description="The date and time when this activity ended."),
        "location": Q("location", "str", description="The location associated with this activity."),
        "method": Q("method", "str", description="A short consistent handle for the applied method.")},
        {"steps": S("steps", "nomad.datamodel.metainfo.basesections.v2.ActivityStep", True)},
        "An action that has a temporal extension and for some time depends on some entity.",
    )

Activity._m_definition.cls = Activity


class ActivityResult(_data.ArchiveSection):
    """A section for the results of an `Activity`."""

    __slots__ = ()
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ActivityResult",
        {"name": Q("name", "str", description="A short and descriptive name for the result.")},
        {},
        "A section for the results of an `Activity`.",
    )

ActivityResult._m_definition.cls = ActivityResult


class ActivityStep(_data.ArchiveSection):
    """Any dependant step of an `Activity`."""

    __slots__ = ()
    description: str
    name: str
    start_time: datetime
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ActivityStep",
        {"description": Q("description", "str", description="Any additional information about the step not captured by the other fields."),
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
        "nomad.datamodel.metainfo.basesections.v2.Analysis",
        {},
        {"inputs": S("inputs", "nomad.datamodel.metainfo.basesections.v2.SectionReference", True),
        "outputs": S("outputs", "nomad.datamodel.metainfo.basesections.v2.AnalysisResult", True)},
        "A planned process that produces output data from input data. Synonyms: - data processing - data analysis",
    )

Analysis._m_definition.cls = Analysis


class AnalysisResult(ActivityResult):
    """A section for the results of an `Analysis` process."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.AnalysisResult",
        {},
        {},
        "A section for the results of an `Analysis` process.",
    )

AnalysisResult._m_definition.cls = AnalysisResult


class Entity(BaseSection):
    """An object that persists, endures, or continues to exist through time while maintaining its identity."""

    __slots__ = ()
    datetime: datetime
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Entity",
        {"datetime": Q("datetime", "datetime", description="The date and time when this entity was created.")},
        {},
        "An object that persists, endures, or continues to exist through time while maintaining its identity.",
    )

Entity._m_definition.cls = Entity


class Collection(Entity):
    """A section for grouping entities together into a collection."""

    __slots__ = ()
    entities: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Collection",
        {},
        {"entities": S("entities", "nomad.datamodel.metainfo.basesections.v2.EntityReference", True)},
        "A section for grouping entities together into a collection.",
    )

Collection._m_definition.cls = Collection


class System(Entity):
    """A base section for any system of materials which is investigated or used to construct other systems."""

    __slots__ = ()
    formula: str
    geometry: GeometricalSpace
    sub_systems: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.System",
        {"formula": Q("formula", "str", description="Molecular formula.")},
        {"geometry": S("geometry", "nomad.datamodel.metainfo.basesections.v2.GeometricalSpace", False),
        "sub_systems": S("sub_systems", "nomad.datamodel.metainfo.basesections.v2.SubSystem", True)},
        "A base section for any system of materials which is investigated or used to construct other systems.",
    )

System._m_definition.cls = System


class Element(System):
    """A base section to define each atom state information."""

    __slots__ = ()
    atomic_number: int
    charge: int
    chemical_symbol: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Element",
        {"atomic_number": Q("atomic_number", "int", description="Atomic number Z. This quantity is equivalent to `chemical_symbol`."),
        "charge": Q("charge", "int", description="Charge of the atom. It is defined as the number of extra electrons or holes in the atom. If the atom is neutral, charge = 0 and the summation of all (if available) the`OrbitalsState.occupation` coincides with the `atomic_number`.…"),
        "chemical_symbol": Q("chemical_symbol", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="The symbol of the element, e.g. 'Pb'.")},
        {},
        "A base section to define each atom state information.",
    )

Element._m_definition.cls = Element


class ElementalComposition(_data.ArchiveSection):
    """A section for describing the elemental composition of a system, i.e. the element and its atomic fraction."""

    __slots__ = ()
    atomic_fraction: float
    element: str
    mass_fraction: float
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ElementalComposition",
        {"atomic_fraction": Q("atomic_fraction", "float", description="The atomic fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1."),
        "element": Q("element", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="The symbol of the element, e.g. 'Pb'."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1.")},
        {},
        "A section for describing the elemental composition of a system, i.e. the element and its atomic fraction.",
    )

ElementalComposition._m_definition.cls = ElementalComposition


class SectionReference(_data.ArchiveSection):
    """A section used for referencing another section."""

    __slots__ = ()
    name: str
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.SectionReference",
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
        "nomad.datamodel.metainfo.basesections.v2.EntityReference",
        {"lab_id": Q("lab_id", "str", description="The readable identifier for the entity."),
        "reference": Q("reference", "reference", description="A reference to a NOMAD `Entity` entry.")},
        {},
        "A section used for referencing an Entity.",
    )

EntityReference._m_definition.cls = EntityReference


class Experiment(Activity):
    """A section for grouping activities together into an experiment."""

    __slots__ = ()
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Experiment",
        {},
        {"steps": S("steps", "nomad.datamodel.metainfo.basesections.v2.ExperimentStep", True)},
        "A section for grouping activities together into an experiment.",
    )

Experiment._m_definition.cls = Experiment


class ExperimentStep(ActivityStep):
    """Any dependant step of an `Experiment`."""

    __slots__ = ()
    activity: ArchiveReference
    lab_id: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ExperimentStep",
        {"activity": Q("activity", "reference", description="The activity that makes up this step of the experiment."),
        "lab_id": Q("lab_id", "str", description="The readable identifier for the activity.")},
        {},
        "Any dependant step of an `Experiment`.",
    )

ExperimentStep._m_definition.cls = ExperimentStep


class GeometricalSpace(_data.ArchiveSection):
    """Geometrical shape attributes of a system. Sections derived from `Geometry` represent concrete geometrical shapes."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.GeometricalSpace",
        {},
        {},
        "Geometrical shape attributes of a system. Sections derived from `Geometry` represent concrete geometrical shapes.",
    )

GeometricalSpace._m_definition.cls = GeometricalSpace


class HDF5Normalizer(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.basesections.v2.HDF5Normalizer``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.HDF5Normalizer",
        {},
        {},
        "",
    )

HDF5Normalizer._m_definition.cls = HDF5Normalizer


class Instrument(Entity):
    """A base section that can be used for instruments."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Instrument",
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
        "nomad.datamodel.metainfo.basesections.v2.InstrumentReference",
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
        "nomad.datamodel.metainfo.basesections.v2.Measurement",
        {},
        {"instruments": S("instruments", "nomad.datamodel.metainfo.basesections.v2.InstrumentReference", True),
        "results": S("results", "nomad.datamodel.metainfo.basesections.v2.MeasurementResult", True),
        "samples": S("samples", "nomad.datamodel.metainfo.basesections.v2.SystemReference", True)},
        "A planned process with the objective to produce information about the material entity that is the evaluant, by physically examining it or its proxies. [ obi : pppb ]",
    )

Measurement._m_definition.cls = Measurement


class MeasurementResult(ActivityResult):
    """A section for the results of an `Measurement` process."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.MeasurementResult",
        {},
        {},
        "A section for the results of an `Measurement` process.",
    )

MeasurementResult._m_definition.cls = MeasurementResult


class NestedExperimentStep(ExperimentStep):
    """A step of an Experiment. This class is a wrapper for the `Activity` class and is used to describe the metadata of an activity when it is a step of another, larger, experiment."""

    __slots__ = ()
    nested_activity: Activity
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.NestedExperimentStep",
        {},
        {"nested_activity": S("nested_activity", "nomad.datamodel.metainfo.basesections.v2.Activity", False)},
        "A step of an Experiment. This class is a wrapper for the `Activity` class and is used to describe the metadata of an activity when it is a step of another, larger, experiment.",
    )

NestedExperimentStep._m_definition.cls = NestedExperimentStep


class SubSystem(_data.ArchiveSection):
    """A component of a system. This class is a wrapper for the `System` class and is used to describe the metadata of a system when it is a component of another, larger, system."""

    __slots__ = ()
    name: str
    system: ArchiveReference
    subsystem_properties: SubSystemProperties
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.SubSystem",
        {"name": Q("name", "str", description="A short name for the sub system."),
        "system": Q("system", "reference", description="A reference to the component system.")},
        {"subsystem_properties": S("subsystem_properties", "nomad.datamodel.metainfo.basesections.v2.SubSystemProperties", False)},
        "A component of a system. This class is a wrapper for the `System` class and is used to describe the metadata of a system when it is a component of another, larger, system.",
    )

SubSystem._m_definition.cls = SubSystem


class NestedSubSystem(SubSystem):
    """A component of a system. This class is a wrapper for the `System` class and is used to describe the metadata of a system when it is a component of another, larger, system."""

    __slots__ = ()
    nested_system: System
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.NestedSubSystem",
        {},
        {"nested_system": S("nested_system", "nomad.datamodel.metainfo.basesections.v2.System", False)},
        "A component of a system. This class is a wrapper for the `System` class and is used to describe the metadata of a system when it is a component of another, larger, system.",
    )

NestedSubSystem._m_definition.cls = NestedSubSystem


class Process(Activity):
    """A planned process which results in physical changes in a specified input material. [ obi : prs obi : mc obi : fg obi : jf obi : bp ]"""

    __slots__ = ()
    end_time: datetime
    instruments: SectionList
    samples: SectionList
    steps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.Process",
        {"end_time": Q("end_time", "datetime", description="The date and time when this process was finished.")},
        {"instruments": S("instruments", "nomad.datamodel.metainfo.basesections.v2.InstrumentReference", True),
        "samples": S("samples", "nomad.datamodel.metainfo.basesections.v2.SystemReference", True),
        "steps": S("steps", "nomad.datamodel.metainfo.basesections.v2.ProcessStep", True)},
        "A planned process which results in physical changes in a specified input material. [ obi : prs obi : mc obi : fg obi : jf obi : bp ]",
    )

Process._m_definition.cls = Process


class ProcessStep(ActivityStep):
    """Any dependant step of a `Process`."""

    __slots__ = ()
    duration: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ProcessStep",
        {"duration": Q("duration", "float", unit="second", description="The duration time of the process step.")},
        {},
        "Any dependant step of a `Process`.",
    )

ProcessStep._m_definition.cls = ProcessStep


class PublicationReference(_data.ArchiveSection):
    """A base section that can be used for references."""

    __slots__ = ()
    DOI_number: str
    journal: str
    publication_authors: list[str]
    publication_date: datetime
    publication_title: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.PublicationReference",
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
    """A sub section for describing any elemental, molecular or single phase pure substance."""

    __slots__ = ()
    canonical_smile: str
    cas_number: str
    chemical_formula: str
    description: str
    inchi: str
    inchi_key: str
    iupac_name: str
    lab_id: str
    molar_mass: Quantity
    name: str
    pub_chem_cid: int
    pub_chem_link: str
    smile: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.PureSubstance",
        {"canonical_smile": Q("canonical_smile", "str", description="Canonical smile."),
        "cas_number": Q("cas_number", "str", description="CAS number."),
        "chemical_formula": Q("chemical_formula", "str", description="The chemical formula of the substance."),
        "description": Q("description", "str", description="A field for adding additional information about the substance that is not captured by the other quantities and subsections."),
        "inchi": Q("inchi", "str", description="Inchi."),
        "inchi_key": Q("inchi_key", "str", description="Inchi key."),
        "iupac_name": Q("iupac_name", "str", description="IUPAC name."),
        "lab_id": Q("lab_id", "str", description="A human readable substance ID that is at least unique for the lab."),
        "molar_mass": Q("molar_mass", "float", unit="gram / mole", description="The molar mass is the ratio of the mass of a molecule to the unified atomic mass unit. Sometimes molar mass is called molecular weight or relative molar mass. https://goldbook.iupac.org/terms/view/R05271"),
        "name": Q("name", "str", description="The name of the substance entry."),
        "pub_chem_cid": Q("pub_chem_cid", "int"),
        "pub_chem_link": Q("pub_chem_link", "str"),
        "smile": Q("smile", "str", description="Smile.")},
        {},
        "A sub section for describing any elemental, molecular or single phase pure substance.",
    )

PureSubstance._m_definition.cls = PureSubstance


class ReadableIdentifiers(_data.ArchiveSection):
    """A base section that can be used to generate readable IDs. If the `owner`, `short_name`, `institute`, and `datetime` quantities are provided, the lab_id will be automatically created as a combination of these four quantities."""

    __slots__ = ()
    datetime: datetime
    institute: str
    lab_id: str
    owner: str
    short_name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.ReadableIdentifiers",
        {"datetime": Q("datetime", "datetime", description="A datetime associated with the identified thing. In case of an `Activity`, this should be the starting time and, in case of an `Entity`, the creation time."),
        "institute": Q("institute", "str", description="Alias/short name of the home institute of the owner, i.e. *HZB*."),
        "lab_id": Q("lab_id", "str", description="Full readable id. Ideally a human readable id convention, which is simple, understandable and still have chances of becoming unique. If the `owner`, `short_name`, `ìnstitute`, and `datetime` are provided, this will be formed…"),
        "owner": Q("owner", "str", description="Alias for the owner of the identified thing. This should be unique within the institute."),
        "short_name": Q("short_name", "str", description="A short name of the the identified thing (e.g. the identifier scribed on the sample, the process number, or machine name), e.g. 4001-8, YAG-2-34. This is to be managed and decided internally by the labs, although we recommend to avoid…")},
        {},
        "A base section that can be used to generate readable IDs. If the `owner`, `short_name`, `institute`, and `datetime` quantities are provided, the lab_id will be automatically created as a combination of these four quantities.",
    )

ReadableIdentifiers._m_definition.cls = ReadableIdentifiers


class SubSystemProperties(_data.ArchiveSection):
    """A section for describing the EXTRINSIC properties of a `System` when it is part of a larger System. Note: the intrinsic properties, i.e., the ones that are not dependent on the role of the System as a SubSystem, are described in the…"""

    __slots__ = ()
    atomic_fraction: float
    mass: Quantity
    mass_fraction: float
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.SubSystemProperties",
        {"atomic_fraction": Q("atomic_fraction", "float", description="The atomic fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1."),
        "mass": Q("mass", "float", unit="kilogram", description="The mass of the component."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1.")},
        {},
        "A section for describing the EXTRINSIC properties of a `System` when it is part of a larger System. Note: the intrinsic properties, i.e., the ones that are not dependent on the role of the System as a SubSystem, are described in the…",
    )

SubSystemProperties._m_definition.cls = SubSystemProperties


class SynthesisMethod(Process):
    """A method used to synthesise a sample."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.SynthesisMethod",
        {},
        {},
        "A method used to synthesise a sample.",
    )

SynthesisMethod._m_definition.cls = SynthesisMethod


class SystemReference(EntityReference):
    """A section used for referencing a System into an Activity."""

    __slots__ = ()
    reference: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.basesections.v2.SystemReference",
        {"reference": Q("reference", "reference", description="A reference to a NOMAD `System` entry.")},
        {},
        "A section used for referencing a System into an Activity.",
    )

SystemReference._m_definition.cls = SystemReference
