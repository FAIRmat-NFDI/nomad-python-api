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
from . import metainfo as _metainfo


class ActionSection(_data.ArchiveSection):
    """Use this section to define actions that can be triggered from the ELN interface."""

    __slots__ = ()
    action_trigger: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.action.ActionSection",
        {"action_trigger": Q("action_trigger", "bool")},
        {},
        "Use this section to define actions that can be triggered from the ELN interface.",
    )

ActionSection._m_definition.cls = ActionSection


class PropertySection(Section):
    """Base class for that can be used to attach a specific methodology to a physical property."""

    __slots__ = ()
    provenance: ProvenanceTracker
    _m_definition = D(
        "nomad.datamodel.metainfo.common.PropertySection",
        {},
        {"provenance": S("provenance", "nomad.datamodel.metainfo.common.ProvenanceTracker", False)},
        "Base class for that can be used to attach a specific methodology to a physical property.",
    )

PropertySection._m_definition.cls = PropertySection


class ProvenanceTracker(Section):
    """Contains semantically labelled provenance information. To be stored under PropertySection.provenance or children."""

    __slots__ = ()
    label: str
    _m_definition = D(
        "nomad.datamodel.metainfo.common.ProvenanceTracker",
        {"label": Q("label", "str", description="Class or type of the provenance. Can be used to add further description to the provenance.")},
        {},
        "Contains semantically labelled provenance information. To be stored under PropertySection.provenance or children.",
    )

ProvenanceTracker._m_definition.cls = ProvenanceTracker


class Download(Section):
    """NOMAD section ``nomad.datamodel.metainfo.downloads.Download``."""

    __slots__ = ()
    extract: bool
    output: str
    url: str
    _m_definition = D(
        "nomad.datamodel.metainfo.downloads.Download",
        {"extract": Q("extract", "bool", description="Deprecated compatibility field for extracted downloads."),
        "output": Q("output", "str", description="Deprecated compatibility field for the download target path."),
        "url": Q("url", "str", description="Deprecated compatibility field for a downloadable URL.")},
        {},
        "",
    )

Download._m_definition.cls = Download


class Downloads(_data.ArchiveSection):
    """Deprecated compatibility section. Existing archives can still deserialize this section, but processing ignores it and will not perform any downloads or trigger follow-up processing."""

    __slots__ = ()
    description: str
    mainfiles: list[str]
    skip_download: bool
    downloads: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.downloads.Downloads",
        {"description": Q("description", "str", description="Provides some additional description for these downloads."),
        "mainfiles": Q("mainfiles", "str", shape=('*',), description="Deprecated compatibility field for mainfiles that used to be triggered after downloads."),
        "skip_download": Q("skip_download", "bool", description="Compatibility flag retained for old archives. Processing always ignores this section and sets the flag to true.")},
        {"downloads": S("downloads", "nomad.datamodel.metainfo.downloads.Download", True)},
        "Deprecated compatibility section. Existing archives can still deserialize this section, but processing ignores it and will not perform any downloads or trigger follow-up processing.",
    )

Downloads._m_definition.cls = Downloads


class PlotSection(_data.ArchiveSection):
    """The PlotSection base section serves as an additional functionality to your sections. This base section is designed to simplify the process of creating various types of plots, making it easy to use Plotly Express, Plotly Subplot, and the…"""

    __slots__ = ()
    figures: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.plot.PlotSection",
        {},
        {"figures": S("figures", "nomad.datamodel.metainfo.plot.PlotlyFigure", True)},
        "The PlotSection base section serves as an additional functionality to your sections. This base section is designed to simplify the process of creating various types of plots, making it easy to use Plotly Express, Plotly Subplot, and the…",
    )

PlotSection._m_definition.cls = PlotSection


class EELSMeasurement(Section):
    """NOMAD section ``nomad.datamodel.metainfo.measurements.EELSMeasurement``."""

    __slots__ = ()
    edges: list[str]
    publish_time: datetime
    authors: Section
    spectrum: Spectrum
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.EELSMeasurement",
        {"edges": Q("edges", "str", shape=('*',)),
        "publish_time": Q("publish_time", "datetime", description="The datetime that this was published on EELS DB.")},
        {"authors": S("authors", "nomad.datamodel.data.Author", False),
        "spectrum": S("spectrum", "nomad.datamodel.metainfo.measurements.Spectrum", False)},
        "",
    )

EELSMeasurement._m_definition.cls = EELSMeasurement


class Experiment(Section):
    """NOMAD section ``nomad.datamodel.metainfo.measurements.Experiment``."""

    __slots__ = ()
    description: str
    name: str
    sample_ref: ArchiveReference
    steps: list[str]
    measurement: SectionList
    sample: Sample
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Experiment",
        {"description": Q("description", "str", description="A description of the experiment."),
        "name": Q("name", "str", description="A human readable free text name for the experiment."),
        "sample_ref": Q("sample_ref", "reference", description="Reference to the used sample."),
        "steps": Q("steps", "str", shape=('*',), description="Human readable experiment steps.")},
        {"measurement": S("measurement", "nomad.datamodel.metainfo.measurements.Measurement", True),
        "sample": S("sample", "nomad.datamodel.metainfo.measurements.Sample", False)},
        "",
    )

Experiment._m_definition.cls = Experiment


class Instrument(Section):
    """NOMAD section ``nomad.datamodel.metainfo.measurements.Instrument``."""

    __slots__ = ()
    description: str
    instrument_id: str
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Instrument",
        {"description": Q("description", "str", description="A description of the instrument."),
        "instrument_id": Q("instrument_id", "str", description="Identification number or signatures of the instrument used."),
        "name": Q("name", "str", description="A human readable free text name for the instrument.")},
        {},
        "",
    )

Instrument._m_definition.cls = Instrument


class Measurement(Section):
    """NOMAD section ``nomad.datamodel.metainfo.measurements.Measurement``."""

    __slots__ = ()
    description: str
    end_time: datetime
    facility: str
    measurement_id: str
    method_abbreviation: str
    method_name: str
    name: str
    start_time: datetime
    instrument: SectionList
    sample: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Measurement",
        {"description": Q("description", "str"),
        "end_time": Q("end_time", "datetime", description="The datetime of the measurement end."),
        "facility": Q("facility", "str", description="Description of the facility (e.g. in full or an acronym) where the measurement was conducted."),
        "measurement_id": Q("measurement_id", "str"),
        "method_abbreviation": Q("method_abbreviation", "str"),
        "method_name": Q("method_name", "str"),
        "name": Q("name", "str"),
        "start_time": Q("start_time", "datetime", description="The datetime of the beginning of the measurement.")},
        {"instrument": S("instrument", "nomad.datamodel.metainfo.measurements.Instrument", True),
        "sample": S("sample", "nomad.datamodel.metainfo.measurements.Sample", True)},
        "",
    )

Measurement._m_definition.cls = Measurement


class Sample(Section):
    """NOMAD section ``nomad.datamodel.metainfo.measurements.Sample``."""

    __slots__ = ()
    chemical_formula: str
    description: str
    elements: list[str]
    name: str
    sample_constituents: str
    sample_id: str
    sample_microstructure: str
    sample_state: str
    sample_temperature: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Sample",
        {"chemical_formula": Q("chemical_formula", "str"),
        "description": Q("description", "str", description="A description of the sample."),
        "elements": Q("elements", "str", shape=('*',)),
        "name": Q("name", "str", description="A human readable free text name for the sample."),
        "sample_constituents": Q("sample_constituents", "str", description="The constituents."),
        "sample_id": Q("sample_id", "str", description="Identification number or signatures of the sample used."),
        "sample_microstructure": Q("sample_microstructure", "str", description="The sample microstructure."),
        "sample_state": Q("sample_state", "str", description="The physical state of the sample."),
        "sample_temperature": Q("sample_temperature", "float", unit="kelvin", description="The temperature of the sample during the measurement.")},
        {},
        "",
    )

Sample._m_definition.cls = Sample


class Spectrum(Section):
    """Generic spectrum data with energies and counts. May include additional channels."""

    __slots__ = ()
    additional_channel_data: list[float]
    count: list[float]
    energy: Quantity
    n_additional_channels: int
    n_values: int
    additional_channels: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Spectrum",
        {"additional_channel_data": Q("additional_channel_data", "float", shape=('n_channels', 'n_values'), description="Data from additional channels. The channels are described in `additional channels`."),
        "count": Q("count", "float", shape=('n_values',), description="The count at each energy value, dimensionless"),
        "energy": Q("energy", "float", unit="joule", shape=('n_values',), description="The energy range of the spectrum"),
        "n_additional_channels": Q("n_additional_channels", "int"),
        "n_values": Q("n_values", "int")},
        {"additional_channels": S("additional_channels", "nomad.datamodel.metainfo.measurements.Spectrum.SpectrumChannel", True)},
        "Generic spectrum data with energies and counts. May include additional channels.",
    )

Spectrum._m_definition.cls = Spectrum


class SpectrumChannel(Section):
    """Provides the metadata for a generic additional spectrum channel. Do not use it for energy or count; they have their predefined channels."""

    __slots__ = ()
    channel_id: str
    label: str
    unit: str
    _m_definition = D(
        "nomad.datamodel.metainfo.measurements.Spectrum.SpectrumChannel",
        {"channel_id": Q("channel_id", "str"),
        "label": Q("label", "str"),
        "unit": Q("unit", "str")},
        {},
        "Provides the metadata for a generic additional spectrum channel. Do not use it for energy or count; they have their predefined channels.",
    )

SpectrumChannel._m_definition.cls = SpectrumChannel


class Figure(Section):
    """NOMAD section ``nomad.datamodel.metainfo.plot.Figure``."""

    __slots__ = ()
    index: int
    label: str
    open: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.plot.Figure",
        {"index": Q("index", "int", description="Index of figure in the plot selection."),
        "label": Q("label", "str", description="Label shown in the plot selection."),
        "open": Q("open", "bool", description="Determines whether the figure is initially open or closed.")},
        {},
        "",
    )

Figure._m_definition.cls = Figure


class PlotlyFigure(Figure):
    """NOMAD section ``nomad.datamodel.metainfo.plot.PlotlyFigure``."""

    __slots__ = ()
    figure: dict[str, Any]
    _m_definition = D(
        "nomad.datamodel.metainfo.plot.PlotlyFigure",
        {"figure": Q("figure", "json", description="Contains the JSON serialization for a plotly figure.")},
        {},
        "",
    )

PlotlyFigure._m_definition.cls = PlotlyFigure


class PlotlyFigureQuantity(_metainfo.Quantity):
    """NOMAD section ``nomad.datamodel.metainfo.plot.PlotlyFigureQuantity``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.plot.PlotlyFigureQuantity",
        {},
        {},
        "",
    )

PlotlyFigureQuantity._m_definition.cls = PlotlyFigureQuantity


class Atoms(_data.ArchiveSection):
    """Describes the atomic structure of the physical system. This includes the atom positions, lattice vectors, etc."""

    __slots__ = ()
    atomic_numbers: list[int]
    bond_list: list[int]
    concentrations: list[float]
    equivalent_atoms: list[int]
    labels: list[str]
    lattice_vectors: Quantity
    lattice_vectors_reciprocal: Quantity
    local_rotations: list[float]
    n_atoms: int
    periodic: list[bool]
    positions: Quantity
    species: list[int]
    supercell_matrix: list[int]
    symmorphic: bool
    velocities: Quantity
    wyckoff_letters: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.system.Atoms",
        {"atomic_numbers": Q("atomic_numbers", "int", shape=('n_atoms',), description="List of atomic numbers Z of the atoms identified in labels. If a species cannot be assigned Z, a negative value can also be used to distinguish it."),
        "bond_list": Q("bond_list", "int", shape=('*', '2'), description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within the entire system."),
        "concentrations": Q("concentrations", "float", shape=('n_atoms',), description="Concentrations of the species defined by labels which can be assigned for systems with variable compositions."),
        "equivalent_atoms": Q("equivalent_atoms", "int", shape=('n_atoms',), description="Gives a mapping table of atoms to symmetrically independent atoms in the standardized cell. This is used to find symmetrically equivalent atoms."),
        "labels": Q("labels", "str", shape=('n_atoms',), description="List containing the labels of the atoms. In the usual case, these correspond to the chemical symbols of the atoms. One can also append an index if there is a need to distinguish between species with the same symbol, e.g., atoms of the…"),
        "lattice_vectors": Q("lattice_vectors", "float", unit="meter", shape=(3, 3), description="Lattice vectors of the simulation cell in cartesian coordinates. The last (fastest) index runs over the $x,y,z$ Cartesian coordinates, and the first index runs over the 3 lattice vectors."),
        "lattice_vectors_reciprocal": Q("lattice_vectors_reciprocal", "float", unit="1 / meter", shape=(3, 3), description="Reciprocal lattice vectors of the simulation cell, in cartesian coordinates and with the 2 $pi$ pre-factor. The first index runs over the $x,y,z$ Cartesian coordinates, and the second index runs over the 3 lattice vectors."),
        "local_rotations": Q("local_rotations", "float", shape=('n_atoms', 3, 3), description="A rotation matrix defining the orientation of each atom. If the rotation matrix cannot be specified for an atom, the remaining atoms should set it to the zero matrix (not the identity!)"),
        "n_atoms": Q("n_atoms", "int", description="The total number of species (atoms, particles) in the system."),
        "periodic": Q("periodic", "bool", shape=(3,), description="Denotes if periodic boundary condition is applied to each of the lattice vectors.'"),
        "positions": Q("positions", "float", unit="meter", shape=('n_atoms', 3), description="Positions of all the species, in cartesian coordinates. This metadata defines a configuration and is therefore required. For alloys where concentrations of species are given for each site in the unit cell, it stores the position of the…"),
        "species": Q("species", "int", shape=('n_atoms',), description="Species of the atom (normally the atomic number Z, 0 or negative for unidentifed species or particles that are not atoms."),
        "supercell_matrix": Q("supercell_matrix", "int", shape=(3, 3), description="Specifies the matrix that transforms the unit-cell into the super-cell in which the actual calculation is performed."),
        "symmorphic": Q("symmorphic", "bool", description="Specifies if the space group is symmorphic. Set to True if all translations are zero."),
        "velocities": Q("velocities", "float", unit="meter / second", shape=('n_atoms', 3), description="Velocities of the nuclei, defined as the change in cartesian coordinates of the nuclei with respect to time."),
        "wyckoff_letters": Q("wyckoff_letters", "str", shape=('n_atoms',), description="Wyckoff letters corresponding to each atom.")},
        {},
        "Describes the atomic structure of the physical system. This includes the atom positions, lattice vectors, etc.",
    )

Atoms._m_definition.cls = Atoms


class AtomsGroup(_data.ArchiveSection):
    """Describes a group of atoms which may constitute a sub system as in the case of a molecule."""

    __slots__ = ()
    atom_indices: list[int]
    bond_list: int
    composition_formula: str
    index: int
    is_molecule: bool
    label: str
    n_atoms: int
    type: str
    atoms_group: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.system.AtomsGroup",
        {"atom_indices": Q("atom_indices", "int", shape=('n_atoms',), description="Indices of the atoms in the group with respect to the system."),
        "bond_list": Q("bond_list", "int", description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within this atoms_group."),
        "composition_formula": Q("composition_formula", "str", description="The overall composition of the group with respect to its subgroups. The syntax for a groups composed of X and Y with x and y components of each, respectively, is X(x)Y(y)."),
        "index": Q("index", "int", description="Index of the group with respect to its parent group."),
        "is_molecule": Q("is_molecule", "bool", description="Denotes if the atoms in this group represent a molecule. That is, all atoms in the group are connected via bonds, and no other atoms contain bonds with these atoms."),
        "label": Q("label", "str", description="Label of the group."),
        "n_atoms": Q("n_atoms", "int", description="The total number of atoms in the group."),
        "type": Q("type", "str", description="Type of the group.")},
        {"atoms_group": S("atoms_group", "nomad.datamodel.metainfo.system.AtomsGroup", True)},
        "Describes a group of atoms which may constitute a sub system as in the case of a molecule.",
    )

AtomsGroup._m_definition.cls = AtomsGroup


class TabularTree(Section):
    """NOMAD section ``nomad.datamodel.metainfo.tabulartree.TabularTree``."""

    __slots__ = ()
    name: str
    info: TabularTreeNodeInfo
    nodes: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.tabulartree.TabularTree",
        {"name": Q("name", "str")},
        {"info": S("info", "nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo", False),
        "nodes": S("nodes", "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel1", True)},
        "",
    )

TabularTree._m_definition.cls = TabularTree


class TabularTreeLevel1(Section):
    """NOMAD section ``nomad.datamodel.metainfo.tabulartree.TabularTreeLevel1``."""

    __slots__ = ()
    name: str
    info: TabularTreeNodeInfo
    nodes: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel1",
        {"name": Q("name", "str")},
        {"info": S("info", "nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo", False),
        "nodes": S("nodes", "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel2", True)},
        "",
    )

TabularTreeLevel1._m_definition.cls = TabularTreeLevel1


class TabularTreeLevel2(Section):
    """NOMAD section ``nomad.datamodel.metainfo.tabulartree.TabularTreeLevel2``."""

    __slots__ = ()
    name: str
    info: TabularTreeNodeInfo
    nodes: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel2",
        {"name": Q("name", "str")},
        {"info": S("info", "nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo", False),
        "nodes": S("nodes", "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel3", True)},
        "",
    )

TabularTreeLevel2._m_definition.cls = TabularTreeLevel2


class TabularTreeLevel3(Section):
    """NOMAD section ``nomad.datamodel.metainfo.tabulartree.TabularTreeLevel3``."""

    __slots__ = ()
    name: str
    info: TabularTreeNodeInfo
    _m_definition = D(
        "nomad.datamodel.metainfo.tabulartree.TabularTreeLevel3",
        {"name": Q("name", "str")},
        {"info": S("info", "nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo", False)},
        "",
    )

TabularTreeLevel3._m_definition.cls = TabularTreeLevel3


class TabularTreeNodeInfo(Section):
    """NOMAD section ``nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo``."""

    __slots__ = ()
    description: str
    unit: str
    value: Any
    _m_definition = D(
        "nomad.datamodel.metainfo.tabulartree.TabularTreeNodeInfo",
        {"description": Q("description", "str"),
        "unit": Q("unit", "str"),
        "value": Q("value", "other")},
        {},
        "",
    )

TabularTreeNodeInfo._m_definition.cls = TabularTreeNodeInfo
