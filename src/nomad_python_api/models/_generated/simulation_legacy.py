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
from . import metainfo_common as _metainfo_common
from . import workflow as _workflow


class Atomic(Section):
    """Generic section containing the values and information reqarding an atomic quantity such as charges, forces, multipoles."""

    __slots__ = ()
    kind: str
    n_atoms: int
    n_orbitals: int
    n_spin_channels: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Atomic",
        {"kind": Q("kind", "str", description="Kind of the quantity."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of orbitals used in the projection."),
        "n_spin_channels": Q("n_spin_channels", "int", description="Number of spin channels.")},
        {},
        "Generic section containing the values and information reqarding an atomic quantity such as charges, forces, multipoles.",
    )

Atomic._m_definition.cls = Atomic


class AtomicGroup(Section):
    """Generic section containing the values and information reqarding a molecular or sub-molecular quantity that is a function of an atomic group such as radius of gyration..."""

    __slots__ = ()
    kind: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.AtomicGroup",
        {"kind": Q("kind", "str", description="Kind of the quantity.")},
        {},
        "Generic section containing the values and information reqarding a molecular or sub-molecular quantity that is a function of an atomic group such as radius of gyration...",
    )

AtomicGroup._m_definition.cls = AtomicGroup


class AtomicGroupValues(Section):
    """Generic section containing information regarding the values of a trajectory property."""

    __slots__ = ()
    atomsgroup_ref: list[ArchiveReference]
    label: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.AtomicGroupValues",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the molecule for which Rg was calculated."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property.")},
        {},
        "Generic section containing information regarding the values of a trajectory property.",
    )

AtomicGroupValues._m_definition.cls = AtomicGroupValues


class AtomicValues(Section):
    """Generic section containing information regarding the values of an atomic quantity."""

    __slots__ = ()
    atom_index: int
    atom_label: str
    lm: list[int]
    m_kind: str
    orbital: str
    spin: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.AtomicValues",
        {"atom_index": Q("atom_index", "int", description="Index of the atomic species corresponding to the atomic quantity."),
        "atom_label": Q("atom_label", "str", description="Label of the atomic species corresponding to the atomic quantity."),
        "lm": Q("lm", "int", shape=(2,), description="Tuples of $l$ and $m$ values for which the atomic quantity are given. For the quantum number $l$ the conventional meaning of azimuthal quantum number is always adopted. For the integer number $m$, besides the conventional use as…"),
        "m_kind": Q("m_kind", "str", description="String describing what the integer numbers of $m$ lm mean used in orbital projections. The allowed values are listed in the [m_kind wiki page] (https://gitlab.rzg.mpg.de/nomad-lab/nomad-meta-info/wikis/metainfo/m-kind)."),
        "orbital": Q("orbital", "str", description="String representation of the of the atomic orbital."),
        "spin": Q("spin", "int", description="Spin channel corresponding to the atomic quantity.")},
        {},
        "Generic section containing information regarding the values of an atomic quantity.",
    )

AtomicValues._m_definition.cls = AtomicValues


class BandEnergies(Section):
    """This section describes the eigenvalue spectrum for a set of kpoints given by band_energies_kpoints."""

    __slots__ = ()
    endpoints_labels: list[str]
    energies: Quantity
    kpoints: list[float]
    kpoints_multiplicities: list[float]
    kpoints_weights: list[float]
    n_bands: int
    n_kpoints: int
    n_spin_channels: int
    occupations: list[float]
    orbital_labels: list[str]
    qp_linearization_prefactor: list[float]
    value_correlation: Quantity
    value_exchange: Quantity
    value_ks: Quantity
    value_ks_xc: Quantity
    value_qp: Quantity
    value_xc: Quantity
    value_xc_potential: Quantity
    band_gap: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.BandEnergies",
        {"endpoints_labels": Q("endpoints_labels", "str", shape=(2,), description="Labels of the points along a one-dimensional path sampled in the $k$-space or $q$-space, using the conventional symbols, e.g., Gamma, K, L."),
        "energies": Q("energies", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Values of the band energies."),
        "kpoints": Q("kpoints", "float", shape=('n_kpoints', 3), description="Fractional coordinates of the $k$ or $q$ points (in the basis of the reciprocal- lattice vectors) for which the eigenvalues are evaluated."),
        "kpoints_multiplicities": Q("kpoints_multiplicities", "float", shape=('n_kpoints',), description="Multiplicities of the $k$ point (i.e., how many distinct points per cell this expands to after applying all symmetries). This defaults to 1. If expansion is performed then each point will have weight…"),
        "kpoints_weights": Q("kpoints_weights", "float", shape=('n_kpoints',), description="Weights of the $k$ points in the calculation of the band energy."),
        "n_bands": Q("n_bands", "int", description="Number of bands for which the eigenvalues are evaluated."),
        "n_kpoints": Q("n_kpoints", "int", description="Number of kpoints for which the eigenvalues are evaluated."),
        "n_spin_channels": Q("n_spin_channels", "int", description="Number of spin channels."),
        "occupations": Q("occupations", "float", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Values of the occupations of the bands."),
        "orbital_labels": Q("orbital_labels", "str", shape=('n_bands',), description="Labels corresponding to each band/orbital"),
        "qp_linearization_prefactor": Q("qp_linearization_prefactor", "float", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Values of the GW quasi particle linearization pre-factor."),
        "value_correlation": Q("value_correlation", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the GW correlation energy."),
        "value_exchange": Q("value_exchange", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the GW exchange energy."),
        "value_ks": Q("value_ks", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the Kohn-Sham energy."),
        "value_ks_xc": Q("value_ks_xc", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the Kohn-Sham exchange-correlation energy."),
        "value_qp": Q("value_qp", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the GW quasi-particle energy."),
        "value_xc": Q("value_xc", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the GW exchange-correlation energy."),
        "value_xc_potential": Q("value_xc_potential", "float", unit="joule", shape=('n_spin_channels', 'n_kpoints', 'n_bands'), description="Diagonal matrix elements of the GW exchange-correlation potential.")},
        {"band_gap": S("band_gap", "nomad.datamodel.metainfo.simulation.calculation.BandGapDeprecated", True)},
        "This section describes the eigenvalue spectrum for a set of kpoints given by band_energies_kpoints.",
    )

BandEnergies._m_definition.cls = BandEnergies


class BandGapDeprecated(_metainfo_common.PropertySection):
    """Base class for breaking up circular dependencies between BandGap, Dos, and BandStructure."""

    __slots__ = ()
    energy_highest_occupied: Quantity
    energy_lowest_unoccupied: Quantity
    index: int
    type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.BandGapDeprecated",
        {"energy_highest_occupied": Q("energy_highest_occupied", "float", unit="joule", description="The highest occupied energy."),
        "energy_lowest_unoccupied": Q("energy_lowest_unoccupied", "float", unit="joule", description="The lowest unoccupied energy."),
        "index": Q("index", "int", description="The spin channel index."),
        "type": Q("type", "enum", values=('direct', 'indirect'), description="Band gap type."),
        "value": Q("value", "float", unit="joule", description="The actual value of the band gap. Value of zero indicates a vanishing band gap and is distinct from sources lacking any band gap measurement or calculation.")},
        {},
        "Base class for breaking up circular dependencies between BandGap, Dos, and BandStructure.",
    )

BandGapDeprecated._m_definition.cls = BandGapDeprecated


class BandGap(BandGapDeprecated):
    """Contains information for each present spin channel."""

    __slots__ = ()
    provenance: ElectronicStructureProvenance
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.BandGap",
        {},
        {"provenance": S("provenance", "nomad.datamodel.metainfo.simulation.calculation.ElectronicStructureProvenance", False)},
        "Contains information for each present spin channel.",
    )

BandGap._m_definition.cls = BandGap


class BandStructure(Section):
    """This section stores information on a band structure evaluation along one-dimensional pathways in the $k$ or $q$ (reciprocal) space given in section_band_segment. Eigenvalues calculated at the actual $k$-mesh used for energy_total…"""

    __slots__ = ()
    energy_fermi: Quantity
    path_standard: str
    reciprocal_cell: Quantity
    band_gap: SectionList
    segment: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.BandStructure",
        {"energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "path_standard": Q("path_standard", "str", description="String to specify the standard used for the kpoints path within bravais lattice."),
        "reciprocal_cell": Q("reciprocal_cell", "float", unit="1 / meter", shape=(3, 3), description="The reciprocal cell within which the band structure is calculated.")},
        {"band_gap": S("band_gap", "nomad.datamodel.metainfo.simulation.calculation.BandGapDeprecated", True),
        "segment": S("segment", "nomad.datamodel.metainfo.simulation.calculation.BandEnergies", True)},
        "This section stores information on a band structure evaluation along one-dimensional pathways in the $k$ or $q$ (reciprocal) space given in section_band_segment. Eigenvalues calculated at the actual $k$-mesh used for energy_total…",
    )

BandStructure._m_definition.cls = BandStructure


class BaseCalculation(_data.ArchiveSection):
    """Contains computed properties of a configuration as defined by the corresponding section system and with the simulation method defined by section method. The references to the system and method sections are given by system_ref and…"""

    __slots__ = ()
    calculation_converged: bool
    calculations_path: list[str]
    calculations_ref: list[ArchiveReference]
    density: Quantity
    enthalpy: Quantity
    hessian_matrix: list[float]
    method_ref: ArchiveReference
    n_references: int
    pressure: Quantity
    pressure_tensor: Quantity
    spin_S2: float
    starting_calculation_ref: ArchiveReference
    step: int
    system_ref: ArchiveReference
    temperature: Quantity
    time: Quantity
    time_calculation: Quantity
    time_physical: Quantity
    virial_tensor: Quantity
    volume: Quantity
    band_gap: SectionList
    band_structure_electronic: SectionList
    band_structure_phonon: SectionList
    charges: SectionList
    density_charge: SectionList
    dos_electronic: SectionList
    dos_phonon: SectionList
    eigenvalues: SectionList
    energy: Energy
    forces: Forces
    greens_functions: SectionList
    hopping_matrix: SectionList
    multipoles: SectionList
    potential: SectionList
    radius_of_gyration: SectionList
    spectra: SectionList
    stress: Stress
    thermodynamics: SectionList
    vibrational_frequencies: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.BaseCalculation",
        {"calculation_converged": Q("calculation_converged", "bool", description="Indicates whether a the calculation is converged."),
        "calculations_path": Q("calculations_path", "str", shape=('n_references',), description="Links the current section calculation to other section calculations. Such a link is necessary for example if the referenced calculation is a self-consistent calculation that serves as a starting point or a calculation is part of a…"),
        "calculations_ref": Q("calculations_ref", "reference", shape=('n_references',), description="Links the current section calculation to other section calculations. Such a link is necessary for example if the referenced calculation is a self-consistent calculation that serves as a starting point or a calculation is part of a…"),
        "density": Q("density", "float", unit="kilogram / meter ** 3", description="Value of the density of the system."),
        "enthalpy": Q("enthalpy", "float", unit="joule", description="Value of the calculated enthalpy per cell i.e. energy_total + pressure * volume."),
        "hessian_matrix": Q("hessian_matrix", "float", shape=('number_of_atoms', 'number_of_atoms', 3, 3), description="The matrix with the second derivative of the energy with respect to atom displacements."),
        "method_ref": Q("method_ref", "reference", description="Links the calculation to a section method."),
        "n_references": Q("n_references", "int", description="Number of references to the current section calculation."),
        "pressure": Q("pressure", "float", unit="pascal", description="Value of the pressure of the system."),
        "pressure_tensor": Q("pressure_tensor", "float", unit="pascal", shape=(3, 3), description="Value of the pressure in terms of the x, y, z components of the simulation cell. Typically calculated as the difference between the kinetic energy and the virial."),
        "spin_S2": Q("spin_S2", "float", description="Stores the value of the total spin moment operator $S^2$ for the converged wavefunctions calculated with the XC_method. It can be used to calculate the spin contamination in spin-unrestricted calculations."),
        "starting_calculation_ref": Q("starting_calculation_ref", "reference", description="Links the current section calculation to the starting calculation."),
        "step": Q("step", "int", description="The number of time steps with respect to the start of the simulation."),
        "system_ref": Q("system_ref", "reference", description="Links the calculation to a section system."),
        "temperature": Q("temperature", "float", unit="kelvin", description="Value of the temperature of the system."),
        "time": Q("time", "float", unit="second", description="The elapsed simulated physical time since the start of the simulation."),
        "time_calculation": Q("time_calculation", "float", unit="second", description="Stores the wall-clock time needed to complete the calculation i.e. the real time that has elapsed from start to end of calculation."),
        "time_physical": Q("time_physical", "float", unit="second", description="The elapsed real time at the end of the calculation with respect to the start of the simulation."),
        "virial_tensor": Q("virial_tensor", "float", unit="joule", shape=(3, 3), description="Value of the virial in terms of the x, y, z components of the simulation cell. Typically calculated as the cross product between positions and forces."),
        "volume": Q("volume", "float", unit="meter ** 3", description="Value of the volume of the system.")},
        {"band_gap": S("band_gap", "nomad.datamodel.metainfo.simulation.calculation.BandGap", True),
        "band_structure_electronic": S("band_structure_electronic", "nomad.datamodel.metainfo.simulation.calculation.BandStructure", True),
        "band_structure_phonon": S("band_structure_phonon", "nomad.datamodel.metainfo.simulation.calculation.BandStructure", True),
        "charges": S("charges", "nomad.datamodel.metainfo.simulation.calculation.Charges", True),
        "density_charge": S("density_charge", "nomad.datamodel.metainfo.simulation.calculation.Density", True),
        "dos_electronic": S("dos_electronic", "nomad.datamodel.metainfo.simulation.calculation.Dos", True),
        "dos_phonon": S("dos_phonon", "nomad.datamodel.metainfo.simulation.calculation.Dos", True),
        "eigenvalues": S("eigenvalues", "nomad.datamodel.metainfo.simulation.calculation.BandEnergies", True),
        "energy": S("energy", "nomad.datamodel.metainfo.simulation.calculation.Energy", False),
        "forces": S("forces", "nomad.datamodel.metainfo.simulation.calculation.Forces", False),
        "greens_functions": S("greens_functions", "nomad.datamodel.metainfo.simulation.calculation.GreensFunctions", True),
        "hopping_matrix": S("hopping_matrix", "nomad.datamodel.metainfo.simulation.method.HoppingMatrix", True),
        "multipoles": S("multipoles", "nomad.datamodel.metainfo.simulation.calculation.Multipoles", True),
        "potential": S("potential", "nomad.datamodel.metainfo.simulation.calculation.Potential", True),
        "radius_of_gyration": S("radius_of_gyration", "nomad.datamodel.metainfo.simulation.calculation.RadiusOfGyration", True),
        "spectra": S("spectra", "nomad.datamodel.metainfo.simulation.calculation.Spectra", True),
        "stress": S("stress", "nomad.datamodel.metainfo.simulation.calculation.Stress", False),
        "thermodynamics": S("thermodynamics", "nomad.datamodel.metainfo.simulation.calculation.Thermodynamics", True),
        "vibrational_frequencies": S("vibrational_frequencies", "nomad.datamodel.metainfo.simulation.calculation.VibrationalFrequencies", True)},
        "Contains computed properties of a configuration as defined by the corresponding section system and with the simulation method defined by section method. The references to the system and method sections are given by system_ref and…",
    )

BaseCalculation._m_definition.cls = BaseCalculation


class Calculation(BaseCalculation):
    """Every calculation section contains the values computed during a *single configuration calculation*, i.e. a calculation performed on a given configuration of the system (as defined in section_system) and a given computational method…"""

    __slots__ = ()
    n_scf_iterations: int
    scf_iteration: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Calculation",
        {"n_scf_iterations": Q("n_scf_iterations", "int", description="Gives the number of performed self-consistent field (SCF) iterations.")},
        {"scf_iteration": S("scf_iteration", "nomad.datamodel.metainfo.simulation.calculation.ScfIteration", True)},
        "Every calculation section contains the values computed during a *single configuration calculation*, i.e. a calculation performed on a given configuration of the system (as defined in section_system) and a given computational method…",
    )

Calculation._m_definition.cls = Calculation


class Charges(Atomic):
    """Section describing the charges on the atoms obtained through a given analysis method. Also contains information on the orbital projection of charges."""

    __slots__ = ()
    analysis_method: str
    n_electrons: list[float]
    spins: list[float]
    total: Quantity
    value: Quantity
    orbital_projected: SectionList
    spin_projected: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Charges",
        {"analysis_method": Q("analysis_method", "str", description="Analysis method employed in evaluating the atom and partial charges."),
        "n_electrons": Q("n_electrons", "float", shape=('n_atoms',), description="Value of the number of electrons on the atoms."),
        "spins": Q("spins", "float", shape=('n_atoms',), description="Value of the atomic spins."),
        "total": Q("total", "float", unit="coulomb", description="Value of the total charge of the system."),
        "value": Q("value", "float", unit="coulomb", shape=('n_atoms',), description="Value of the atomic charges calculated through analysis_method.")},
        {"orbital_projected": S("orbital_projected", "nomad.datamodel.metainfo.simulation.calculation.ChargesValue", True),
        "spin_projected": S("spin_projected", "nomad.datamodel.metainfo.simulation.calculation.ChargesValue", True)},
        "Section describing the charges on the atoms obtained through a given analysis method. Also contains information on the orbital projection of charges.",
    )

Charges._m_definition.cls = Charges


class ChargesValue(AtomicValues):
    """Contains information on the charge on an atom or projected onto an orbital."""

    __slots__ = ()
    n_electrons: float
    spin_z: float
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.ChargesValue",
        {"n_electrons": Q("n_electrons", "float", description="Value of the number of electrons projected on atom and orbital."),
        "spin_z": Q("spin_z", "float", description="Value of the azimuthal spin projected on atom and orbital."),
        "value": Q("value", "float", unit="coulomb", description="Value of the charge projected on atom and orbital.")},
        {},
        "Contains information on the charge on an atom or projected onto an orbital.",
    )

ChargesValue._m_definition.cls = ChargesValue


class Volumetric(Section):
    """Section defining a set of volumetric data on a uniform real-space grid. Kind should be specified if the data is not explicitly defined by a metainfo class."""

    __slots__ = ()
    displacements: Quantity
    kind: str
    multiplicity: int
    n_x: int
    n_y: int
    n_z: int
    origin: Quantity
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Volumetric",
        {"displacements": Q("displacements", "float", unit="meter", shape=(3, 3), description="displacement vectors between grid points along each axis; same indexing rules as lattice_vectors. In many cases, displacements and number of points are related to lattice_vectors through: [displacement] * [number of points + N] =…"),
        "kind": Q("kind", "str", description="The kind of function if not already defined."),
        "multiplicity": Q("multiplicity", "int", description="Number of functions stored."),
        "n_x": Q("n_x", "int", description="number of points along x axis"),
        "n_y": Q("n_y", "int", description="number of points along y axis"),
        "n_z": Q("n_z", "int", description="number of points along z axis"),
        "origin": Q("origin", "float", unit="meter", shape=(3,), description="location of the first grid point; same coordinate system as atom_positions when applicable."),
        "value": Q("value", "float", shape=('multiplicity', 'n_x', 'n_y', 'n_z'), description="Values of the volumetric data defined by kind.")},
        {},
        "Section defining a set of volumetric data on a uniform real-space grid. Kind should be specified if the data is not explicitly defined by a metainfo class.",
    )

Volumetric._m_definition.cls = Volumetric


class Density(Volumetric):
    """Section containing the values of the density evaluated on a uniform real-space grid."""

    __slots__ = ()
    value: Quantity
    value_hdf5: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Density",
        {"value": Q("value", "float", unit="1 / meter ** 3", shape=('multiplicity', 'n_x', 'n_y', 'n_z'), description="Values of the potential evaluated at each grid point."),
        "value_hdf5": Q("value_hdf5", "str", description="Specifies the HDF5 file and the path to the value in the file .")},
        {},
        "Section containing the values of the density evaluated on a uniform real-space grid.",
    )

Density._m_definition.cls = Density


class Dos(Atomic):
    """Section containing information of an electronic-energy or phonon density of states (DOS) evaluation per spin channel."""

    __slots__ = ()
    energies: Quantity
    energy_fermi: Quantity
    energy_ref: Quantity
    n_energies: int
    spin_channel: int
    atom_projected: SectionList
    band_gap: SectionList
    fingerprint: DosFingerprint
    orbital_projected: SectionList
    species_projected: SectionList
    total: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Dos",
        {"energies": Q("energies", "float", unit="joule", shape=('n_energies',), description="Contains the set of discrete energy values for the DOS."),
        "energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "energy_ref": Q("energy_ref", "float", unit="joule", description="Energy level denoting the origin along the energy axis, used for comparison and visualization. It is defined as the energy_highest_occupied and does not necessarily coincide with energy_fermi."),
        "n_energies": Q("n_energies", "int", description="Gives the number of energy values for the DOS, see energies."),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding DOS. It can take values of 0 or 1.")},
        {"atom_projected": S("atom_projected", "nomad.datamodel.metainfo.simulation.calculation.DosValues", True),
        "band_gap": S("band_gap", "nomad.datamodel.metainfo.simulation.calculation.BandGapDeprecated", True),
        "fingerprint": S("fingerprint", "nomad.datamodel.metainfo.simulation.calculation.DosFingerprint", False),
        "orbital_projected": S("orbital_projected", "nomad.datamodel.metainfo.simulation.calculation.DosValues", True),
        "species_projected": S("species_projected", "nomad.datamodel.metainfo.simulation.calculation.DosValues", True),
        "total": S("total", "nomad.datamodel.metainfo.simulation.calculation.DosValues", True)},
        "Section containing information of an electronic-energy or phonon density of states (DOS) evaluation per spin channel.",
    )

Dos._m_definition.cls = Dos


class DosFingerprint(Section):
    """Section for the fingerprint of the electronic density-of-states (DOS). DOS fingerprints are a modification of the D-Fingerprints reported in Chem. Mater. 2015, 27, 3, 735–743 (doi:10.1021/cm503507h). The fingerprint consists of a binary…"""

    __slots__ = ()
    bins: str
    filling_factor: float
    grid_id: str
    indices: list[int]
    stepsize: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.DosFingerprint",
        {"bins": Q("bins", "str", description="Byte representation of the DOS fingerprint."),
        "filling_factor": Q("filling_factor", "float", description="Proportion of 1 bins in the DOS fingerprint."),
        "grid_id": Q("grid_id", "str", description="Identifier of the DOS grid that was used for the creation of the fingerprint. Similarity can only be calculated if the same grid was used for both fingerprints."),
        "indices": Q("indices", "int", shape=(2,), description="Indices used to compare DOS fingerprints of different energy ranges."),
        "stepsize": Q("stepsize", "float", description="Stepsize of interpolation in the first step of the generation of DOS fingerprints.")},
        {},
        "Section for the fingerprint of the electronic density-of-states (DOS). DOS fingerprints are a modification of the D-Fingerprints reported in Chem. Mater. 2015, 27, 3, 735–743 (doi:10.1021/cm503507h). The fingerprint consists of a binary…",
    )

DosFingerprint._m_definition.cls = DosFingerprint


class DosValues(AtomicValues):
    """Section containing information regarding the values of the density of states (DOS)."""

    __slots__ = ()
    normalization_factor: float
    phonon_mode: str
    value: Quantity
    value_integrated: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.DosValues",
        {"normalization_factor": Q("normalization_factor", "float", description="Normalization factor for DOS values to get a cell-independent intensive DOS, defined as the DOS integral from the lowest energy state to the Fermi level for a neutrally charged system."),
        "phonon_mode": Q("phonon_mode", "str", description="Phonon mode corresponding to the DOS used for phonon projections."),
        "value": Q("value", "float", unit="1 / joule", shape=('n_energies',), description="Values of DOS, i.e. number of states for a given energy. The set of discrete energy values is given in energies."),
        "value_integrated": Q("value_integrated", "float", shape=('n_energies',), description="A cumulative DOS starting from the mimunum energy available up to the energy level specified in `energies`.")},
        {},
        "Section containing information regarding the values of the density of states (DOS).",
    )

DosValues._m_definition.cls = DosValues


class ElectronicStructureProvenance(_metainfo_common.ProvenanceTracker):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.calculation.ElectronicStructureProvenance``."""

    __slots__ = ()
    band_structure: ArchiveReference
    dos: ArchiveReference
    methodology: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.ElectronicStructureProvenance",
        {"band_structure": Q("band_structure", "reference"),
        "dos": Q("dos", "reference"),
        "methodology": Q("methodology", "reference", description="Reference to the specific method section.")},
        {},
        "",
    )

ElectronicStructureProvenance._m_definition.cls = ElectronicStructureProvenance


class Energy(Section):
    """Section containing all energy types and contributions."""

    __slots__ = ()
    change: Quantity
    chemical_potential: Quantity
    enthalpy: Quantity
    entropy: Quantity
    fermi: Quantity
    highest_occupied: Quantity
    internal: Quantity
    lowest_unoccupied: Quantity
    contributions: SectionList
    correction_entropy: EnergyEntry
    correction_hartree: EnergyEntry
    correction_xc: EnergyEntry
    correlation: EnergyEntry
    coulomb: EnergyEntry
    current: EnergyEntry
    double_counting: EnergyEntry
    electronic: EnergyEntry
    electrostatic: EnergyEntry
    ewald: EnergyEntry
    exchange: EnergyEntry
    free: EnergyEntry
    hartree_fock_x_scaled: EnergyEntry
    kinetic: EnergyEntry
    kinetic_electronic: EnergyEntry
    madelung: EnergyEntry
    nuclear_repulsion: EnergyEntry
    potential: EnergyEntry
    pressure_volume_work: EnergyEntry
    sum_eigenvalues: EnergyEntry
    total: EnergyEntry
    total_t0: EnergyEntry
    types: SectionList
    van_der_waals: EnergyEntry
    xc: EnergyEntry
    xc_potential: EnergyEntry
    zero_point: EnergyEntry
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Energy",
        {"change": Q("change", "float", unit="joule", description="Stores the change of total energy with respect to the previous step."),
        "chemical_potential": Q("chemical_potential", "float", unit="joule", description="Value of the chemical potential."),
        "enthalpy": Q("enthalpy", "float", unit="joule", description="Value of the calculated enthalpy per cell i.e. energy_total + pressure * volume."),
        "entropy": Q("entropy", "float", unit="joule / kelvin", description="Value of the entropy."),
        "fermi": Q("fermi", "float", unit="joule", description="Fermi energy (separates occupied from unoccupied single-particle states)"),
        "highest_occupied": Q("highest_occupied", "float", unit="joule", description="The highest occupied energy."),
        "internal": Q("internal", "float", unit="joule", description="Value of the internal energy."),
        "lowest_unoccupied": Q("lowest_unoccupied", "float", unit="joule", description="The lowest unoccupied energy.")},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", True),
        "correction_entropy": S("correction_entropy", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "correction_hartree": S("correction_hartree", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "correction_xc": S("correction_xc", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "correlation": S("correlation", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "coulomb": S("coulomb", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "current": S("current", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "double_counting": S("double_counting", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "electronic": S("electronic", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "electrostatic": S("electrostatic", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "ewald": S("ewald", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "exchange": S("exchange", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "free": S("free", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "hartree_fock_x_scaled": S("hartree_fock_x_scaled", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "kinetic": S("kinetic", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "kinetic_electronic": S("kinetic_electronic", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "madelung": S("madelung", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "nuclear_repulsion": S("nuclear_repulsion", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "potential": S("potential", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "pressure_volume_work": S("pressure_volume_work", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "sum_eigenvalues": S("sum_eigenvalues", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "total": S("total", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "total_t0": S("total_t0", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "types": S("types", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", True),
        "van_der_waals": S("van_der_waals", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "xc": S("xc", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "xc_potential": S("xc_potential", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False),
        "zero_point": S("zero_point", "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry", False)},
        "Section containing all energy types and contributions.",
    )

Energy._m_definition.cls = Energy


class EnergyEntry(Atomic):
    """Section describing a type of energy or a contribution to the total energy."""

    __slots__ = ()
    correction: Quantity
    kinetic: Quantity
    long_range: Quantity
    potential: Quantity
    reference: Quantity
    short_range: Quantity
    value: Quantity
    value_per_atom: Quantity
    values_per_atom: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.EnergyEntry",
        {"correction": Q("correction", "float", unit="joule", description="Value of the correction to the energy."),
        "kinetic": Q("kinetic", "float", unit="joule", description="Value of the kinetic energy."),
        "long_range": Q("long_range", "float", unit="joule", description="Value of the long range contributions to the energy."),
        "potential": Q("potential", "float", unit="joule", description="Value of the potential energy."),
        "reference": Q("reference", "float", unit="joule", description="Value of the reference energy to be subtracted from value to obtain a code-independent value of the energy."),
        "short_range": Q("short_range", "float", unit="joule", description="Value of the short range contributions to the energy."),
        "value": Q("value", "float", unit="joule", description="Value of the energy of the unit cell."),
        "value_per_atom": Q("value_per_atom", "float", unit="joule", description="Value of the energy normalized by the total number of atoms in the simulation cell."),
        "values_per_atom": Q("values_per_atom", "float", unit="joule", shape=('n_atoms',), description="Value of the atom-resolved energies.")},
        {},
        "Section describing a type of energy or a contribution to the total energy.",
    )

EnergyEntry._m_definition.cls = EnergyEntry


class Forces(Section):
    """Section containing all forces types and contributions."""

    __slots__ = ()
    contributions: SectionList
    free: ForcesEntry
    t0: ForcesEntry
    total: ForcesEntry
    types: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Forces",
        {},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry", True),
        "free": S("free", "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry", False),
        "t0": S("t0", "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry", False),
        "total": S("total", "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry", False),
        "types": S("types", "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry", True)},
        "Section containing all forces types and contributions.",
    )

Forces._m_definition.cls = Forces


class ForcesEntry(Atomic):
    """Section describing a contribution to or type of atomic forces."""

    __slots__ = ()
    value: Quantity
    value_raw: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.ForcesEntry",
        {"value": Q("value", "float", unit="newton", shape=('n_atoms', 3), description="Value of the forces acting on the atoms. This is calculated as minus gradient of the corresponding energy type or contribution **including** constraints, if present. The derivatives with respect to displacements of nuclei are evaluated…"),
        "value_raw": Q("value_raw", "float", unit="newton", shape=('n_atoms', 3), description="Value of the forces acting on the atoms **not including** such as fixed atoms, distances, angles, dihedrals, etc.")},
        {},
        "Section describing a contribution to or type of atomic forces.",
    )

ForcesEntry._m_definition.cls = ForcesEntry


class GreensFunctions(Section):
    """Green's functions properties in different time/frequency basis."""

    __slots__ = ()
    chemical_potential: Quantity
    frequencies: list[float]
    greens_function_freq: list[Any]
    greens_function_iw: list[Any]
    greens_function_tau: list[Any]
    hybridization_function_freq: list[Any]
    hybridization_function_iw: list[Any]
    matsubara_freq: list[float]
    orbital_occupations: list[float]
    quasiparticle_weights: list[float]
    self_energy_freq: list[Any]
    self_energy_iw: list[Any]
    tau: list[float]
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.GreensFunctions",
        {"chemical_potential": Q("chemical_potential", "float", unit="joule", description="Chemical potential."),
        "frequencies": Q("frequencies", "float", shape=('n_frequencies',), description="Real space frequencies."),
        "greens_function_freq": Q("greens_function_freq", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', 'n_frequencies'), description="Green's function tensor in real frequencies."),
        "greens_function_iw": Q("greens_function_iw", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', '*'), description="Green's function tensor in Matsubara frequencies."),
        "greens_function_tau": Q("greens_function_tau", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', 'n_tau'), description="Green's function tensor in tau (imaginary time)."),
        "hybridization_function_freq": Q("hybridization_function_freq", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', 'n_frequencies'), description="Hybridization function tensor in real frequencies."),
        "hybridization_function_iw": Q("hybridization_function_iw", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', '*'), description="Hybridization function tensor in Matsubara frequencies."),
        "matsubara_freq": Q("matsubara_freq", "float", shape=('*',), description="Matsubara frequencies (imaginary frequencies). Can be either positives or both positives and negatives."),
        "orbital_occupations": Q("orbital_occupations", "float", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals'), description="Orbital occupation per correlated atom in the unit cell and per spin."),
        "quasiparticle_weights": Q("quasiparticle_weights", "float", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals'), description="Quasiparticle weights of each orbital per site and spin. Calculated from: Z = inv(1.0 - d [Re Sigma] / dw at w=0) it takes values ∈ [0.0, 1.0], being Z=1 non-correlated, and Z=0 in a Mott state."),
        "self_energy_freq": Q("self_energy_freq", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', 'n_frequencies'), description="Self-energy tensor in real frequencies."),
        "self_energy_iw": Q("self_energy_iw", "other", shape=('n_atoms_per_unit_cell', 2, 'n_correlated_orbitals', '*'), description="Self-energy tensor in Matsubara frequencies."),
        "tau": Q("tau", "float", shape=('n_tau',), description="Imaginary times."),
        "type": Q("type", "enum", values=('impurity', 'lattice'), description="Type of Green's function calculated from the mapping of the Hubbard-Kanamori model into the Anderson impurity model. These calculations are converged if both types of Green's functions converge to each other (G_impurity == G_lattice).")},
        {},
        "Green's functions properties in different time/frequency basis.",
    )

GreensFunctions._m_definition.cls = GreensFunctions


class Multipoles(Section):
    """Section containing the multipoles (dipoles, quadrupoles, ...) for each atom."""

    __slots__ = ()
    kind: str
    dipole: MultipolesEntry
    higher_order: SectionList
    octupole: MultipolesEntry
    quadrupole: MultipolesEntry
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Multipoles",
        {"kind": Q("kind", "str", description="Kind of the multipoles being described.")},
        {"dipole": S("dipole", "nomad.datamodel.metainfo.simulation.calculation.MultipolesEntry", False),
        "higher_order": S("higher_order", "nomad.datamodel.metainfo.simulation.calculation.MultipolesEntry", True),
        "octupole": S("octupole", "nomad.datamodel.metainfo.simulation.calculation.MultipolesEntry", False),
        "quadrupole": S("quadrupole", "nomad.datamodel.metainfo.simulation.calculation.MultipolesEntry", False)},
        "Section containing the multipoles (dipoles, quadrupoles, ...) for each atom.",
    )

Multipoles._m_definition.cls = Multipoles


class MultipolesEntry(Atomic):
    """Section describing a multipole term. The unit of the values are given by C * m ^ n, where n = 1 for dipole, 2 for quadrupole, etc."""

    __slots__ = ()
    n_multipoles: int
    origin: Quantity
    total: list[float]
    value: list[float]
    orbital_projected: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.MultipolesEntry",
        {"n_multipoles": Q("n_multipoles", "int", description="Number of multipoles."),
        "origin": Q("origin", "float", unit="meter", shape=(3,), description="Origin in cartesian space."),
        "total": Q("total", "float", shape=('n_multipoles',), description="Total value of the multipoles."),
        "value": Q("value", "float", shape=('n_atoms', 'n_multipoles'), description="Value of the multipoles projected unto the atoms.")},
        {"orbital_projected": S("orbital_projected", "nomad.datamodel.metainfo.simulation.calculation.MultipolesValues", True)},
        "Section describing a multipole term. The unit of the values are given by C * m ^ n, where n = 1 for dipole, 2 for quadrupole, etc.",
    )

MultipolesEntry._m_definition.cls = MultipolesEntry


class MultipolesValues(AtomicValues):
    """Section containing the values of the multipoles projected unto an atom or orbital."""

    __slots__ = ()
    value: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.MultipolesValues",
        {"value": Q("value", "float", description="Value of the multipole.")},
        {},
        "Section containing the values of the multipoles projected unto an atom or orbital.",
    )

MultipolesValues._m_definition.cls = MultipolesValues


class Potential(Volumetric):
    """Section containing all potential types."""

    __slots__ = ()
    effective: SectionList
    hartree: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Potential",
        {},
        {"effective": S("effective", "nomad.datamodel.metainfo.simulation.calculation.PotentialValue", True),
        "hartree": S("hartree", "nomad.datamodel.metainfo.simulation.calculation.PotentialValue", True)},
        "Section containing all potential types.",
    )

Potential._m_definition.cls = Potential


class PotentialValue(Volumetric):
    """Section containing the values of the potential evaluated on a uniform real-space grid."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.PotentialValue",
        {"value": Q("value", "float", unit="joule / meter ** 3", shape=('multiplicity', 'n_x', 'n_y', 'n_z'), description="Values of the potential evaluated at each grid point.")},
        {},
        "Section containing the values of the potential evaluated on a uniform real-space grid.",
    )

PotentialValue._m_definition.cls = PotentialValue


class RadiusOfGyration(AtomicGroup):
    """Section containing information about the calculation of radius of gyration (Rg)."""

    __slots__ = ()
    radius_of_gyration_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.RadiusOfGyration",
        {},
        {"radius_of_gyration_values": S("radius_of_gyration_values", "nomad.datamodel.metainfo.simulation.calculation.RadiusOfGyrationValues", True)},
        "Section containing information about the calculation of radius of gyration (Rg).",
    )

RadiusOfGyration._m_definition.cls = RadiusOfGyration


class RadiusOfGyrationValues(AtomicGroupValues):
    """Section containing information regarding the values of radius of gyration (Rg)."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.RadiusOfGyrationValues",
        {"value": Q("value", "float", unit="meter", description="Value of Rg.")},
        {},
        "Section containing information regarding the values of radius of gyration (Rg).",
    )

RadiusOfGyrationValues._m_definition.cls = RadiusOfGyrationValues


class ScfIteration(BaseCalculation):
    """Every scf_iteration section represents a self-consistent field (SCF) iteration, and gives detailed information on the SCF procedure of the specified quantities."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.ScfIteration",
        {},
        {},
        "Every scf_iteration section represents a self-consistent field (SCF) iteration, and gives detailed information on the SCF procedure of the specified quantities.",
    )

ScfIteration._m_definition.cls = ScfIteration


class Spectra(_data.ArchiveSection):
    """Section containing the spectra properties."""

    __slots__ = ()
    energy_zero_ref: Quantity
    excitation_energies: Quantity
    intensities: list[float]
    intensities_units: str
    n_energies: int
    oscillator_strengths: list[float]
    transition_dipole_moments: Quantity
    type: str
    provenance: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Spectra",
        {"energy_zero_ref": Q("energy_zero_ref", "float", unit="joule", description="Reference energy to set the origin of the spectra to 0 eV."),
        "excitation_energies": Q("excitation_energies", "float", unit="joule", shape=('n_energies',), description="Excitation energies."),
        "intensities": Q("intensities", "float", shape=('n_energies',), description="Excitation intensities in arbitrary units."),
        "intensities_units": Q("intensities_units", "str", description="Units in which the intensities of the spectra are returned by a calculation. The typical units for the dielectric constant are `F/m`."),
        "n_energies": Q("n_energies", "int", description="Number of excited states."),
        "oscillator_strengths": Q("oscillator_strengths", "float", shape=('n_energies',), description="Excited states oscillator strengths."),
        "transition_dipole_moments": Q("transition_dipole_moments", "float", unit="coulomb * meter", shape=('n_energies', 3), description="Transition dipole moments."),
        "type": Q("type", "str", description="A string identifier for the type of spectrum: XAS, RIXS, XES, ARPES, etc.")},
        {"provenance": S("provenance", "nomad.datamodel.metainfo.simulation.calculation.ElectronicStructureProvenance", True)},
        "Section containing the spectra properties.",
    )

Spectra._m_definition.cls = Spectra


class Stress(Section):
    """Section containing all stress types and contributions."""

    __slots__ = ()
    contributions: SectionList
    total: StressEntry
    types: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Stress",
        {},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.calculation.StressEntry", True),
        "total": S("total", "nomad.datamodel.metainfo.simulation.calculation.StressEntry", False),
        "types": S("types", "nomad.datamodel.metainfo.simulation.calculation.StressEntry", True)},
        "Section containing all stress types and contributions.",
    )

Stress._m_definition.cls = Stress


class StressEntry(Atomic):
    """Section describing a contribution to or a type of stress."""

    __slots__ = ()
    value: Quantity
    values_per_atom: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.StressEntry",
        {"value": Q("value", "float", unit="joule / meter ** 3", shape=(3, 3), description="Value of the stress on the simulation cell. It is given as the functional derivative of the corresponding energy with respect to the deformation tensor."),
        "values_per_atom": Q("values_per_atom", "float", unit="joule / meter ** 3", shape=('number_of_atoms', 3, 3), description="Value of the atom-resolved stresses.")},
        {},
        "Section describing a contribution to or a type of stress.",
    )

StressEntry._m_definition.cls = StressEntry


class Thermodynamics(Section):
    """Section containing results related to a thermodynamics calculation."""

    __slots__ = ()
    chemical_potential: Quantity
    enthalpy: Quantity
    entropy: Quantity
    heat_capacity_c_p: Quantity
    heat_capacity_c_v: Quantity
    internal_energy: Quantity
    kinetic_energy: Quantity
    potential_energy: Quantity
    pressure: Quantity
    temperature: Quantity
    time_step: int
    vibrational_free_energy_at_constant_volume: Quantity
    volume: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.Thermodynamics",
        {"chemical_potential": Q("chemical_potential", "float", unit="joule", description="Value of the chemical potential."),
        "enthalpy": Q("enthalpy", "float", unit="joule", description="Value of the calculated enthalpy per cell i.e. energy_total + pressure * volume."),
        "entropy": Q("entropy", "float", unit="joule / kelvin", description="Value of the entropy."),
        "heat_capacity_c_p": Q("heat_capacity_c_p", "float", unit="joule / kelvin", description="Stores the heat capacity per cell unit at constant pressure."),
        "heat_capacity_c_v": Q("heat_capacity_c_v", "float", unit="joule / kelvin", description="Stores the heat capacity per cell unit at constant volume."),
        "internal_energy": Q("internal_energy", "float", unit="joule", description="Value of the internal energy."),
        "kinetic_energy": Q("kinetic_energy", "float", unit="joule", description="Value of the kinetic energy."),
        "potential_energy": Q("potential_energy", "float", unit="joule", description="Value of the potential energy."),
        "pressure": Q("pressure", "float", unit="pascal", description="Value of the pressure of the system."),
        "temperature": Q("temperature", "float", unit="kelvin", description="Value of the temperature of the system at which the properties are calculated."),
        "time_step": Q("time_step", "int", description="The number of time steps with respect to the start of the calculation."),
        "vibrational_free_energy_at_constant_volume": Q("vibrational_free_energy_at_constant_volume", "float", unit="joule", description="Value of the vibrational free energy per cell unit at constant volume."),
        "volume": Q("volume", "float", unit="meter ** 3", description="Value of the volume of the system at which the properties are calculated.")},
        {},
        "Section containing results related to a thermodynamics calculation.",
    )

Thermodynamics._m_definition.cls = Thermodynamics


class VibrationalFrequencies(Section):
    """Section containing results related to vibrational frequencies."""

    __slots__ = ()
    n_frequencies: int
    value: Quantity
    infrared: VibrationalFrequenciesValues
    raman: VibrationalFrequenciesValues
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.VibrationalFrequencies",
        {"n_frequencies": Q("n_frequencies", "int", description="Number of vibration frequencies"),
        "value": Q("value", "float", unit="1 / meter", shape=('n_frequencies',), description="Values of vibrational frequencies (m-1)")},
        {"infrared": S("infrared", "nomad.datamodel.metainfo.simulation.calculation.VibrationalFrequenciesValues", False),
        "raman": S("raman", "nomad.datamodel.metainfo.simulation.calculation.VibrationalFrequenciesValues", False)},
        "Section containing results related to vibrational frequencies.",
    )

VibrationalFrequencies._m_definition.cls = VibrationalFrequencies


class VibrationalFrequenciesValues(Section):
    """Section describing a vibrational spectrum."""

    __slots__ = ()
    activity: list[str]
    description: str
    intensity: list[float]
    kind: str
    n_vibrations: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.calculation.VibrationalFrequenciesValues",
        {"activity": Q("activity", "str", shape=('n_vibrations',), description="Describes the activity corresponding to each of the value of the vibration spectrum."),
        "description": Q("description", "str", description="Short description of the vibration."),
        "intensity": Q("intensity", "float", shape=('n_vibrations',), description="Intensity of the vibration."),
        "kind": Q("kind", "str", description="Kind of the vibration."),
        "n_vibrations": Q("n_vibrations", "int", description="Number of values in the vibration spectrum.")},
        {},
        "Section describing a vibrational spectrum.",
    )

VibrationalFrequenciesValues._m_definition.cls = VibrationalFrequenciesValues


class Adsorption(Section):
    """Section containing results of a surface adsorption workflow."""

    __slots__ = ()
    adsorbate: str
    adsorption_energies: Quantity
    adsorption_sites: list[float]
    n_sites: int
    slab: str
    slab_miller_index: list[int]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Adsorption",
        {"adsorbate": Q("adsorbate", "str", description="Chemical formula of the adsorbate molecule."),
        "adsorption_energies": Q("adsorption_energies", "float", unit="joule", shape=('n_sites',), description="Calculated value of the adsorption energy corresponding to each site."),
        "adsorption_sites": Q("adsorption_sites", "float", shape=('n_sites',), description="Coordinates of the adsorption sites corresponding to a minimum energy."),
        "n_sites": Q("n_sites", "int", description="Number of sites for which the adsorption energy is evaluated."),
        "slab": Q("slab", "str", description="Chemical formula of the slab."),
        "slab_miller_index": Q("slab_miller_index", "int", shape=(3,), description="Miller index of the slab.")},
        {},
        "Section containing results of a surface adsorption workflow.",
    )

Adsorption._m_definition.cls = Adsorption


class BarostatParameters(Section):
    """Section containing the parameters pertaining to the barostat for a molecular dynamics run."""

    __slots__ = ()
    barostat_type: str
    compressibility: Quantity
    coupling_constant: Quantity
    coupling_type: str
    reference_pressure: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.BarostatParameters",
        {"barostat_type": Q("barostat_type", "enum", values=('berendsen', 'martyna_tuckerman_tobias_klein', 'nose_hoover', 'parrinello_rahman', 'stochastic_cell_rescaling'), description="The name of the barostat used for temperature control. If skipped or an empty string is used, it means no barostat was applied."),
        "compressibility": Q("compressibility", "float", unit="1 / pascal", shape=(3, 3), description="An estimate of the system's compressibility, used for box rescaling, stored in a 3x3 matrix indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. If None, it may…"),
        "coupling_constant": Q("coupling_constant", "float", unit="second", shape=(3, 3), description="The time constants for pressure coupling, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. 0 values along the off-diagonal indicate…"),
        "coupling_type": Q("coupling_type", "enum", values=('anisotropic', 'isotropic', 'semi_isotropic'), description="Describes the symmetry of pressure coupling. Specifics can be inferred from the `coupling constant`"),
        "reference_pressure": Q("reference_pressure", "float", unit="pascal", shape=(3, 3), description="The target pressure for the simulation, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal.")},
        {},
        "Section containing the parameters pertaining to the barostat for a molecular dynamics run.",
    )

BarostatParameters._m_definition.cls = BarostatParameters


class ConvexHull(Section):
    """Section containing results of a convex hull workflow."""

    __slots__ = ()
    compositions: list[float]
    energy_hulll: Quantity
    energy_of_formation: Quantity
    n_elements: int
    n_points: int
    references: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.ConvexHull",
        {"compositions": Q("compositions", "float", shape=('n_points', 'n_elements'), description="Normalized composition of the elements corresponding to each point for which the energies are evaluated."),
        "energy_hulll": Q("energy_hulll", "float", unit="joule", shape=('n_points',), description="Values of the energy above the convex hull corresponding to each point."),
        "energy_of_formation": Q("energy_of_formation", "float", unit="joule", shape=('n_points',), description="Values of the heat of formation corresponding to each point."),
        "n_elements": Q("n_elements", "int", description="Number of elements for which the thermal stability is evaluated. This represents the dimensionality of the convex hull."),
        "n_points": Q("n_points", "int", description="Number of points for which the energies are evaluated."),
        "references": Q("references", "str", shape=('n_elements',), description="Specifies the reference structure for each element.")},
        {},
        "Section containing results of a convex hull workflow.",
    )

ConvexHull._m_definition.cls = ConvexHull


class CorrelationFunction(Section):
    """Generic section containing information about a calculation of any time correlation function from a trajectory."""

    __slots__ = ()
    direction: str
    error_type: str
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.CorrelationFunction",
        {"direction": Q("direction", "enum", values=('x', 'xy', 'xyz', 'xz', 'y', 'yz', 'z'), description="Describes the direction in which the correlation function was calculated."),
        "error_type": Q("error_type", "str", description="Describes the type of error reported for this correlation function."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the correlation function is calculated at the molecular or atomic level.")},
        {},
        "Generic section containing information about a calculation of any time correlation function from a trajectory.",
    )

CorrelationFunction._m_definition.cls = CorrelationFunction


class CorrelationFunctionValues(Section):
    """Generic section containing information regarding the values of a correlation function."""

    __slots__ = ()
    atomsgroup_ref: list[ArchiveReference]
    label: str
    n_times: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.CorrelationFunctionValues",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the group of atoms/molecule/groups of molecules for which the property was calculated."),
        "label": Q("label", "str", description="Describes the group of atoms/molecule/groups of molecules involved in determining the property."),
        "n_times": Q("n_times", "int", description="Number of times windows for the calculation of the correlation function.")},
        {},
        "Generic section containing information regarding the values of a correlation function.",
    )

CorrelationFunctionValues._m_definition.cls = CorrelationFunctionValues


class DebyeModel(Section):
    """Section containing results of an debye-model workflow."""

    __slots__ = ()
    bulk_modulus_isothermal: Quantity
    bulk_modulus_static: Quantity
    debye_temperature: Quantity
    gruneisen_parameter: list[float]
    n_temperatures: int
    thermal_conductivity: Quantity
    thermal_expansion: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.DebyeModel",
        {"bulk_modulus_isothermal": Q("bulk_modulus_isothermal", "float", unit="pascal", shape=('n_temperatures',), description="Calculated value of the static bulk modulus."),
        "bulk_modulus_static": Q("bulk_modulus_static", "float", unit="pascal", shape=('n_temperatures',), description="Calculated value of the static bulk modulus."),
        "debye_temperature": Q("debye_temperature", "float", unit="kelvin", shape=('n_temperatures',), description="Calculated value of the Debye temperature."),
        "gruneisen_parameter": Q("gruneisen_parameter", "float", shape=('n_temperatures',), description="Calculated value of the Gruneisen parameter."),
        "n_temperatures": Q("n_temperatures", "int", description="Number of temperature evaluations."),
        "thermal_conductivity": Q("thermal_conductivity", "float", unit="kelvin * watt / meter", shape=('n_temperatures',), description="Calculated value of the thermal conductity."),
        "thermal_expansion": Q("thermal_expansion", "float", unit="1 / kelvin", shape=('n_temperatures',), description="Calculated value of the thermal expansion coefficient.")},
        {},
        "Section containing results of an debye-model workflow.",
    )

DebyeModel._m_definition.cls = DebyeModel


class Decomposition(Section):
    """Section containing information about the system to which an unstable compound will decompose to."""

    __slots__ = ()
    formula: str
    fraction: float
    system_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Decomposition",
        {"formula": Q("formula", "str", description="Chemical formula of the resulting system."),
        "fraction": Q("fraction", "float", description="Amount of the resulting system."),
        "system_ref": Q("system_ref", "reference", description="Reference to the resulting system.")},
        {},
        "Section containing information about the system to which an unstable compound will decompose to.",
    )

Decomposition._m_definition.cls = Decomposition


class DiffusionConstantValues(Section):
    """Section containing information regarding the diffusion constants."""

    __slots__ = ()
    error_type: str
    errors: list[float]
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.DiffusionConstantValues",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the diffusion constant."),
        "value": Q("value", "float", unit="meter ** 2 / second", description="Values of the diffusion constants.")},
        {},
        "Section containing information regarding the diffusion constants.",
    )

DiffusionConstantValues._m_definition.cls = DiffusionConstantValues


class EOSFit(Section):
    """Section containing results of an equation of state fit."""

    __slots__ = ()
    bulk_modulus: Quantity
    bulk_modulus_derivative: float
    equilibrium_energy: Quantity
    equilibrium_volume: Quantity
    fitted_energies: Quantity
    function_name: str
    rms_error: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.EOSFit",
        {"bulk_modulus": Q("bulk_modulus", "float", unit="pascal", description="Calculated value of the bulk modulus by fitting the volume-energy data."),
        "bulk_modulus_derivative": Q("bulk_modulus_derivative", "float", description="Calculated value of the pressure derivative of the bulk modulus."),
        "equilibrium_energy": Q("equilibrium_energy", "float", unit="joule", description="Calculated value of the equilibrium energy by fitting the volume-energy data."),
        "equilibrium_volume": Q("equilibrium_volume", "float", unit="meter ** 3", description="Calculated value of the equilibrium volume by fitting the volume-energy data."),
        "fitted_energies": Q("fitted_energies", "float", unit="joule", shape=('n_points',), description="Array of the fitted energies corresponding to each volume."),
        "function_name": Q("function_name", "str", description="Specifies the function used to perform the fitting of the volume-energy data. Value can be one of birch_euler, birch_lagrange, birch_murnaghan, mie_gruneisen, murnaghan, pack_evans_james, poirier_tarantola, tait, vinet."),
        "rms_error": Q("rms_error", "float", description="Root-mean squared value of the error in the fitting.")},
        {},
        "Section containing results of an equation of state fit.",
    )

EOSFit._m_definition.cls = EOSFit


class Elastic(Section):
    """Section containing the results of an elastic workflow."""

    __slots__ = ()
    bulk_modulus_hill: Quantity
    bulk_modulus_reuss: Quantity
    bulk_modulus_voigt: Quantity
    calculation_method: str
    compliance_matrix_second_order: Quantity
    debye_temperature: Quantity
    deformation_types: list[str]
    eigenvalues_elastic: Quantity
    elastic_anisotropy: float
    elastic_constants_gradient_matrix_second_order: Quantity
    elastic_constants_matrix_second_order: Quantity
    elastic_constants_matrix_third_order: Quantity
    elastic_constants_notation_matrix_second_order: list[str]
    elastic_constants_order: int
    energy_stress_calculator: str
    fitting_error_maximum: float
    is_mechanically_stable: bool
    n_deformations: int
    n_strains: int
    poisson_ratio_hill: float
    poisson_ratio_reuss: float
    poisson_ratio_voigt: float
    pugh_ratio_hill: float
    shear_modulus_hill: Quantity
    shear_modulus_reuss: Quantity
    shear_modulus_voigt: Quantity
    speed_sound_average: Quantity
    speed_sound_longitudinal: Quantity
    speed_sound_transverse: Quantity
    strain_maximum: float
    young_modulus_hill: Quantity
    young_modulus_reuss: Quantity
    young_modulus_voigt: Quantity
    strain_diagrams: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Elastic",
        {"bulk_modulus_hill": Q("bulk_modulus_hill", "float", unit="pascal", description="Hill bulk modulus"),
        "bulk_modulus_reuss": Q("bulk_modulus_reuss", "float", unit="pascal", description="Reuss bulk modulus"),
        "bulk_modulus_voigt": Q("bulk_modulus_voigt", "float", unit="pascal", description="Voigt bulk modulus"),
        "calculation_method": Q("calculation_method", "str", description="Method used to calculate elastic constants, can either be energy or stress."),
        "compliance_matrix_second_order": Q("compliance_matrix_second_order", "float", unit="1 / pascal", shape=(6, 6), description="Elastic compliance matrix in 1/GPa"),
        "debye_temperature": Q("debye_temperature", "float", unit="kelvin", description="Debye temperature"),
        "deformation_types": Q("deformation_types", "str", shape=('n_deformations', 6), description="deformation types"),
        "eigenvalues_elastic": Q("eigenvalues_elastic", "float", unit="pascal", shape=(6,), description="Eigenvalues of the stiffness matrix"),
        "elastic_anisotropy": Q("elastic_anisotropy", "float", description="Elastic anisotropy"),
        "elastic_constants_gradient_matrix_second_order": Q("elastic_constants_gradient_matrix_second_order", "float", unit="newton", shape=(18, 18), description="gradient of the 2nd order elastic constant (stiffness) matrix in newton"),
        "elastic_constants_matrix_second_order": Q("elastic_constants_matrix_second_order", "float", unit="pascal", shape=(6, 6), description="2nd order elastic constant (stiffness) matrix in pascals"),
        "elastic_constants_matrix_third_order": Q("elastic_constants_matrix_third_order", "float", unit="pascal", shape=(6, 6, 6), description="3rd order elastic constant (stiffness) matrix in pascals"),
        "elastic_constants_notation_matrix_second_order": Q("elastic_constants_notation_matrix_second_order", "str", shape=(6, 6), description="Symmetry of the second-order elastic constant matrix in Voigt notation"),
        "elastic_constants_order": Q("elastic_constants_order", "int", description="Order of the calculated elastic constants."),
        "energy_stress_calculator": Q("energy_stress_calculator", "str", description="Name of program used to calculate energy or stress."),
        "fitting_error_maximum": Q("fitting_error_maximum", "float", description="Maximum error in polynomial fit."),
        "is_mechanically_stable": Q("is_mechanically_stable", "bool", description="Indicates if structure is mechanically stable from the calculated values of the elastic constants."),
        "n_deformations": Q("n_deformations", "int", description="Number of deformed structures used to calculate the elastic constants. This is determined by the symmetry of the crystal."),
        "n_strains": Q("n_strains", "int", description="number of equally spaced strains applied to each deformed structure, which are generated between the maximum negative strain and the maximum positive one."),
        "poisson_ratio_hill": Q("poisson_ratio_hill", "float", description="Hill Poisson ratio"),
        "poisson_ratio_reuss": Q("poisson_ratio_reuss", "float", description="Reuss Poisson ratio"),
        "poisson_ratio_voigt": Q("poisson_ratio_voigt", "float", description="Voigt Poisson ratio"),
        "pugh_ratio_hill": Q("pugh_ratio_hill", "float", description="Pugh ratio defined as the ratio between the shear modulus and bulk modulus"),
        "shear_modulus_hill": Q("shear_modulus_hill", "float", unit="pascal", description="Hill shear modulus"),
        "shear_modulus_reuss": Q("shear_modulus_reuss", "float", unit="pascal", description="Reuss shear modulus"),
        "shear_modulus_voigt": Q("shear_modulus_voigt", "float", unit="pascal", description="Voigt shear modulus"),
        "speed_sound_average": Q("speed_sound_average", "float", unit="meter / second", description="Average speed of sound"),
        "speed_sound_longitudinal": Q("speed_sound_longitudinal", "float", unit="meter / second", description="Speed of sound along the longitudinal direction"),
        "speed_sound_transverse": Q("speed_sound_transverse", "float", unit="meter / second", description="Speed of sound along the transverse direction"),
        "strain_maximum": Q("strain_maximum", "float", description="Maximum strain applied to crystal."),
        "young_modulus_hill": Q("young_modulus_hill", "float", unit="pascal", description="Hill Young modulus"),
        "young_modulus_reuss": Q("young_modulus_reuss", "float", unit="pascal", description="Reuss Young modulus"),
        "young_modulus_voigt": Q("young_modulus_voigt", "float", unit="pascal", description="Voigt Young modulus")},
        {"strain_diagrams": S("strain_diagrams", "nomad.datamodel.metainfo.simulation.legacy_workflows.StrainDiagrams", True)},
        "Section containing the results of an elastic workflow.",
    )

Elastic._m_definition.cls = Elastic


class EnsembleProperty(Section):
    """Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average)."""

    __slots__ = ()
    error_type: str
    n_smooth: int
    n_variables: int
    type: str
    variables_name: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.EnsembleProperty",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "n_smooth": Q("n_smooth", "int", description="Number of bins over which the running average was computed for the observable `values'."),
        "n_variables": Q("n_variables", "int", description="Number of variables along which the property is determined."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level."),
        "variables_name": Q("variables_name", "str", shape=('n_variables',), description="Name/description of the independent variables along which the observable is defined.")},
        {},
        "Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average).",
    )

EnsembleProperty._m_definition.cls = EnsembleProperty


class EnsemblePropertyValues(Section):
    """Generic section containing information regarding the values of an ensemble property."""

    __slots__ = ()
    atomsgroup_ref: ArchiveReference
    frame_end: int
    frame_start: int
    label: str
    n_bins: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.EnsemblePropertyValues",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", description="References to the atoms_group section containing the group of atoms/molecule/groups of molecules for which the property was calculated."),
        "frame_end": Q("frame_end", "int", description="Trajectory frame number where the ensemble averaging ends."),
        "frame_start": Q("frame_start", "int", description="Trajectory frame number where the ensemble averaging starts."),
        "label": Q("label", "str", description="Describes the group of atoms/molecule/groups of molecules involved in determining the property."),
        "n_bins": Q("n_bins", "int", description="Number of bins.")},
        {},
        "Generic section containing information regarding the values of an ensemble property.",
    )

EnsemblePropertyValues._m_definition.cls = EnsemblePropertyValues


class EquationOfState(Section):
    """Section containing results of an equation of state workflow."""

    __slots__ = ()
    energies: Quantity
    n_points: int
    volumes: Quantity
    eos_fit: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.EquationOfState",
        {"energies": Q("energies", "float", unit="joule", shape=('n_points',), description="Array of energies corresponding to each volume."),
        "n_points": Q("n_points", "int", description="Number of volume-energy pairs in data."),
        "volumes": Q("volumes", "float", unit="meter ** 3", shape=('n_points',), description="Array of volumes per atom for which the energies are evaluated.")},
        {"eos_fit": S("eos_fit", "nomad.datamodel.metainfo.simulation.legacy_workflows.EOSFit", True)},
        "Section containing results of an equation of state workflow.",
    )

EquationOfState._m_definition.cls = EquationOfState


class GW(Section):
    """Section containing results of a GW workflow"""

    __slots__ = ()
    band_structure_dft: ArchiveReference
    band_structure_gw: ArchiveReference
    dos_dft: ArchiveReference
    dos_gw: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.GW",
        {"band_structure_dft": Q("band_structure_dft", "reference", description="DFT density of states"),
        "band_structure_gw": Q("band_structure_gw", "reference", description="DFT density of states"),
        "dos_dft": Q("dos_dft", "reference", description="DFT density of states"),
        "dos_gw": Q("dos_gw", "reference", description="GW density of states")},
        {},
        "Section containing results of a GW workflow",
    )

GW._m_definition.cls = GW


class GeometryOptimization(Section):
    """Section containing the results of a geometry_optimization workflow."""

    __slots__ = ()
    convergence_tolerance_displacement_maximum: Quantity
    convergence_tolerance_energy_difference: Quantity
    convergence_tolerance_force_maximum: Quantity
    energies: Quantity
    final_displacement_maximum: Quantity
    final_energy_difference: Quantity
    final_force_maximum: Quantity
    is_converged_geometry: bool
    method: str
    optimization_steps: int
    optimization_steps_maximum: int
    steps: int
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.GeometryOptimization",
        {"convergence_tolerance_displacement_maximum": Q("convergence_tolerance_displacement_maximum", "float", unit="meter", description="The input maximum displacement tolerance criterion."),
        "convergence_tolerance_energy_difference": Q("convergence_tolerance_energy_difference", "float", unit="joule", description="The input energy difference tolerance criterion."),
        "convergence_tolerance_force_maximum": Q("convergence_tolerance_force_maximum", "float", unit="newton", description="The input maximum net force tolerance criterion."),
        "energies": Q("energies", "float", unit="joule", shape=('optimization_steps',), description="List of energy_total values gathered from the single configuration calculations that are a part of the optimization trajectory."),
        "final_displacement_maximum": Q("final_displacement_maximum", "float", unit="meter", description="The maximum displacement in the last optimization step with respect to previous."),
        "final_energy_difference": Q("final_energy_difference", "float", unit="joule", description="The difference in the energy_total between the last two steps during optimization."),
        "final_force_maximum": Q("final_force_maximum", "float", unit="newton", description="The maximum net force in the last optimization step."),
        "is_converged_geometry": Q("is_converged_geometry", "bool", description="Indicates if the geometry convergence criteria were fulfilled."),
        "method": Q("method", "str", description="The method used for geometry optimization. Some known possible values are: `\"steepest_descent\"`, `\"conjugant_gradient\"`, `\"low_memory_broyden_fletcher_goldfarb_shanno\"`."),
        "optimization_steps": Q("optimization_steps", "int", description="Number of saved optimization steps."),
        "optimization_steps_maximum": Q("optimization_steps_maximum", "int", description="Maximum number of optimization steps."),
        "steps": Q("steps", "int", description="The step index corresponding to each saved configuration."),
        "type": Q("type", "enum", values=('atomic', 'cell_shape', 'cell_volume', 'static'), description="The type of geometry optimization, which denotes what is being optimized.")},
        {},
        "Section containing the results of a geometry_optimization workflow.",
    )

GeometryOptimization._m_definition.cls = GeometryOptimization


class IntegrationParameters(Section):
    """Section containing the parameters for the molecular dynamics integrator."""

    __slots__ = ()
    coordinate_save_frequency: int
    force_save_frequency: int
    integration_timestep: Quantity
    integrator_type: str
    n_steps: int
    thermodynamics_save_frequency: int
    velocity_save_frequency: int
    barostat_parameters: BarostatParameters
    thermostat_parameters: ThermostatParameters
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.IntegrationParameters",
        {"coordinate_save_frequency": Q("coordinate_save_frequency", "int", description="The number of timesteps between saving the coordinates."),
        "force_save_frequency": Q("force_save_frequency", "int", description="The number of timesteps between saving the forces."),
        "integration_timestep": Q("integration_timestep", "float", unit="second", description="The timestep at which the numerical integration is performed."),
        "integrator_type": Q("integrator_type", "enum", values=('brownian', 'conjugant_gradient', 'langevin_goga', 'langevin_schneider', 'leap_frog', 'rRESPA_multitimescale', 'velocity_verlet'), description="Name of the integrator."),
        "n_steps": Q("n_steps", "int", description="Number of timesteps performed."),
        "thermodynamics_save_frequency": Q("thermodynamics_save_frequency", "int", description="The number of timesteps between saving the thermodynamic quantities."),
        "velocity_save_frequency": Q("velocity_save_frequency", "int", description="The number of timesteps between saving the velocities.")},
        {"barostat_parameters": S("barostat_parameters", "nomad.datamodel.metainfo.simulation.legacy_workflows.BarostatParameters", False),
        "thermostat_parameters": S("thermostat_parameters", "nomad.datamodel.metainfo.simulation.legacy_workflows.ThermostatParameters", False)},
        "Section containing the parameters for the molecular dynamics integrator.",
    )

IntegrationParameters._m_definition.cls = IntegrationParameters


class Interface(Section):
    """Section containing results of an interface (stacking fault, gamma surface, etc.) workflow."""

    __slots__ = ()
    dimensionality: int
    displacement_fraction: list[float]
    energy_extrinsic_stacking_fault: Quantity
    energy_fault_plane: Quantity
    energy_intrinsic_stacking_fault: Quantity
    energy_unstable_stacking_fault: Quantity
    energy_unstable_twinning_fault: Quantity
    gamma_surface: Quantity
    n_displacements: int
    shift_direction: list[str]
    slip_fraction: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Interface",
        {"dimensionality": Q("dimensionality", "int", description="Dimensionality of the property, i.e. 1 for stacking fault energy and 2 for gamma surface."),
        "displacement_fraction": Q("displacement_fraction", "float", shape=('dimensionality', 'n_displacements'), description="Relative displacements of the two crystal parts along the direction indicated by shift_direction."),
        "energy_extrinsic_stacking_fault": Q("energy_extrinsic_stacking_fault", "float", unit="joule / meter ** 2", description="Value of the relaxed extrinsic stacking fault energy per unit area."),
        "energy_fault_plane": Q("energy_fault_plane", "float", unit="joule / meter ** 2", shape=('n_displacements',), description="Value of the relaxed excess energy per unit area for each displacement."),
        "energy_intrinsic_stacking_fault": Q("energy_intrinsic_stacking_fault", "float", unit="joule / meter ** 2", description="Value of the relaxed intrinsic stacking fault energy per unit area."),
        "energy_unstable_stacking_fault": Q("energy_unstable_stacking_fault", "float", unit="joule / meter ** 2", description="Value of the relaxed unstable stacking fault energy per unit area."),
        "energy_unstable_twinning_fault": Q("energy_unstable_twinning_fault", "float", unit="joule / meter ** 2", description="Value of the relaxed unstable twinning energy per unit area."),
        "gamma_surface": Q("gamma_surface", "float", unit="joule / meter ** 2", shape=('n_displacements', 'n_displacements'), description="Value of the gamma surface, i.e. the excess energy per unit area calculated for each displacement."),
        "n_displacements": Q("n_displacements", "int", description="Number of displacements in the shift to calculate the fault energy."),
        "shift_direction": Q("shift_direction", "str", shape=('dimensionality',), description="shift direction of the two crystal parts to calculate the fault energy."),
        "slip_fraction": Q("slip_fraction", "float", description="Relative displacement between two crystal parts where the energy is maximum.")},
        {},
        "Section containing results of an interface (stacking fault, gamma surface, etc.) workflow.",
    )

Interface._m_definition.cls = Interface


class MagneticOrdering(Section):
    """Section containing results of a magnetic ordering workflow."""

    __slots__ = ()
    energies: Quantity
    labels: list[str]
    magnetic_deformations: Quantity
    magnetic_moments: Quantity
    n_atoms: int
    n_structures: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.MagneticOrdering",
        {"energies": Q("energies", "float", unit="joule", shape=('n_structures',), description="Calculated value of the energies corresponding to each magnetic structure."),
        "labels": Q("labels", "str", shape=('n_structures',), description="Labels corresponding to each magnetic structure."),
        "magnetic_deformations": Q("magnetic_deformations", "float", unit="meter", shape=('n_structures',), description="Average atomic displacements after relaxation with respect to the non-magnetic case for each magnetic structure."),
        "magnetic_moments": Q("magnetic_moments", "float", unit="bohr_magneton", shape=('n_structures', 'n_atoms'), description="Resulting atomic magnetic moments corresponding to each magnetic structure."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the simulation cell."),
        "n_structures": Q("n_structures", "int", description="Number of magnetic structures evaluated.")},
        {},
        "Section containing results of a magnetic ordering workflow.",
    )

MagneticOrdering._m_definition.cls = MagneticOrdering


class MeanSquaredDisplacement(CorrelationFunction):
    """Section containing information about a calculation of any mean squared displacements (msds)."""

    __slots__ = ()
    mean_squared_displacement_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.MeanSquaredDisplacement",
        {},
        {"mean_squared_displacement_values": S("mean_squared_displacement_values", "nomad.datamodel.metainfo.simulation.legacy_workflows.MeanSquaredDisplacementValues", True)},
        "Section containing information about a calculation of any mean squared displacements (msds).",
    )

MeanSquaredDisplacement._m_definition.cls = MeanSquaredDisplacement


class MeanSquaredDisplacementValues(CorrelationFunctionValues):
    """Section containing information regarding the values of a mean squared displacements (msds)."""

    __slots__ = ()
    errors: list[float]
    times: Quantity
    value: Quantity
    diffusion_constant: DiffusionConstantValues
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.MeanSquaredDisplacementValues",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the msds."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the msds."),
        "value": Q("value", "float", unit="meter ** 2", shape=('n_times',), description="Msd values.")},
        {"diffusion_constant": S("diffusion_constant", "nomad.datamodel.metainfo.simulation.legacy_workflows.DiffusionConstantValues", False)},
        "Section containing information regarding the values of a mean squared displacements (msds).",
    )

MeanSquaredDisplacementValues._m_definition.cls = MeanSquaredDisplacementValues


class MolecularDynamics(Section):
    """Section containing results of molecular dynamics workflow."""

    __slots__ = ()
    finished_normally: bool
    thermodynamic_ensemble: str
    with_thermodynamics: bool
    with_trajectory: bool
    integration_parameters: IntegrationParameters
    results: MolecularDynamicsResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.MolecularDynamics",
        {"finished_normally": Q("finished_normally", "bool", description="Indicates if calculation terminated normally."),
        "thermodynamic_ensemble": Q("thermodynamic_ensemble", "enum", values=('NPH', 'NPT', 'NVE', 'NVT'), description="The type of thermodynamic ensemble that was simulated."),
        "with_thermodynamics": Q("with_thermodynamics", "bool", description="Indicates if calculation contains thermodynamic data."),
        "with_trajectory": Q("with_trajectory", "bool", description="Indicates if calculation includes trajectory data.")},
        {"integration_parameters": S("integration_parameters", "nomad.datamodel.metainfo.simulation.legacy_workflows.IntegrationParameters", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.legacy_workflows.MolecularDynamicsResults", False)},
        "Section containing results of molecular dynamics workflow.",
    )

MolecularDynamics._m_definition.cls = MolecularDynamics


class MolecularDynamicsResults(Section):
    """Section containing the parameters for sampling via molecular dynamics using a force field model."""

    __slots__ = ()
    mean_squared_displacements: SectionList
    radial_distribution_functions: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.MolecularDynamicsResults",
        {},
        {"mean_squared_displacements": S("mean_squared_displacements", "nomad.datamodel.metainfo.simulation.legacy_workflows.MeanSquaredDisplacement", True),
        "radial_distribution_functions": S("radial_distribution_functions", "nomad.datamodel.metainfo.simulation.legacy_workflows.RadialDistributionFunction", True)},
        "Section containing the parameters for sampling via molecular dynamics using a force field model.",
    )

MolecularDynamicsResults._m_definition.cls = MolecularDynamicsResults


class NudgedElasticBand(Section):
    """Section containing results of a nudged-elastic band workflow."""

    __slots__ = ()
    climbing_image: bool
    energy_barrier: Quantity
    force_maximum: Quantity
    method: str
    n_images: int
    optimizer: str
    solid_state: bool
    spring_constants: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.NudgedElasticBand",
        {"climbing_image": Q("climbing_image", "bool", description="Indicates if climbing image is used."),
        "energy_barrier": Q("energy_barrier", "float", unit="joule", description="Maximum value of the calculated energy barrier."),
        "force_maximum": Q("force_maximum", "float", unit="newton", description="Maximum force along the minimum energy path."),
        "method": Q("method", "str", description="Specifies the method used in calculating the minumum energy path. Can be one of standard, improved_tangeant, full_spring_force, spline_interpolation, string."),
        "n_images": Q("n_images", "int", description="Number of images used in the calculation."),
        "optimizer": Q("optimizer", "str", description="Specifies the method used in energy minimization."),
        "solid_state": Q("solid_state", "bool", description="Indicates if solid state nudged-elastic band calculation is performed."),
        "spring_constants": Q("spring_constants", "float", unit="newton", shape=('n_images',), description="Spring constants for each spring.")},
        {},
        "Section containing results of a nudged-elastic band workflow.",
    )

NudgedElasticBand._m_definition.cls = NudgedElasticBand


class Phonon(Section):
    """Section containing the results of a phonon workflow."""

    __slots__ = ()
    displacements: Quantity
    force_calculator: str
    group_velocity: Quantity
    mesh_density: Quantity
    n_atoms: int
    n_bands: int
    n_displacements: int
    n_imaginary_frequencies: int
    n_qpoints: int
    qpoints: list[float]
    random_displacements: bool
    with_grueneisen_parameters: bool
    with_non_analytic_correction: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Phonon",
        {"displacements": Q("displacements", "float", unit="meter", shape=('n_displacements', 'n_atoms', 3), description="Value of the displacements applied to each atom in the simulation cell."),
        "force_calculator": Q("force_calculator", "str", description="Name of the program used to calculate the forces."),
        "group_velocity": Q("group_velocity", "float", unit="meter / second", shape=('n_qpoints', 'n_bands', 3), description="Calculated value of the group velocity at each qpoint."),
        "mesh_density": Q("mesh_density", "float", unit="1 / meter ** 3", description="Density of the k-mesh for sampling."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the simulation cell."),
        "n_bands": Q("n_bands", "int", description="Number of phonon bands."),
        "n_displacements": Q("n_displacements", "int", description="Number of independent displacements."),
        "n_imaginary_frequencies": Q("n_imaginary_frequencies", "int", description="Number of modes with imaginary frequencies."),
        "n_qpoints": Q("n_qpoints", "int", description="Number of q points for which phonon properties are evaluated."),
        "qpoints": Q("qpoints", "float", shape=('n_qpoints', 3), description="Value of the qpoints."),
        "random_displacements": Q("random_displacements", "bool", description="Identifies if displacements are made randomly."),
        "with_grueneisen_parameters": Q("with_grueneisen_parameters", "bool", description="Identifies if Grueneisen parameters are calculated."),
        "with_non_analytic_correction": Q("with_non_analytic_correction", "bool", description="Identifies if non-analytical term corrections are applied to dynamical matrix.")},
        {},
        "Section containing the results of a phonon workflow.",
    )

Phonon._m_definition.cls = Phonon


class RadialDistributionFunction(EnsembleProperty):
    """Section containing information about the calculation of radial distribution functions (rdfs)."""

    __slots__ = ()
    radial_distribution_function_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.RadialDistributionFunction",
        {},
        {"radial_distribution_function_values": S("radial_distribution_function_values", "nomad.datamodel.metainfo.simulation.legacy_workflows.RadialDistributionFunctionValues", True)},
        "Section containing information about the calculation of radial distribution functions (rdfs).",
    )

RadialDistributionFunction._m_definition.cls = RadialDistributionFunction


class RadialDistributionFunctionValues(EnsemblePropertyValues):
    """Section containing information regarding the values of radial distribution functions (rdfs)."""

    __slots__ = ()
    bins: Quantity
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.RadialDistributionFunctionValues",
        {"bins": Q("bins", "float", unit="meter", shape=('n_bins',), description="Distances along which the rdf was calculated."),
        "value": Q("value", "float", shape=('n_bins',), description="Values of the property.")},
        {},
        "Section containing information regarding the values of radial distribution functions (rdfs).",
    )

RadialDistributionFunctionValues._m_definition.cls = RadialDistributionFunctionValues


class Raman(Section):
    """Section containing results of a Raman workflow."""

    __slots__ = ()
    frequencies: Quantity
    n_atoms: int
    n_modes: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Raman",
        {"frequencies": Q("frequencies", "float", unit="1 / meter", shape=('n_modes',), description="Calculated value of the Raman frequencies."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the simulation cell."),
        "n_modes": Q("n_modes", "int", description="Number of evaluated vibrational modes.")},
        {},
        "Section containing results of a Raman workflow.",
    )

Raman._m_definition.cls = Raman


class SinglePoint(Section):
    """Section containing results of a single point workflow."""

    __slots__ = ()
    final_scf_energy_difference: Quantity
    is_converged: bool
    method: str
    n_scf_steps: int
    with_bandstructure: bool
    with_density_of_states: bool
    with_eigenvalues: bool
    with_excited_states: bool
    with_volumetric_data: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.SinglePoint",
        {"final_scf_energy_difference": Q("final_scf_energy_difference", "float", unit="joule", description="The difference in the energy between the last two scf steps."),
        "is_converged": Q("is_converged", "bool", description="Indicates if the convergence criteria were fullfilled"),
        "method": Q("method", "str", description="Calculation method used."),
        "n_scf_steps": Q("n_scf_steps", "int", description="Number of self-consistent steps in the calculation"),
        "with_bandstructure": Q("with_bandstructure", "bool", description="Indicates if the calculation contains bandstructure data"),
        "with_density_of_states": Q("with_density_of_states", "bool", description="Indicates if the calculation contains density of states data"),
        "with_eigenvalues": Q("with_eigenvalues", "bool", description="Indicates if the calculation contains eigenvalue data"),
        "with_excited_states": Q("with_excited_states", "bool", description="Indicates if the calculation contains excited states data"),
        "with_volumetric_data": Q("with_volumetric_data", "bool", description="Indicates if the calculation contains volumetric data")},
        {},
        "Section containing results of a single point workflow.",
    )

SinglePoint._m_definition.cls = SinglePoint


class Stability(Section):
    """Section containing information regarding the stability of the system."""

    __slots__ = ()
    delta_formation_energy: Quantity
    formation_energy: Quantity
    is_stable: bool
    n_references: int
    systems_ref: list[ArchiveReference]
    decomposition: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Stability",
        {"delta_formation_energy": Q("delta_formation_energy", "float", unit="joule", description="Energy with respect to the convex hull."),
        "formation_energy": Q("formation_energy", "float", unit="joule", description="Calculated value of the formation energy of the compound."),
        "is_stable": Q("is_stable", "bool", description="Indicates if a compound is stable."),
        "n_references": Q("n_references", "int", description="Number of reference systems."),
        "systems_ref": Q("systems_ref", "reference", shape=('n_references',), description="References to the reference systems.")},
        {"decomposition": S("decomposition", "nomad.datamodel.metainfo.simulation.legacy_workflows.Decomposition", True)},
        "Section containing information regarding the stability of the system.",
    )

Stability._m_definition.cls = Stability


class StrainDiagrams(Section):
    """Section containing the information regarding the elastic strains."""

    __slots__ = ()
    eta: list[float]
    n_deformations: int
    n_eta: int
    polynomial_fit_order: int
    stress_voigt_component: int
    type: str
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.StrainDiagrams",
        {"eta": Q("eta", "float", shape=('n_deformations', 'n_eta'), description="eta values used the strain diagrams"),
        "n_deformations": Q("n_deformations", "int", description="Number of deformations."),
        "n_eta": Q("n_eta", "int", description="Number of strain values used in the strain diagram"),
        "polynomial_fit_order": Q("polynomial_fit_order", "int", description="Order of the polynomial fit"),
        "stress_voigt_component": Q("stress_voigt_component", "int", description="Voigt component corresponding to the strain diagram"),
        "type": Q("type", "str", description="Kind of strain diagram. Possible values are: energy; cross-validation (cross- validation error); d2E (second derivative of the energy wrt the strain)"),
        "value": Q("value", "float", shape=('n_deformations', 'n_eta'), description="Values of the energy(units:J)/d2E(units:Pa)/cross-validation (depending on the value of strain_diagram_type)")},
        {},
        "Section containing the information regarding the elastic strains.",
    )

StrainDiagrams._m_definition.cls = StrainDiagrams


class Task(Section):
    """Section defining a specific task in the workflow chain. It has an input and an output, both can either be a workflow or a calculation and their relation is noted in the description."""

    __slots__ = ()
    description: str
    input_calculation: ArchiveReference
    input_workflow: ArchiveReference
    output_calculation: ArchiveReference
    output_workflow: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Task",
        {"description": Q("description", "str", description="Descibes the relationship between the input and output workflows. For example, if a single_point workflow uses the relaxed structure from a geometry_optimization as an input, the description may be \"relaxed structure from…"),
        "input_calculation": Q("input_calculation", "reference", description="Reference to the input calculation."),
        "input_workflow": Q("input_workflow", "reference", description="Reference to the input workflow."),
        "output_calculation": Q("output_calculation", "reference", description="Reference to the output calculation."),
        "output_workflow": Q("output_workflow", "reference", description="Reference to the output workflow.")},
        {},
        "Section defining a specific task in the workflow chain. It has an input and an output, both can either be a workflow or a calculation and their relation is noted in the description.",
    )

Task._m_definition.cls = Task


class Thermodynamics_(Section):
    """Section containing the results of a thermodynamics workflow."""

    __slots__ = ()
    entropy: Quantity
    gibbs_free_energy: Quantity
    heat_capacity_c_p: Quantity
    heat_capacity_c_v: Quantity
    heat_capacity_c_v_specific: Quantity
    helmholtz_free_energy: Quantity
    internal_energy: Quantity
    n_values: int
    pressure: Quantity
    temperature: Quantity
    vibrational_entropy: Quantity
    vibrational_free_energy: Quantity
    vibrational_free_energy_at_constant_volume: Quantity
    vibrational_free_energy_at_constant_volume_specific: Quantity
    vibrational_internal_energy: Quantity
    stability: Stability
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Thermodynamics",
        {"entropy": Q("entropy", "float", unit="joule / kelvin", shape=('n_values',), description="Calculated value of the entropy."),
        "gibbs_free_energy": Q("gibbs_free_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the Gibbs free energy, G."),
        "heat_capacity_c_p": Q("heat_capacity_c_p", "float", unit="joule / kelvin", shape=('n_values',), description="Heat capacity per cell unit at constant pressure."),
        "heat_capacity_c_v": Q("heat_capacity_c_v", "float", unit="joule / kelvin", shape=('n_values',), description="Heat capacity per cell unit at constant volume."),
        "heat_capacity_c_v_specific": Q("heat_capacity_c_v_specific", "float", unit="joule / kelvin / kilogram", shape=('n_values',), description="Specific heat capacity at constant volume."),
        "helmholtz_free_energy": Q("helmholtz_free_energy", "float", unit="joule", shape=('n_values',), description="Helmholtz free energy per unit cell at constant volume."),
        "internal_energy": Q("internal_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the internal energy, U."),
        "n_values": Q("n_values", "int", description="Number of thermodynamics property evaluations."),
        "pressure": Q("pressure", "float", unit="pascal", shape=('n_values',), description="Array containing the values of the pressure (one third of the trace of the stress tensor) corresponding to each property evaluation."),
        "temperature": Q("temperature", "float", unit="kelvin", shape=('n_values',), description="Specifies the temperatures at which properties such as the Helmholtz free energy are calculated."),
        "vibrational_entropy": Q("vibrational_entropy", "float", unit="joule / kelvin", shape=('n_values',), description="Calculated value of the vibrational entropy, S."),
        "vibrational_free_energy": Q("vibrational_free_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the vibrational free energy, F_vib."),
        "vibrational_free_energy_at_constant_volume": Q("vibrational_free_energy_at_constant_volume", "float", unit="joule", shape=('n_values',), description="Holds the vibrational free energy per cell unit at constant volume."),
        "vibrational_free_energy_at_constant_volume_specific": Q("vibrational_free_energy_at_constant_volume_specific", "float", unit="joule / kilogram", shape=('n_values',), description="Stores the specific vibrational free energy at constant volume."),
        "vibrational_internal_energy": Q("vibrational_internal_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the vibrational internal energy, U_vib.")},
        {"stability": S("stability", "nomad.datamodel.metainfo.simulation.legacy_workflows.Stability", False)},
        "Section containing the results of a thermodynamics workflow.",
    )

Thermodynamics_._m_definition.cls = Thermodynamics_


class ThermostatParameters(Section):
    """Section containing the parameters pertaining to the thermostat for a molecular dynamics run."""

    __slots__ = ()
    coupling_constant: Quantity
    reference_temperature: Quantity
    thermostat_type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.ThermostatParameters",
        {"coupling_constant": Q("coupling_constant", "float", unit="second", description="The time constant for temperature coupling. Need to describe what this means for the various thermostat options..."),
        "reference_temperature": Q("reference_temperature", "float", unit="kelvin", description="The target temperature for the simulation."),
        "thermostat_type": Q("thermostat_type", "enum", values=('andersen', 'berendsen', 'brownian', 'langevin_goga', 'langevin_schneider', 'nose_hoover', 'velocity_rescaling', 'velocity_rescaling_langevin'), description="The name of the thermostat used for temperature control. If skipped or an empty string is used, it means no thermostat was applied.")},
        {},
        "Section containing the parameters pertaining to the thermostat for a molecular dynamics run.",
    )

ThermostatParameters._m_definition.cls = ThermostatParameters


class TrajectoryProperty(Section):
    """Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory."""

    __slots__ = ()
    error_type: str
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.TrajectoryProperty",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level.")},
        {},
        "Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory.",
    )

TrajectoryProperty._m_definition.cls = TrajectoryProperty


class Workflow(Section):
    """Section containing the results of a workflow."""

    __slots__ = ()
    calculation_result_ref: ArchiveReference
    calculations_ref: list[ArchiveReference]
    calculator: str
    initial_structure: ArchiveReference
    n_calculations: int
    n_references: int
    run_ref: ArchiveReference
    type: str
    workflows_ref: list[ArchiveReference]
    adsorption: Adsorption
    convex_hull: ConvexHull
    debye_model: DebyeModel
    elastic: Elastic
    equation_of_state: EquationOfState
    geometry_optimization: GeometryOptimization
    gw: GW
    interface: Interface
    magnetic_ordering: MagneticOrdering
    molecular_dynamics: MolecularDynamics
    nudged_elastic_band: NudgedElasticBand
    phonon: Phonon
    raman: Raman
    single_point: SinglePoint
    task: SectionList
    thermodynamics: Thermodynamics_
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.legacy_workflows.Workflow",
        {"calculation_result_ref": Q("calculation_result_ref", "reference", description="Reference to calculation result. In the case of geometry_optimization and molecular dynamics, this corresponds to the final step in the simulation. For the rest of the workflow types, it refers to the original system."),
        "calculations_ref": Q("calculations_ref", "reference", shape=('n_calculations',), description="List of references to each section single_configuration_calculation in the simulation."),
        "calculator": Q("calculator", "str", description="Energy and force calculator."),
        "initial_structure": Q("initial_structure", "reference", description="Starting structure for geometry optimization."),
        "n_calculations": Q("n_calculations", "int", description="Number of calculations in workflow"),
        "n_references": Q("n_references", "int", description="Number of references to the current section workflow."),
        "run_ref": Q("run_ref", "reference", description="Links the section workflow to the section run that contains the calculations."),
        "type": Q("type", "enum", values=('GW', 'adsorption', 'convex_hull', 'debye_model', 'elastic', 'equation_of_state', 'geometry_optimization', 'interface', 'magnetic_ordering', 'molecular_dynamics', 'nudged_elastic_band', 'phonon', 'raman', 'single_point', 'thermodynamics'), description="The workflow type."),
        "workflows_ref": Q("workflows_ref", "reference", shape=('n_references',), description="Links the the current section to other workflow sections. Such a link is necessary for example between an Debye model that uses a the poisson ratio calculated from an elastic workflow.")},
        {"adsorption": S("adsorption", "nomad.datamodel.metainfo.simulation.legacy_workflows.Adsorption", False),
        "convex_hull": S("convex_hull", "nomad.datamodel.metainfo.simulation.legacy_workflows.ConvexHull", False),
        "debye_model": S("debye_model", "nomad.datamodel.metainfo.simulation.legacy_workflows.DebyeModel", False),
        "elastic": S("elastic", "nomad.datamodel.metainfo.simulation.legacy_workflows.Elastic", False),
        "equation_of_state": S("equation_of_state", "nomad.datamodel.metainfo.simulation.legacy_workflows.EquationOfState", False),
        "geometry_optimization": S("geometry_optimization", "nomad.datamodel.metainfo.simulation.legacy_workflows.GeometryOptimization", False),
        "gw": S("gw", "nomad.datamodel.metainfo.simulation.legacy_workflows.GW", False),
        "interface": S("interface", "nomad.datamodel.metainfo.simulation.legacy_workflows.Interface", False),
        "magnetic_ordering": S("magnetic_ordering", "nomad.datamodel.metainfo.simulation.legacy_workflows.MagneticOrdering", False),
        "molecular_dynamics": S("molecular_dynamics", "nomad.datamodel.metainfo.simulation.legacy_workflows.MolecularDynamics", False),
        "nudged_elastic_band": S("nudged_elastic_band", "nomad.datamodel.metainfo.simulation.legacy_workflows.NudgedElasticBand", False),
        "phonon": S("phonon", "nomad.datamodel.metainfo.simulation.legacy_workflows.Phonon", False),
        "raman": S("raman", "nomad.datamodel.metainfo.simulation.legacy_workflows.Raman", False),
        "single_point": S("single_point", "nomad.datamodel.metainfo.simulation.legacy_workflows.SinglePoint", False),
        "task": S("task", "nomad.datamodel.metainfo.simulation.legacy_workflows.Task", True),
        "thermodynamics": S("thermodynamics", "nomad.datamodel.metainfo.simulation.legacy_workflows.Thermodynamics", False)},
        "Section containing the results of a workflow.",
    )

Workflow._m_definition.cls = Workflow


class AtomParameters(Section):
    """Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind."""

    __slots__ = ()
    atom_index: list[int]
    atom_number: int
    charge: Quantity
    charges: Quantity
    label: str
    mass: Quantity
    n_core_electrons: int
    n_orbitals: int
    n_valence_electrons: float
    onsite_energies: Quantity
    orbitals: list[str]
    pseudopotential_name: str
    core_hole: CoreHole
    hubbard_kanamori_model: HubbardKanamoriModel
    pseudopotential: Pseudopotential
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.AtomParameters",
        {"atom_index": Q("atom_index", "int", shape=('*',), description="The atom index with respect to the parsed system atoms section."),
        "atom_number": Q("atom_number", "int", description="Atomic number (number of protons) of this atom kind, use 0 if not an atom."),
        "charge": Q("charge", "float", unit="coulomb", description="Total charge of the atom."),
        "charges": Q("charges", "float", unit="coulomb", shape=('n_orbitals',), description="Values of the charge corresponding to each orbital."),
        "label": Q("label", "str", description="String used to identify the atoms of this kind. This should correspond to the atom labels of the configuration. It is possible for one atom kind to have multiple labels (in order to allow two atoms of the same kind to have two…"),
        "mass": Q("mass", "float", unit="kilogram", description="Mass of the atom."),
        "n_core_electrons": Q("n_core_electrons", "int", description="Number of core electrons."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of active orbitals of the atom."),
        "n_valence_electrons": Q("n_valence_electrons", "float", description="Number of valence electrons."),
        "onsite_energies": Q("onsite_energies", "float", unit="joule", shape=('n_orbitals',), description="Values of the atomic onsite energy corresponding to each orbital."),
        "orbitals": Q("orbitals", "str", shape=('n_orbitals',), description="Label of the active orbitals of the atoms."),
        "pseudopotential_name": Q("pseudopotential_name", "str", description="Name identifying the pseudopotential used.")},
        {"core_hole": S("core_hole", "nomad.datamodel.metainfo.simulation.method.CoreHole", False),
        "hubbard_kanamori_model": S("hubbard_kanamori_model", "nomad.datamodel.metainfo.simulation.method.HubbardKanamoriModel", False),
        "pseudopotential": S("pseudopotential", "nomad.datamodel.metainfo.simulation.method.Pseudopotential", False)},
        "Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind.",
    )

AtomParameters._m_definition.cls = AtomParameters


class ExcitedStateMethodology(Section):
    """Base class containing the common numerical parameters typical of excited-state calculations."""

    __slots__ = ()
    broadening: Quantity
    n_empty_states: int
    n_states: int
    type: str
    frequency_mesh: FrequencyMesh
    k_mesh: KMesh
    q_mesh: KMesh
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.ExcitedStateMethodology",
        {"broadening": Q("broadening", "float", unit="joule", description="Lifetime broadening applied to the spectra in full-width at half maximum."),
        "n_empty_states": Q("n_empty_states", "int", description="Number of empty states used to calculate the excitations. This quantity is complementary to `n_states`."),
        "n_states": Q("n_states", "int", description="Number of states used to calculate the excitations."),
        "type": Q("type", "str", description="Type which allows to identify the excited-state calculation with a common string.")},
        {"frequency_mesh": S("frequency_mesh", "nomad.datamodel.metainfo.simulation.method.FrequencyMesh", False),
        "k_mesh": S("k_mesh", "nomad.datamodel.metainfo.simulation.method.KMesh", False),
        "q_mesh": S("q_mesh", "nomad.datamodel.metainfo.simulation.method.KMesh", False)},
        "Base class containing the common numerical parameters typical of excited-state calculations.",
    )

ExcitedStateMethodology._m_definition.cls = ExcitedStateMethodology


class BSE(ExcitedStateMethodology):
    """Section containing the various parameters that define a BSE calculation."""

    __slots__ = ()
    solver: str
    type: str
    core_hole: CoreHoleSpectra
    screening: Screening
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.BSE",
        {"solver": Q("solver", "enum", values=('Full-diagonalization', 'GMRES', 'Lanczos-Haydock', 'SLEPc', 'TDA'), description="Solver algotithm used to diagonalize the BSE Hamiltonian."),
        "type": Q("type", "enum", values=('IP', 'RPA', 'Singlet', 'Triplet'), description="Type of BSE hamiltonian solved:")},
        {"core_hole": S("core_hole", "nomad.datamodel.metainfo.simulation.method.CoreHoleSpectra", False),
        "screening": S("screening", "nomad.datamodel.metainfo.simulation.method.Screening", False)},
        "Section containing the various parameters that define a BSE calculation.",
    )

BSE._m_definition.cls = BSE


class BasisSetMesh(Section):
    """All geometry-related information of the basis set (mesh)."""

    __slots__ = ()
    box_lengths: Quantity
    grid_spacing: Quantity
    n_grid_points: int
    n_radial_grid_points: int
    n_spherical_grid_points: int
    radius: Quantity
    radius_lin_spacing: Quantity
    radius_log_spacing: float
    shape: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.BasisSetMesh",
        {"box_lengths": Q("box_lengths", "float", unit="meter", shape=(3,), description="Dimensions of the box containing the basis set mesh."),
        "grid_spacing": Q("grid_spacing", "float", unit="meter", shape=('*',), description="Grid spacing of a Cartesian mesh."),
        "n_grid_points": Q("n_grid_points", "int", description="Total number of grid points."),
        "n_radial_grid_points": Q("n_radial_grid_points", "int", description="Number of grid points on the radial grid."),
        "n_spherical_grid_points": Q("n_spherical_grid_points", "int", description="Number of grid points on the spherical grid."),
        "radius": Q("radius", "float", unit="meter", description="Radius of the sphere."),
        "radius_lin_spacing": Q("radius_lin_spacing", "float", unit="meter", description="The equidistant spacing of the radial grid."),
        "radius_log_spacing": Q("radius_log_spacing", "float", description="The logarithmic spacing of the radial grid."),
        "shape": Q("shape", "enum", values=('cubic', 'cylindrical', 'ellipsoidal', 'rectangular', 'spherical'), description="Geometry of the basis set mesh.")},
        {},
        "All geometry-related information of the basis set (mesh).",
    )

BasisSetMesh._m_definition.cls = BasisSetMesh


class BasisSet(BasisSetMesh):
    """This section contains all basis sets used to represent the wavefunction or electron density."""

    __slots__ = ()
    atom_parameters: ArchiveReference
    cutoff: Quantity
    cutoff_fractional: float
    frozen_core: bool
    scope: list[str]
    spherical_harmonics_cutoff: int
    type: str
    atom_centered: SectionList
    orbital: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.BasisSet",
        {"atom_parameters": Q("atom_parameters", "reference", description="Reference to a particular atom parameter setup further specifying the basis set."),
        "cutoff": Q("cutoff", "float", unit="joule", description="Spherical cutoff in reciprocal space for a plane-wave basis set. It is the energy of the highest plane-wave ($\\frac{\\hbar^2|k+G|^2}{2m_e}$) included in the basis set."),
        "cutoff_fractional": Q("cutoff_fractional", "float", description="The spherical cutoff parameter for the interstitial plane waves in the LAPW family. This cutoff is unitless, referring to the product of the smallest muffin-tin radius and the length of the cutoff reciprocal vector ($r_{MT} * |K_{cut}|$)."),
        "frozen_core": Q("frozen_core", "bool", description="Boolean denoting whether the frozen-core approximation was applied."),
        "scope": Q("scope", "str", shape=('*',), description="The extent of the electronic structure that the basis set encodes. The partitions could be energetic (e.g. `core`, `valence`) in nature, spatial (e.g. `muffin-tin`, `interstitial`), or cover Hamiltonian components (e.g. `kinetic…"),
        "spherical_harmonics_cutoff": Q("spherical_harmonics_cutoff", "int", description="Maximum angular momentum $l$ for the spherical harmonics."),
        "type": Q("type", "enum", values=('Bunge', 'Koga', 'gaussians', 'numeric AOs', 'pbeVaspFit2015', 'plane waves', 'psinc functions', 'real-space grid'), description="The type of basis set used by the program.")},
        {"atom_centered": S("atom_centered", "nomad.datamodel.metainfo.simulation.method.BasisSetAtomCentered", True),
        "orbital": S("orbital", "nomad.datamodel.metainfo.simulation.method.OrbitalAPW", True)},
        "This section contains all basis sets used to represent the wavefunction or electron density.",
    )

BasisSet._m_definition.cls = BasisSet


class BasisSetAtomCentered(Section):
    """This section describes the atom-centered basis set. The main contained information is a short, non unique but human-interpretable, name for identifying the basis set (short_name), a longer unique name, the atomic number of the atomic…"""

    __slots__ = ()
    atom_number: int
    formula: str
    n_basis_functions: int
    name: str
    gaussian_basis_group: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.BasisSetAtomCentered",
        {"atom_number": Q("atom_number", "int", description="Atomic number (i.e., number of protons) of the atom for which this basis set is constructed (0 means unspecified or a pseudo atom)."),
        "formula": Q("formula", "str", description="Generalized representation of the basis set, e.g. 'STO-3G', '6-31G(d)', 'cc-pVDZ', etc."),
        "n_basis_functions": Q("n_basis_functions", "int", description="Gives the number of different basis functions in a basis_set_atom_centered section. This equals the number of actual coefficients that are specified when using this basis set."),
        "name": Q("name", "str", description="Code-specific, but explicative, base name for the basis set.")},
        {"gaussian_basis_group": S("gaussian_basis_group", "nomad.datamodel.metainfo.simulation.method.GaussianBasisGroup", True)},
        "This section describes the atom-centered basis set. The main contained information is a short, non unique but human-interpretable, name for identifying the basis set (short_name), a longer unique name, the atomic number of the atomic…",
    )

BasisSetAtomCentered._m_definition.cls = BasisSetAtomCentered


class BasisSetContainer(Section):
    """Container class for `BasisSet`"""

    __slots__ = ()
    native_tier: str
    scope: list[str]
    type: str
    basis_set: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.BasisSetContainer",
        {"native_tier": Q("native_tier", "str", description="The code-specific tag indicating the precision used for the basis set and meshes of numerical routines."),
        "scope": Q("scope", "str", shape=('*',), description="The extent of the electronic structure that the basis set encodes. The partitions could be energetic (e.g. `core`, `valence`) in nature, spatial (e.g. `muffin-tin`, `interstitial`), or cover Hamiltonian components (e.g. `kinetic…"),
        "type": Q("type", "enum", values=('(L)APW', '(L)APW+lo', 'APW', 'APW+lo', 'LAPW', 'LAPW+lo', 'atom-centered orbitals', 'gaussians + plane waves', 'not processed', 'plane waves', 'real-space grid', 'support functions', 'unavailable'), description="The type of basis set used by the program.")},
        {"basis_set": S("basis_set", "nomad.datamodel.metainfo.simulation.method.BasisSet", True)},
        "Container class for `BasisSet`",
    )

BasisSetContainer._m_definition.cls = BasisSetContainer


class SingleElectronState(Section):
    """An `AtomicOrbitalState` which supports fast notation for single-electron states."""

    __slots__ = ()
    degeneracy: int
    j_quantum_number: list[float]
    l_quantum_number: int
    mj_quantum_number: list[float]
    ml_quantum_number: int
    ms_quantum_bool: bool
    n_quantum_number: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.SingleElectronState",
        {"degeneracy": Q("degeneracy", "int", description="The number of states under the filling constraints applied to the orbital set. This implicitly assumes that all orbitals in the set are degenerate."),
        "j_quantum_number": Q("j_quantum_number", "float", shape=('1..2',), description="Total angular momentum quantum number $j = |l-s| ... l+s$. **Necessary with strong L-S coupling or non-collinear spin systems.**"),
        "l_quantum_number": Q("l_quantum_number", "int", description="Orbital angular quantum number $l$."),
        "mj_quantum_number": Q("mj_quantum_number", "float", shape=('*',), description="Azimuthal projection of the $j$ vector. **Necessary with strong L-S coupling or non-collinear spin systems.**"),
        "ml_quantum_number": Q("ml_quantum_number", "int", description="Azimuthal projection of the $l$ vector."),
        "ms_quantum_bool": Q("ms_quantum_bool", "bool", description="Boolean representation of the spin state $m_s$. `False` for spin down, `True` for spin up. In non-collinear spin systems, the projection axis $z$ should also be defined."),
        "n_quantum_number": Q("n_quantum_number", "int", description="Principal quantum number $n$.")},
        {},
        "An `AtomicOrbitalState` which supports fast notation for single-electron states.",
    )

SingleElectronState._m_definition.cls = SingleElectronState


class CoreHole(SingleElectronState):
    """Describes the quantum state of a single hole in an open-shell core state. This is the physical interpretation. For modelling purposes, the electron charge excited may lie between 0 and 1. This follows a so-called Janak state. Sometimes,…"""

    __slots__ = ()
    dscf_state: str
    n_electrons_excited: float
    occupation: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.CoreHole",
        {"dscf_state": Q("dscf_state", "enum", values=('final', 'initial'), description="The $\\Delta$-SCF state tag, used to identify the role in the workflow of the same name. Allowed values are `initial` (not to be confused with the _initial-state approximation_) and `final`."),
        "n_electrons_excited": Q("n_electrons_excited", "float", description="The electron charge excited for modelling purposes. Choices that deviate from 0 or 1 typically leverage Janak composition. Unless the `initial` state is chosen, the model corresponds to a single electron being excited in physical reality."),
        "occupation": Q("occupation", "float", description="The total number of electrons within the state (as defined by degeneracy) after exciting the model charge.")},
        {},
        "Describes the quantum state of a single hole in an open-shell core state. This is the physical interpretation. For modelling purposes, the electron charge excited may lie between 0 and 1. This follows a so-called Janak state. Sometimes,…",
    )

CoreHole._m_definition.cls = CoreHole


class CoreHoleSpectra(Section):
    """Section containing the various parameters that define a calculation of core-hole spectra. It can be within BSE as a "core" subsection."""

    __slots__ = ()
    broadening: Quantity
    edge: str
    mode: str
    solver: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.CoreHoleSpectra",
        {"broadening": Q("broadening", "float", unit="joule", description="Core-hole lifetime broadening applied to the edge spectra in full-width at half maximum."),
        "edge": Q("edge", "enum", values=('K', 'L1', 'L2', 'L23', 'L3', 'M1', 'M2', 'M23', 'M3', 'M4', 'M45', 'M5', 'N1', 'N2', 'N23', 'N3', 'N4', 'N45', 'N5'), description="Edge to be calculated for the core-hole spectra."),
        "mode": Q("mode", "enum", values=('absorption', 'emission'), description="Type of spectra to be calculated: absorption or emission."),
        "solver": Q("solver", "str", description="Solver algorithm used for the core-hole spectra.")},
        {},
        "Section containing the various parameters that define a calculation of core-hole spectra. It can be within BSE as a \"core\" subsection.",
    )

CoreHoleSpectra._m_definition.cls = CoreHoleSpectra


class DFT(Section):
    """Section containing the various parameters that define a DFT calculation. These include settings for the exchange correlation functionals, LDA+U, etc."""

    __slots__ = ()
    self_interaction_correction_method: str
    xc_functional: XCFunctional
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.DFT",
        {"self_interaction_correction_method": Q("self_interaction_correction_method", "str", description="Contains the name for the self-interaction correction (SIC) treatment used to calculate the final energy and related quantities. If skipped or empty, no special correction is applied.")},
        {"xc_functional": S("xc_functional", "nomad.datamodel.metainfo.simulation.method.XCFunctional", False)},
        "Section containing the various parameters that define a DFT calculation. These include settings for the exchange correlation functionals, LDA+U, etc.",
    )

DFT._m_definition.cls = DFT


class DMFT(Section):
    """Section containing the various parameters that define a DMFT calculation"""

    __slots__ = ()
    impurity_solver: str
    inverse_temperature: Quantity
    magnetic_state: str
    n_correlated_orbitals: list[int]
    n_electrons: list[float]
    n_impurities: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.DMFT",
        {"impurity_solver": Q("impurity_solver", "enum", values=('CT-AUX', 'CT-HYB', 'CT-INT', 'ED', 'IPT', 'MPS', 'NCA', 'NRG', 'OCA', 'hubbard_I', 'slave_bosons'), description="Impurity solver method used in the DMFT loop:"),
        "inverse_temperature": Q("inverse_temperature", "float", unit="1 / joule", description="Inverse temperature = 1/(kB*T)."),
        "magnetic_state": Q("magnetic_state", "enum", values=('antiferromagnetic', 'ferromagnetic', 'paramagnetic'), description="Magnetic state in which the DMFT calculation is done:"),
        "n_correlated_orbitals": Q("n_correlated_orbitals", "int", shape=('n_impurities',), description="Number of correlated orbitals per impurity."),
        "n_electrons": Q("n_electrons", "float", shape=('n_impurities',), description="Initial number of valence electrons per impurity."),
        "n_impurities": Q("n_impurities", "int", description="Number of impurities mapped from the correlated atoms in the unit cell.")},
        {},
        "Section containing the various parameters that define a DMFT calculation",
    )

DMFT._m_definition.cls = DMFT


class Electronic(Section):
    """Section containing the parameters related to the electronic structure."""

    __slots__ = ()
    charge: Quantity
    method: str
    n_bands: int
    n_electrons: float
    n_spin_channels: int
    relativity_method: str
    spin_target: int
    van_der_waals_method: str
    smearing: Smearing
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Electronic",
        {"charge": Q("charge", "float", unit="coulomb", description="Stores the total charge of the system."),
        "method": Q("method", "str", description="Non-unique string identifying the used electronic structure method. It is not unique in the sense that two calculations with the same electronic structure method string may have not been performed with exactly the same method."),
        "n_bands": Q("n_bands", "int", description="Specifies the number of bands used in the calculation."),
        "n_electrons": Q("n_electrons", "float", description="Number of valence electrons in the system."),
        "n_spin_channels": Q("n_spin_channels", "int", description="Gives the number of spin channels."),
        "relativity_method": Q("relativity_method", "enum", values=('pseudo_scalar_relativistic', 'scalar_relativistic', 'scalar_relativistic_atomic_ZORA'), description="Describes the relativistic treatment used for the calculation of the final energy and related quantities. If skipped or empty, no relativistic treatment is applied."),
        "spin_target": Q("spin_target", "int", description="Stores the target (user-imposed) value of the spin multiplicity $M=2S+1$, where $S$ is the total spin. It is an integer number. This value is not necessarily the value obtained at the end of the calculation. See spin_S2 for the…"),
        "van_der_waals_method": Q("van_der_waals_method", "str", description="Describes the Van der Waals method. If skipped or an empty string is used, it means no Van der Waals correction is applied.")},
        {"smearing": S("smearing", "nomad.datamodel.metainfo.simulation.method.Smearing", False)},
        "Section containing the parameters related to the electronic structure.",
    )

Electronic._m_definition.cls = Electronic


class ForceCalculations(Section):
    """Section containing the parameters for force calculations according to the referenced force field during a molecular dynamics run."""

    __slots__ = ()
    coulomb_cutoff: Quantity
    coulomb_type: str
    vdw_cutoff: Quantity
    neighbor_searching: NeighborSearching
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.ForceCalculations",
        {"coulomb_cutoff": Q("coulomb_cutoff", "float", unit="meter", description="Cutoff for calculating short-ranged Coulomb forces."),
        "coulomb_type": Q("coulomb_type", "enum", values=('cutoff', 'ewald', 'multilevel_summation', 'particle_mesh_ewald', 'particle_particle_particle_mesh', 'reaction_field'), description="Method used for calculating long-ranged Coulomb forces."),
        "vdw_cutoff": Q("vdw_cutoff", "float", unit="meter", description="Cutoff for calculating VDW forces.")},
        {"neighbor_searching": S("neighbor_searching", "nomad.datamodel.metainfo.simulation.method.NeighborSearching", False)},
        "Section containing the parameters for force calculations according to the referenced force field during a molecular dynamics run.",
    )

ForceCalculations._m_definition.cls = ForceCalculations


class ForceField(Section):
    """Section containing the parameters pertaining to a force field calculation."""

    __slots__ = ()
    force_calculations: ForceCalculations
    model: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.ForceField",
        {},
        {"force_calculations": S("force_calculations", "nomad.datamodel.metainfo.simulation.method.ForceCalculations", False),
        "model": S("model", "nomad.datamodel.metainfo.simulation.method.Model", True)},
        "Section containing the parameters pertaining to a force field calculation.",
    )

ForceField._m_definition.cls = ForceField


class Mesh(Section):
    """Contains the settings for a sampling mesh. Supports uniformly-spaced meshes and symmetry-reduced representations."""

    __slots__ = ()
    dimensionality: int
    grid: list[int]
    multiplicities: list[float]
    n_points: int
    points: list[Any]
    sampling_method: str
    weights: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Mesh",
        {"dimensionality": Q("dimensionality", "int", description="Dimensionality of the mesh."),
        "grid": Q("grid", "int", shape=('dimensionality',), description="Amount of mesh point sampling along each axis, i.e. [nx, ny, nz]."),
        "multiplicities": Q("multiplicities", "float", shape=('*',), description="The amount of times the same point reappears. These are accounted for in `n_points`. A value larger than 1, typically indicates a symmtery operation that was applied to the mesh."),
        "n_points": Q("n_points", "int", description="Total number of points in the mesh, accounting for the multiplicities."),
        "points": Q("points", "other", shape=('*', 'dimensionality'), description="List of all the points in the mesh."),
        "sampling_method": Q("sampling_method", "enum", values=('Equidistant', 'Gamma-centered', 'Gamma-offcenter', 'Gauss-Hermite', 'Gauss-LaguerreClenshaw-Curtis', 'Gauss-Legendre', 'Line-path', 'Logarithmic', 'Monkhorst-Pack', 'Newton-Cotes', 'Tan'), description="Method used to generate the mesh:"),
        "weights": Q("weights", "float", shape=('*',), description="The frequency of times the same point reappears. A value larger than 1, typically indicates a symmtery operation that was applied to the mesh.")},
        {},
        "Contains the settings for a sampling mesh. Supports uniformly-spaced meshes and symmetry-reduced representations.",
    )

Mesh._m_definition.cls = Mesh


class FrequencyMesh(Mesh):
    """Contains the settings for a sampling mesh in 1D frequency space, either real or imaginary."""

    __slots__ = ()
    points: Quantity
    smearing: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.FrequencyMesh",
        {"points": Q("points", "other", unit="joule", shape=('n_points', 'dimensionality'), description="List of all the points in the mesh in joules."),
        "smearing": Q("smearing", "float", description="Numerical smearing parameter used for convolutions.")},
        {},
        "Contains the settings for a sampling mesh in 1D frequency space, either real or imaginary.",
    )

FrequencyMesh._m_definition.cls = FrequencyMesh


class Functional(Section):
    """Section containing the parameters of an exchange or correlation functional."""

    __slots__ = ()
    name: str
    parameters: Any
    weight: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Functional",
        {"name": Q("name", "str", description="Provides the name of one of the exchange and/or correlation (XC) functional following the libbx convention."),
        "parameters": Q("parameters", "other", description="Contains an associative list of non-default values of the parameters for the functional."),
        "weight": Q("weight", "float", description="Provides the value of the weight for the functional.")},
        {},
        "Section containing the parameters of an exchange or correlation functional.",
    )

Functional._m_definition.cls = Functional


class GW_(ExcitedStateMethodology):
    """Section containing the various parameters that define a GW calculation."""

    __slots__ = ()
    analytical_continuation: str
    interval_qp_corrections: list[int]
    type: str
    screening: Screening
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.GW",
        {"analytical_continuation": Q("analytical_continuation", "enum", values=('contour_deformation', 'multi_pole', 'pade', 'ppm_FaridEngel', 'ppm_GodbyNeeds', 'ppm_HybertsenLouie', 'ppm_vonderLindenHorsh'), description="Analytical continuation approximations of the GW self-energy:"),
        "interval_qp_corrections": Q("interval_qp_corrections", "int", shape=(2,), description="Band indices (in an interval) for which the GW quasiparticle corrections are calculated."),
        "type": Q("type", "enum", values=('G0W0', 'ev-scGW', 'ev-scGW0', 'qp-scGW', 'qp-scGW0', 'scG0W', 'scGW', 'scGW0'), description="GW Hedin's self-consistency cycle:")},
        {"screening": S("screening", "nomad.datamodel.metainfo.simulation.method.Screening", False)},
        "Section containing the various parameters that define a GW calculation.",
    )

GW_._m_definition.cls = GW_


class GaussianBasisGroup(Section):
    """Section that describes a group of Gaussian contractions. Groups allow one to calculate the primitive Gaussian integrals once for several different linear combinations of them. This defines basis functions with radial part $f_i(r) =…"""

    __slots__ = ()
    contractions: list[float]
    exponents: Quantity
    ls: list[float]
    n_contractions: int
    n_exponents: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.GaussianBasisGroup",
        {"contractions": Q("contractions", "float", shape=('n_contractions', 'n_exponents'), description="contraction coefficients $c_{i j}$ defining the contracted basis functions with respect to *normalized* primitive Gaussian functions. They define the Gaussian basis functions as described in section_gaussian_basis_group."),
        "exponents": Q("exponents", "float", unit="1 / meter ** 2", shape=('n_exponents',), description="Exponents $\\alpha_j$ of the Gaussian functions defining this basis set $exp(-\\alpha_j r^2)$. One should be careful about the units of the coefficients."),
        "ls": Q("ls", "float", shape=('n_contractions',), description="Azimuthal quantum number ($l$) values (of the angular part given by the spherical harmonic $Y_{l m}$ of the various contracted basis functions)."),
        "n_contractions": Q("n_contractions", "int", description="Gives the number of different contractions, i.e. resulting basis functions in a gaussian_basis_group section."),
        "n_exponents": Q("n_exponents", "int", description="Gives the number of different Gaussian exponents in a section_gaussian_basis_group section.")},
        {},
        "Section that describes a group of Gaussian contractions. Groups allow one to calculate the primitive Gaussian integrals once for several different linear combinations of them. This defines basis functions with radial part $f_i(r) =…",
    )

GaussianBasisGroup._m_definition.cls = GaussianBasisGroup


class HoppingMatrix(Section):
    """Section containing the hopping/overlap matrix elements between N projected orbitals. This is also the output of a TB calculation."""

    __slots__ = ()
    degeneracy_factors: list[int]
    n_orbitals: int
    n_wigner_seitz_points: int
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.HoppingMatrix",
        {"degeneracy_factors": Q("degeneracy_factors", "int", shape=('n_wigner_seitz_points',), description="Degeneracy of each Wigner-Seitz grid point."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of projected orbitals."),
        "n_wigner_seitz_points": Q("n_wigner_seitz_points", "int", description="Number of Wigner-Seitz real points."),
        "value": Q("value", "float", shape=('n_wigner_seitz_points', 'n_orbitals * n_orbitals', 7), description="Real space hopping matrix for each Wigner-Seitz grid point. The elements are defined as follows:")},
        {},
        "Section containing the hopping/overlap matrix elements between N projected orbitals. This is also the output of a TB calculation.",
    )

HoppingMatrix._m_definition.cls = HoppingMatrix


class HubbardKanamoriModel(Section):
    """Setup of the local Hubbard model."""

    __slots__ = ()
    double_counting_correction: str
    j: Quantity
    jh: Quantity
    n_orbital: int
    orbital: str
    slater_integrals: Quantity
    u: Quantity
    u_effective: Quantity
    umn: Quantity
    up: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.HubbardKanamoriModel",
        {"double_counting_correction": Q("double_counting_correction", "str", description="Name of the double counting correction algorithm applied."),
        "j": Q("j", "float", unit="joule", description="Value of the exchange interaction. In rotational invariant systems, j = jh."),
        "jh": Q("jh", "float", unit="joule", description="Value of the (interorbital) Hund's coupling."),
        "n_orbital": Q("n_orbital", "int", description="Number of non-degenerated orbitals of the same type (s, p, d, f, ...)."),
        "orbital": Q("orbital", "str", description="Orbital label corresponding to the Hubbard model. The typical orbitals with strong Hubbard interactions have partially filled '3d', '4d' and '4f' orbitals."),
        "slater_integrals": Q("slater_integrals", "float", unit="joule", shape=(3,), description="Value of the Slater integrals (F0, F2, F4) in spherical harmonics used to derive the local Hubbard interactions:"),
        "u": Q("u", "float", unit="joule", description="Value of the (intraorbital) Hubbard interaction"),
        "u_effective": Q("u_effective", "float", unit="joule", description="Value of the effective U parameter (u - j)."),
        "umn": Q("umn", "float", unit="joule", shape=('n_orbital', 'n_orbital'), description="Value of the local Coulomb interaction matrix."),
        "up": Q("up", "float", unit="joule", description="Value of the (interorbital) Coulomb interaction. In rotational invariant systems, up = u - 2 * jh.")},
        {},
        "Setup of the local Hubbard model.",
    )

HubbardKanamoriModel._m_definition.cls = HubbardKanamoriModel


class Interaction(Section):
    """Section containing the parameters of a contribution to a force field model."""

    __slots__ = ()
    atom_indices: int
    atom_labels: list[str]
    functional_form: str
    n_atoms: int
    n_interactions: int
    n_parameters: int
    name: str
    parameters: Any
    type: str
    contributions: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Interaction",
        {"atom_indices": Q("atom_indices", "int", description="Indices of the atoms in the system described by the interaction. Can be a list of lists for interaction groupings."),
        "atom_labels": Q("atom_labels", "str", shape=('n_interactions', 'n_atoms'), description="Labels of the atoms described by the interaction. Can be a list of lists for interaction groupings."),
        "functional_form": Q("functional_form", "str", description="Specifies the functional form of the interaction potential."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms included in (each instance of) the interaction."),
        "n_interactions": Q("n_interactions", "int", description="Total number of interactions of this type for interaction groupings."),
        "n_parameters": Q("n_parameters", "int", description="Specifies the number of parameters in the interaction potential."),
        "name": Q("name", "str", description="Specifies the name of the potential. Can contain information on the species, cut-offs, potential versions."),
        "parameters": Q("parameters", "other", description="Dictionary of label and parameters of the interaction potential."),
        "type": Q("type", "str", description="Denotes the classification of the potential.")},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.method.Interaction", True)},
        "Section containing the parameters of a contribution to a force field model.",
    )

Interaction._m_definition.cls = Interaction


class KMesh(Mesh):
    """Contains the settings for a sampling mesh in 3D reciprocal space. Supports uniformly-spaced meshes, line paths along high-symmetry points, as well as symmetry-reduced and full representations."""

    __slots__ = ()
    all_points: list[float]
    high_symmetry_points: list[str]
    offset: list[float]
    line_path_segments: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.KMesh",
        {"all_points": Q("all_points", "float", shape=('*', 3), description="Full list of the mesh points without any symmetry operations."),
        "high_symmetry_points": Q("high_symmetry_points", "str", shape=('*',), description="Named high symmetry points in the mesh."),
        "offset": Q("offset", "float", shape=(3,), description="Offset vector shifting the mesh with respect to a Gamma-centered case.")},
        {"line_path_segments": S("line_path_segments", "nomad.datamodel.metainfo.simulation.method.LinePathSegment", True)},
        "Contains the settings for a sampling mesh in 3D reciprocal space. Supports uniformly-spaced meshes, line paths along high-symmetry points, as well as symmetry-reduced and full representations.",
    )

KMesh._m_definition.cls = KMesh


class LatticeModelHamiltonian(Section):
    """Section containing the parameters of the non-interacting parts of a lattice model Hamiltonian."""

    __slots__ = ()
    lattice_name: str
    n_neighbors: int
    t_parameters: list[Any]
    hopping_matrix: HoppingMatrix
    hubbard_kanamori_model: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.LatticeModelHamiltonian",
        {"lattice_name": Q("lattice_name", "str", description="Name of the lattice to identify the model. E.g., 'Square', 'Honeycomb'."),
        "n_neighbors": Q("n_neighbors", "int", description="Number of direct neighbors considered for the hopping integrals."),
        "t_parameters": Q("t_parameters", "other", shape=('n_neighbors',), description="Hopping parameters for simple models, with [t, t`, t``, etc].")},
        {"hopping_matrix": S("hopping_matrix", "nomad.datamodel.metainfo.simulation.method.HoppingMatrix", False),
        "hubbard_kanamori_model": S("hubbard_kanamori_model", "nomad.datamodel.metainfo.simulation.method.HubbardKanamoriModel", True)},
        "Section containing the parameters of the non-interacting parts of a lattice model Hamiltonian.",
    )

LatticeModelHamiltonian._m_definition.cls = LatticeModelHamiltonian


class LinePathSegment(Section):
    """Contains the settings for a single line path segment in a mesh."""

    __slots__ = ()
    end_point: str
    n_points: int
    points: list[float]
    start_point: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.LinePathSegment",
        {"end_point": Q("end_point", "str", description="Name of the high-symmetry end point of the line path segment."),
        "n_points": Q("n_points", "int", description="Number of points in the line path segment."),
        "points": Q("points", "float", shape=('*', 3), description="List of all the points in the line path segment."),
        "start_point": Q("start_point", "str", description="Name of the hihg-symmetry starting point of the line path segment.")},
        {},
        "Contains the settings for a single line path segment in a mesh.",
    )

LinePathSegment._m_definition.cls = LinePathSegment


class Method(_data.ArchiveSection):
    """Section containing the various parameters that define the theory and the approximations (convergence, thresholds, etc.) behind the calculation."""

    __slots__ = ()
    core_method_ref: ArchiveReference
    methods_ref: list[ArchiveReference]
    n_references: int
    starting_method_ref: ArchiveReference
    stress_tensor_method: str
    atom_parameters: SectionList
    bse: BSE
    core_hole: CoreHoleSpectra
    dft: DFT
    dmft: DMFT
    electronic: Electronic
    electrons_representation: SectionList
    force_field: ForceField
    frequency_mesh: SectionList
    gw: GW_
    k_mesh: KMesh
    lattice_model_hamiltonian: SectionList
    molecule_parameters: SectionList
    photon: SectionList
    scf: Scf
    tb: TB
    time_mesh: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Method",
        {"core_method_ref": Q("core_method_ref", "reference", description="Links the current section method to a section method containing the core settings."),
        "methods_ref": Q("methods_ref", "reference", shape=('n_references',), description="Links the section method to other method sections. For instance, one calculation is a perturbation performed using a self-consistent field (SCF) calculation as starting point, or a simulated system is partitioned in regions with…"),
        "n_references": Q("n_references", "int", description="Number of references to the current method."),
        "starting_method_ref": Q("starting_method_ref", "reference", description="Links the current section method to a section method containing the starting parameters."),
        "stress_tensor_method": Q("stress_tensor_method", "str", description="Specifies the method used to calculate stress_tensor for, e.g., molecular dynamics and geometry optimization.")},
        {"atom_parameters": S("atom_parameters", "nomad.datamodel.metainfo.simulation.method.AtomParameters", True),
        "bse": S("bse", "nomad.datamodel.metainfo.simulation.method.BSE", False),
        "core_hole": S("core_hole", "nomad.datamodel.metainfo.simulation.method.CoreHoleSpectra", False),
        "dft": S("dft", "nomad.datamodel.metainfo.simulation.method.DFT", False),
        "dmft": S("dmft", "nomad.datamodel.metainfo.simulation.method.DMFT", False),
        "electronic": S("electronic", "nomad.datamodel.metainfo.simulation.method.Electronic", False),
        "electrons_representation": S("electrons_representation", "nomad.datamodel.metainfo.simulation.method.BasisSetContainer", True),
        "force_field": S("force_field", "nomad.datamodel.metainfo.simulation.method.ForceField", False),
        "frequency_mesh": S("frequency_mesh", "nomad.datamodel.metainfo.simulation.method.FrequencyMesh", True),
        "gw": S("gw", "nomad.datamodel.metainfo.simulation.method.GW", False),
        "k_mesh": S("k_mesh", "nomad.datamodel.metainfo.simulation.method.KMesh", False),
        "lattice_model_hamiltonian": S("lattice_model_hamiltonian", "nomad.datamodel.metainfo.simulation.method.LatticeModelHamiltonian", True),
        "molecule_parameters": S("molecule_parameters", "nomad.datamodel.metainfo.simulation.method.MoleculeParameters", True),
        "photon": S("photon", "nomad.datamodel.metainfo.simulation.method.Photon", True),
        "scf": S("scf", "nomad.datamodel.metainfo.simulation.method.Scf", False),
        "tb": S("tb", "nomad.datamodel.metainfo.simulation.method.TB", False),
        "time_mesh": S("time_mesh", "nomad.datamodel.metainfo.simulation.method.TimeMesh", True)},
        "Section containing the various parameters that define the theory and the approximations (convergence, thresholds, etc.) behind the calculation.",
    )

Method._m_definition.cls = Method


class Model(Section):
    """Section containing the parameters of a force field model. If specified, the parameters corresponding to the individual contributions to the model are given in contributions. Otherwise, the parameters can also be found in a reference to…"""

    __slots__ = ()
    name: str
    reference: str
    contributions: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Model",
        {"name": Q("name", "str", description="Identifies the name of the model."),
        "reference": Q("reference", "str", description="Reference to the model e.g. DOI, URL.")},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.method.Interaction", True)},
        "Section containing the parameters of a force field model. If specified, the parameters corresponding to the individual contributions to the model are given in contributions. Otherwise, the parameters can also be found in a reference to…",
    )

Model._m_definition.cls = Model


class MoleculeParameters(Section):
    """Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind."""

    __slots__ = ()
    label: str
    n_atoms: int
    atom_parameters: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.MoleculeParameters",
        {"label": Q("label", "str", description="String to identify the molecule."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the molecule.")},
        {"atom_parameters": S("atom_parameters", "nomad.datamodel.metainfo.simulation.method.AtomParameters", True)},
        "Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind.",
    )

MoleculeParameters._m_definition.cls = MoleculeParameters


class NeighborSearching(Section):
    """Section containing the parameters for neighbor searching/lists during a molecular dynamics run."""

    __slots__ = ()
    neighbor_update_cutoff: Quantity
    neighbor_update_frequency: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.NeighborSearching",
        {"neighbor_update_cutoff": Q("neighbor_update_cutoff", "float", unit="meter", description="The distance cutoff for determining the neighbor list."),
        "neighbor_update_frequency": Q("neighbor_update_frequency", "int", description="Number of timesteps between updating the neighbor list.")},
        {},
        "Section containing the parameters for neighbor searching/lists during a molecular dynamics run.",
    )

NeighborSearching._m_definition.cls = NeighborSearching


class OrbitalAPW(Section):
    """Definition of a APW wavefunction per orbital."""

    __slots__ = ()
    boundary_condition_order: int
    core_level: bool
    energy_parameter: Quantity
    energy_parameter_n: int
    j_quantum_number: float
    kappa_quantum_number: float
    l_quantum_number: int
    n_quantum_number: int
    occupation: float
    order: int
    type: str
    update: bool
    updated: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.OrbitalAPW",
        {"boundary_condition_order": Q("boundary_condition_order", "int", description="Differential order to which the radial wavefunction is matched at the boundary."),
        "core_level": Q("core_level", "bool", description="Boolean denoting whether the orbital is treated differently from valence orbitals."),
        "energy_parameter": Q("energy_parameter", "float", unit="joule", shape=('*',), description="Reference energy parameter for the augmented plane wave (APW) basis set. Is used to set the energy parameter for each state."),
        "energy_parameter_n": Q("energy_parameter_n", "int", description="Reference number of radial nodes for the augmented plane wave (APW) basis set. This is used to derive the `energy_parameter`."),
        "j_quantum_number": Q("j_quantum_number", "float", description="Total angular momentum quantum number $j$ specifying the orbital, where $j$ ranges from $l-s$ to $l+s$."),
        "kappa_quantum_number": Q("kappa_quantum_number", "float", description="Relativistic angular momentum quantum number specifying the orbital $\\kappa = (l-j)(2j+1)$."),
        "l_quantum_number": Q("l_quantum_number", "int", description="Angular momentum / azimuthal quantum number $l$ specifying the orbital."),
        "n_quantum_number": Q("n_quantum_number", "int", description="Main quantum number $n$ specifying the orbital."),
        "occupation": Q("occupation", "float", description="Number of electrons populating the orbital."),
        "order": Q("order", "int", description="Derivative order of the radial wavefunction term."),
        "type": Q("type", "enum", values=('APW', 'LAPW', 'LO', 'spherical Dirac'), description="State"),
        "update": Q("update", "bool", description="Allow the code to optimize the initial energy parameter."),
        "updated": Q("updated", "bool", description="Initial energy parameter after code optimization.")},
        {},
        "Definition of a APW wavefunction per orbital.",
    )

OrbitalAPW._m_definition.cls = OrbitalAPW


class Photon(Section):
    """Section containing the details of the photon field used for spectrum calculations."""

    __slots__ = ()
    energy: Quantity
    momentum_transfer: list[float]
    multipole_type: str
    polarization: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Photon",
        {"energy": Q("energy", "float", unit="joule", description="Photon energy."),
        "momentum_transfer": Q("momentum_transfer", "float", shape=(3,), description="Momentum transfer which would be important for quadrupole or NRIXS or Raman."),
        "multipole_type": Q("multipole_type", "str", description="Type used for the multipolar expansion: dipole, quadrupole, NRIXS, Raman, etc."),
        "polarization": Q("polarization", "float", shape=(3,), description="Direction of the photon polarization in cartesian coordinates.")},
        {},
        "Section containing the details of the photon field used for spectrum calculations.",
    )

Photon._m_definition.cls = Photon


class Pseudopotential(Section):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.method.Pseudopotential``."""

    __slots__ = ()
    cutoff: Quantity
    l_max: int
    lm_max: int
    name: str
    norm_conserving: bool
    type: str
    xc_functional_name: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Pseudopotential",
        {"cutoff": Q("cutoff", "float", unit="joule", description="Minimum recommended spherical cutoff energy for any plane-wave basis set using the pseudopotential."),
        "l_max": Q("l_max", "int", description="Maximum angular momentum of the pseudopotential projectors."),
        "lm_max": Q("lm_max", "int", description="Maximum magnetic momentum of the pseudopotential projectors."),
        "name": Q("name", "str", description="Native code name of the pseudopotential."),
        "norm_conserving": Q("norm_conserving", "bool", description="Denotes whether the pseudopotential is norm-conserving."),
        "type": Q("type", "enum", values=('PAW', 'US MBK', 'US V'), description="Pseudopotential classification. | abbreviation | description | DOI | | ------------ | ----------- | --------- | | `'US'` | Ultra-soft | | | `'PAW'` | Projector augmented wave | | | `'V'` | Vanderbilt |…"),
        "xc_functional_name": Q("xc_functional_name", "str", shape=('*',), description="Name of the exchange-correlation functional used to generate the pseudopotential. Follows the libxc naming convention.")},
        {},
        "",
    )

Pseudopotential._m_definition.cls = Pseudopotential


class Scf(Section):
    """Section containing the parameters related to self consistency."""

    __slots__ = ()
    minimization_algorithm: str
    n_max_iteration: int
    native_tier: str
    threshold_density_change: float
    threshold_energy_change: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Scf",
        {"minimization_algorithm": Q("minimization_algorithm", "str", description="Specifies the algorithm used for self consistency minimization."),
        "n_max_iteration": Q("n_max_iteration", "int", description="Specifies the maximum number of allowed self-consistent field (SCF) iterations in a calculation."),
        "native_tier": Q("native_tier", "str", description="The code-specific tag indicating the precision used for the self-consistent cycle."),
        "threshold_density_change": Q("threshold_density_change", "float", description="Specifies the threshold for the average charge density change between two subsequent self-consistent field (SCF) iterations. The SCF is considered converged when the density change between two SCF cycles is below the threshold (possibly…"),
        "threshold_energy_change": Q("threshold_energy_change", "float", unit="joule", description="Specifies the threshold for the total energy change between two subsequent self-consistent field (SCF) iterations. The SCF is considered converged when the total-energy change between two SCF cycles is below the threshold (possibly in…")},
        {},
        "Section containing the parameters related to self consistency.",
    )

Scf._m_definition.cls = Scf


class Screening(ExcitedStateMethodology):
    """Section containing the various parameters that define a screening calculation, as for example, in RPA."""

    __slots__ = ()
    dielectric_infinity: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Screening",
        {"dielectric_infinity": Q("dielectric_infinity", "int", description="Value of the static dielectric constant at infinite q. For metals, this is infinite (or a very large value), while for insulators is finite.")},
        {},
        "Section containing the various parameters that define a screening calculation, as for example, in RPA.",
    )

Screening._m_definition.cls = Screening


class SlaterKoster(Section):
    """Section containing the various parameters that define a Slater-Koster"""

    __slots__ = ()
    bonds: SectionList
    orbitals: SectionList
    overlaps: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.SlaterKoster",
        {},
        {"bonds": S("bonds", "nomad.datamodel.metainfo.simulation.method.SlaterKosterBond", True),
        "orbitals": S("orbitals", "nomad.datamodel.metainfo.simulation.method.TightBindingOrbital", True),
        "overlaps": S("overlaps", "nomad.datamodel.metainfo.simulation.method.SlaterKosterBond", True)},
        "Section containing the various parameters that define a Slater-Koster",
    )

SlaterKoster._m_definition.cls = SlaterKoster


class TwoCenterBond(Section):
    """Section to define a two-center approximation bond between two atoms."""

    __slots__ = ()
    bond_label: str
    center1: TightBindingOrbital
    center2: TightBindingOrbital
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.TwoCenterBond",
        {"bond_label": Q("bond_label", "str", description="Name of the Slater-Koster bond to identify the bond.")},
        {"center1": S("center1", "nomad.datamodel.metainfo.simulation.method.TightBindingOrbital", False),
        "center2": S("center2", "nomad.datamodel.metainfo.simulation.method.TightBindingOrbital", False)},
        "Section to define a two-center approximation bond between two atoms.",
    )

TwoCenterBond._m_definition.cls = TwoCenterBond


class SlaterKosterBond(TwoCenterBond):
    """Section to define a two-center approximation bond between two atoms"""

    __slots__ = ()
    ddd: float
    ddp: float
    dds: float
    dfd: float
    dfp: float
    dfs: float
    ffd: float
    fff: float
    ffp: float
    ffs: float
    pdp: float
    pds: float
    pfp: float
    pfs: float
    ppp: float
    pps: float
    sds: float
    sfs: float
    sps: float
    sss: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.SlaterKosterBond",
        {"ddd": Q("ddd", "float", description="The Slater Koster integral of type delta between two d orbitals."),
        "ddp": Q("ddp", "float", description="The Slater Koster integral of type pi between two d orbitals."),
        "dds": Q("dds", "float", description="The Slater Koster integral of type sigma between two d orbitals."),
        "dfd": Q("dfd", "float", description="The Slater Koster integral of type delta between d and f orbitals."),
        "dfp": Q("dfp", "float", description="The Slater Koster integral of type pi between d and f orbitals."),
        "dfs": Q("dfs", "float", description="The Slater Koster integral of type sigma between d and f orbitals."),
        "ffd": Q("ffd", "float", description="The Slater Koster integral of type delta between two f orbitals."),
        "fff": Q("fff", "float", description="The Slater Koster integral of type phi between two f orbitals."),
        "ffp": Q("ffp", "float", description="The Slater Koster integral of type pi between two f orbitals."),
        "ffs": Q("ffs", "float", description="The Slater Koster integral of type sigma between two f orbitals."),
        "pdp": Q("pdp", "float", description="The Slater Koster integral of type pi between p and d orbitals."),
        "pds": Q("pds", "float", description="The Slater Koster integral of type sigma between p and d orbitals."),
        "pfp": Q("pfp", "float", description="The Slater Koster integral of type pi between p and f orbitals."),
        "pfs": Q("pfs", "float", description="The Slater Koster integral of type sigma between p and f orbitals."),
        "ppp": Q("ppp", "float", description="The Slater Koster integral of type pi between two p orbitals."),
        "pps": Q("pps", "float", description="The Slater Koster integral of type sigma between two p orbitals."),
        "sds": Q("sds", "float", description="The Slater Koster integral of type sigma between s and d orbitals."),
        "sfs": Q("sfs", "float", description="The Slater Koster integral of type sigma between s and f orbitals."),
        "sps": Q("sps", "float", description="The Slater Koster integral of type sigma between s and p orbitals."),
        "sss": Q("sss", "float", description="The Slater Koster integral of type sigma between two s orbitals.")},
        {},
        "Section to define a two-center approximation bond between two atoms",
    )

SlaterKosterBond._m_definition.cls = SlaterKosterBond


class Smearing(Section):
    """Section containing the parameters related to the smearing of the electronic density of states at the Fermi level."""

    __slots__ = ()
    kind: str
    width: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Smearing",
        {"kind": Q("kind", "str", description="Specifies the kind of smearing on the electron occupation used to calculate the free energy (see energy_free)"),
        "width": Q("width", "float", description="Specifies the width of the smearing in energy for the electron occupation used to calculate the free energy (see energy_free).")},
        {},
        "Section containing the parameters related to the smearing of the electronic density of states at the Fermi level.",
    )

Smearing._m_definition.cls = Smearing


class TB(Model):
    """Section containing the parameters pertaining to a tight-binding calculation. The TB model can be derived from the Slater-Koster integrals, the xTB perturbation theory, or the Wannier projection."""

    __slots__ = ()
    slater_koster: SlaterKoster
    wannier: Wannier
    xtb: xTB
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.TB",
        {},
        {"slater_koster": S("slater_koster", "nomad.datamodel.metainfo.simulation.method.SlaterKoster", False),
        "wannier": S("wannier", "nomad.datamodel.metainfo.simulation.method.Wannier", False),
        "xtb": S("xtb", "nomad.datamodel.metainfo.simulation.method.xTB", False)},
        "Section containing the parameters pertaining to a tight-binding calculation. The TB model can be derived from the Slater-Koster integrals, the xTB perturbation theory, or the Wannier projection.",
    )

TB._m_definition.cls = TB


class TightBindingOrbital(Section):
    """Section to define an orbital including the name of orbital and shell number and the on-site energy."""

    __slots__ = ()
    atom_index: int
    cell_index: list[int]
    onsite_energy: float
    orbital_name: str
    shell: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.TightBindingOrbital",
        {"atom_index": Q("atom_index", "int", description="The index of the atom."),
        "cell_index": Q("cell_index", "int", shape=(3,), description="The index of the cell in 3 dimensional."),
        "onsite_energy": Q("onsite_energy", "float", description="On-site energy of the orbital."),
        "orbital_name": Q("orbital_name", "str", description="The name of the orbital."),
        "shell": Q("shell", "int", description="The shell number.")},
        {},
        "Section to define an orbital including the name of orbital and shell number and the on-site energy.",
    )

TightBindingOrbital._m_definition.cls = TightBindingOrbital


class TimeMesh(Mesh):
    """Contains the settings for a sampling mesh in 1D time space, either real or imaginary."""

    __slots__ = ()
    smearing: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.TimeMesh",
        {"smearing": Q("smearing", "float", description="Numerical smearing parameter used for convolutions.")},
        {},
        "Contains the settings for a sampling mesh in 1D time space, either real or imaginary.",
    )

TimeMesh._m_definition.cls = TimeMesh


class Wannier(Section):
    """Section containing the various parameters that define a Wannier tight-binding method."""

    __slots__ = ()
    convergence_tolerance_max_localization: float
    energy_window_inner: Quantity
    energy_window_outer: Quantity
    is_maximally_localized: bool
    n_bands: int
    n_projected_orbitals: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.Wannier",
        {"convergence_tolerance_max_localization": Q("convergence_tolerance_max_localization", "float", description="Convergence tolerance for maximal localization of the projected orbitals."),
        "energy_window_inner": Q("energy_window_inner", "float", unit="electron_volt", shape=(2,), description="Bottom and top of the inner energy window used for the projection."),
        "energy_window_outer": Q("energy_window_outer", "float", unit="electron_volt", shape=(2,), description="Bottom and top of the outer energy window used for the projection."),
        "is_maximally_localized": Q("is_maximally_localized", "bool", description="Are the projected orbitals maximally localized or just a single-shot projection?"),
        "n_bands": Q("n_bands", "int", description="Number of input Bloch bands to calculate the projection matrix."),
        "n_projected_orbitals": Q("n_projected_orbitals", "int", description="Number of Wannier orbitals used to fit the DFT band structure")},
        {},
        "Section containing the various parameters that define a Wannier tight-binding method.",
    )

Wannier._m_definition.cls = Wannier


class XCFunctional(Model):
    """Section describing the exchange-correlation functional used in the DFT calculation. The name of the exchange-correlation functional is given by name and the reference to the published functional is provided by reference. Other…"""

    __slots__ = ()
    contributions: SectionList
    correlation: SectionList
    exchange: SectionList
    hybrid: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.XCFunctional",
        {},
        {"contributions": S("contributions", "nomad.datamodel.metainfo.simulation.method.Functional", True),
        "correlation": S("correlation", "nomad.datamodel.metainfo.simulation.method.Functional", True),
        "exchange": S("exchange", "nomad.datamodel.metainfo.simulation.method.Functional", True),
        "hybrid": S("hybrid", "nomad.datamodel.metainfo.simulation.method.Functional", True)},
        "Section describing the exchange-correlation functional used in the DFT calculation. The name of the exchange-correlation functional is given by name and the reference to the published functional is provided by reference. Other…",
    )

XCFunctional._m_definition.cls = XCFunctional


class xTB(Model):
    """Section containing the parameters pertaining to an extended tight-binding (xTB) calculation."""

    __slots__ = ()
    coulomb: SectionList
    hamiltonian: SectionList
    magnetic: SectionList
    overlap: SectionList
    repulsion: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.method.xTB",
        {},
        {"coulomb": S("coulomb", "nomad.datamodel.metainfo.simulation.method.Interaction", True),
        "hamiltonian": S("hamiltonian", "nomad.datamodel.metainfo.simulation.method.Interaction", True),
        "magnetic": S("magnetic", "nomad.datamodel.metainfo.simulation.method.Interaction", True),
        "overlap": S("overlap", "nomad.datamodel.metainfo.simulation.method.Interaction", True),
        "repulsion": S("repulsion", "nomad.datamodel.metainfo.simulation.method.Interaction", True)},
        "Section containing the parameters pertaining to an extended tight-binding (xTB) calculation.",
    )

xTB._m_definition.cls = xTB


class MessageRun(Section):
    """Contains warning, error, and info messages of the run."""

    __slots__ = ()
    type: str
    value: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.run.MessageRun",
        {"type": Q("type", "str", description="Type of the message. Can be one of warning, error, info, debug."),
        "value": Q("value", "str", description="Value of the message of the computational program, given by type.")},
        {},
        "Contains warning, error, and info messages of the run.",
    )

MessageRun._m_definition.cls = MessageRun


class Program(Section):
    """Contains the specifications of the program."""

    __slots__ = ()
    compilation_datetime: Quantity
    compilation_host: str
    name: str
    version: str
    version_internal: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.run.Program",
        {"compilation_datetime": Q("compilation_datetime", "float", unit="second", description="Contains the program compilation date and time from *Unix epoch* (00:00:00 UTC on 1 January 1970) in seconds. For date and times without a timezone, the default timezone GMT is used."),
        "compilation_host": Q("compilation_host", "str", description="Specifies the host on which the program was compiled."),
        "name": Q("name", "str", description="Specifies the name of the program that generated the data."),
        "version": Q("version", "str", description="Specifies the official release version of the program that was used."),
        "version_internal": Q("version_internal", "str", description="Specifies a program version tag used internally for development purposes. Any kind of tagging system is supported, including git commit hashes.")},
        {},
        "Contains the specifications of the program.",
    )

Program._m_definition.cls = Program


class Run(_data.ArchiveSection):
    """Every section run represents a single call of a program."""

    __slots__ = ()
    calculation_file_uri: str
    clean_end: bool
    n_references: int
    raw_id: str
    runs_ref: list[ArchiveReference]
    starting_run_ref: ArchiveReference
    calculation: SectionList
    message: MessageRun
    method: SectionList
    program: Program
    system: SectionList
    time_run: TimeRun
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.run.Run",
        {"calculation_file_uri": Q("calculation_file_uri", "str", description="Contains the nomad uri of a raw the data file connected to the current run. There should be an value for the main_file_uri and all ancillary files."),
        "clean_end": Q("clean_end", "bool", description="Indicates whether this run terminated properly (true), or if it was killed or exited with an error code unequal to zero (false)."),
        "n_references": Q("n_references", "int", description="Number of references to the current section calculation."),
        "raw_id": Q("raw_id", "str", description="An optional calculation id, if one is found in the code input/output files."),
        "runs_ref": Q("runs_ref", "reference", shape=('n_references',), description="Links the the current section to other run sections. Such a link is necessary for example for workflows that may contain a series of runs."),
        "starting_run_ref": Q("starting_run_ref", "reference", description="Links the current section run to a section run containing the calculations from which the current section starts.")},
        {"calculation": S("calculation", "nomad.datamodel.metainfo.simulation.calculation.Calculation", True),
        "message": S("message", "nomad.datamodel.metainfo.simulation.run.MessageRun", False),
        "method": S("method", "nomad.datamodel.metainfo.simulation.method.Method", True),
        "program": S("program", "nomad.datamodel.metainfo.simulation.run.Program", False),
        "system": S("system", "nomad.datamodel.metainfo.simulation.system.System", True),
        "time_run": S("time_run", "nomad.datamodel.metainfo.simulation.run.TimeRun", False)},
        "Every section run represents a single call of a program.",
    )

Run._m_definition.cls = Run


class TimeRun(Section):
    """Contains information on timing information of the run."""

    __slots__ = ()
    cpu1_end: Quantity
    cpu1_start: Quantity
    date_end: Quantity
    date_start: Quantity
    wall_end: Quantity
    wall_start: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.run.TimeRun",
        {"cpu1_end": Q("cpu1_end", "float", unit="second", description="Stores the end time of the run on CPU 1."),
        "cpu1_start": Q("cpu1_start", "float", unit="second", description="Stores the start time of the run on CPU 1."),
        "date_end": Q("date_end", "float", unit="second", description="Stores the end date of the run as time since the *Unix epoch* (00:00:00 UTC on 1 January 1970) in seconds. For date and times without a timezone, the default timezone GMT is used."),
        "date_start": Q("date_start", "float", unit="second", description="Stores the start date of the run as time since the *Unix epoch* (00:00:00 UTC on 1 January 1970) in seconds. For date and times without a timezone, the default timezone GMT is used."),
        "wall_end": Q("wall_end", "float", unit="second", description="Stores the internal wall-clock time at the end of the run."),
        "wall_start": Q("wall_start", "float", unit="second", description="Stores the internal wall-clock time from the start of the run.")},
        {},
        "Contains information on timing information of the run.",
    )

TimeRun._m_definition.cls = TimeRun


class Atoms(Section):
    """Describes the atomic structure of the physical system. This includes the atom positions, lattice vectors, etc."""

    __slots__ = ()
    atomic_numbers: list[int]
    bond_list: int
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
        "nomad.datamodel.metainfo.simulation.system.Atoms",
        {"atomic_numbers": Q("atomic_numbers", "int", shape=('n_atoms',), description="List of atomic numbers Z of the atoms identified in labels. If a species cannot be assigned Z, a negative value can also be used to distinguish it."),
        "bond_list": Q("bond_list", "int", description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within the entire system."),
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


class AtomsGroup(Section):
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
        "nomad.datamodel.metainfo.simulation.system.AtomsGroup",
        {"atom_indices": Q("atom_indices", "int", shape=('n_atoms',), description="Indices of the atoms in the group with respect to the system."),
        "bond_list": Q("bond_list", "int", description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within this atoms_group."),
        "composition_formula": Q("composition_formula", "str", description="The overall composition of the group with respect to its subgroups. The syntax for a groups composed of X and Y with x and y components of each, respectively, is X(x)Y(y)."),
        "index": Q("index", "int", description="Index of the group with respect to its parent group."),
        "is_molecule": Q("is_molecule", "bool", description="Denotes if the atoms in this group represent a molecule. That is, all atoms in the group are connected via bonds, and no other atoms contain bonds with these atoms."),
        "label": Q("label", "str", description="Label of the group."),
        "n_atoms": Q("n_atoms", "int", description="The total number of atoms in the group."),
        "type": Q("type", "str", description="Type of the group.")},
        {"atoms_group": S("atoms_group", "nomad.datamodel.metainfo.simulation.system.AtomsGroup", True)},
        "Describes a group of atoms which may constitute a sub system as in the case of a molecule.",
    )

AtomsGroup._m_definition.cls = AtomsGroup


class Constraint(Section):
    """Section describing a constraint between arbitrary atoms."""

    __slots__ = ()
    atom_indices: list[int]
    kind: str
    n_atoms: int
    n_constraints: int
    parameters: Any
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.Constraint",
        {"atom_indices": Q("atom_indices", "int", shape=('n_constraints', 'n_atoms'), description="List of the indexes involved in this constraint."),
        "kind": Q("kind", "str", description="Short and unique name for this constraint type. Could be fix_a where a can be x, y, z denoting a constraint along a cartesian direction, xy, xz, yz denoting a constaint along a cartesian plane, xyz denoting a fixed position, distance…"),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms involved in this constraint."),
        "n_constraints": Q("n_constraints", "int", description="Number of constraints of this type."),
        "parameters": Q("parameters", "other", description="Explicit constraint parameters for this kind of constraint (depending on the constraint type, some might be given implicitly through other means).")},
        {},
        "Section describing a constraint between arbitrary atoms.",
    )

Constraint._m_definition.cls = Constraint


class Descriptors(Section):
    """Contains atomic descriptors and structural representations"""

    __slots__ = ()
    soap: SOAP
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.Descriptors",
        {},
        {"soap": S("soap", "nomad.datamodel.metainfo.simulation.system.SOAP", False)},
        "Contains atomic descriptors and structural representations",
    )

Descriptors._m_definition.cls = Descriptors


class Prototype(Section):
    """Information on the prototype corresponding to the current section."""

    __slots__ = ()
    aflow_id: str
    aflow_url: str
    assignment_method: str
    label: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.Prototype",
        {"aflow_id": Q("aflow_id", "str", description="AFLOW id of the prototype (see http://aflowlib.org/CrystalDatabase/prototype_index.html) identified on the basis of the space_group and normalized_wyckoff."),
        "aflow_url": Q("aflow_url", "str", description="Url to the AFLOW definition of the prototype (see http://aflowlib.org/CrystalDatabase/prototype_index.html) identified on the basis of the space_group and normalized_wyckoff."),
        "assignment_method": Q("assignment_method", "str", description="Method used to identify the prototype."),
        "label": Q("label", "str", description="Label of the prototype identified on the basis of the space_group and normalized_wyckoff. The label is in the same format as in the read_prototypes function: <space_group_number>-<prototype_name>-<Pearson's symbol>).")},
        {},
        "Information on the prototype corresponding to the current section.",
    )

Prototype._m_definition.cls = Prototype


class SOAP(Section):
    """SOAP descritors and representations"""

    __slots__ = ()
    atom_sigma: float
    global_soap: list[float]
    global_tr_soap: list[float]
    l_max: int
    n_max: int
    r_cut: float
    soap: list[float]
    tr_soap: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.SOAP",
        {"atom_sigma": Q("atom_sigma", "float", description="Width of Gaussians used in density expansion"),
        "global_soap": Q("global_soap", "float", shape=('*', '*', '*'), description="Full SOAP, c_znlm averaged across sites, stored in array format."),
        "global_tr_soap": Q("global_tr_soap", "float", shape=('*',), description="Normalised, tensor-reduced global, c_znlm averaged across sites, SOAP stored as a flat vector."),
        "l_max": Q("l_max", "int", description="Order of Spherical harmonics."),
        "n_max": Q("n_max", "int", description="Number of radial basis functions in density expansion"),
        "r_cut": Q("r_cut", "float", description="Cutoff distance defining each local environment."),
        "soap": Q("soap", "float", shape=('n_sites', '*', '*', '*'), description="Full SOAP stored in array format."),
        "tr_soap": Q("tr_soap", "float", shape=('n_sites', '*'), description="Normalised, tensor-reduced SOAP stored as a flat vector.")},
        {},
        "SOAP descritors and representations",
    )

SOAP._m_definition.cls = SOAP


class SpringerMaterial(Section):
    """Contains results of classification of materials with the same formula according to Springer Materials. These include material and compound classsification, formula, id, and references from the Springer Materials database."""

    __slots__ = ()
    alphabetical_formula: str
    classification: list[str]
    compound_class: list[str]
    id: str
    url: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.SpringerMaterial",
        {"alphabetical_formula": Q("alphabetical_formula", "str", description="The alphabetical formula of the material according to Springer Materials Database"),
        "classification": Q("classification", "str", shape=('N',), description="Contains the classification name of the current material according to Springer Materials"),
        "compound_class": Q("compound_class", "str", shape=('N',), description="Name of a class of the current compound, as defined in by Springer Materials. This is a property of the chemical formula of the compound"),
        "id": Q("id", "str", description="Id of the classified material according to Springer Materials."),
        "url": Q("url", "str", description="Url to the source page in Springer Materials describing the current entry")},
        {},
        "Contains results of classification of materials with the same formula according to Springer Materials. These include material and compound classsification, formula, id, and references from the Springer Materials database.",
    )

SpringerMaterial._m_definition.cls = SpringerMaterial


class Symmetry(Section):
    """Section containing information about the symmetry properties of the atomic system."""

    __slots__ = ()
    bravais_lattice: str
    choice: str
    crystal_system: str
    hall_number: int
    hall_symbol: str
    international_short_symbol: str
    origin_shift: list[float]
    point_group: str
    space_group_number: int
    symmetry_method: str
    transformation_matrix: list[float]
    system_original: SectionList
    system_primitive: SectionList
    system_std: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.Symmetry",
        {"bravais_lattice": Q("bravais_lattice", "str", description="Identifier for the Bravais lattice in Pearson notation. The first lowercase letter identifies the crystal family and can be one of the following: a (triclinic), b (monoclinic), o (orthorhombic), t (tetragonal), h (hexagonal) or c…"),
        "choice": Q("choice", "str", description="String that specifies the centering, origin and basis vector settings of the 3D space group that defines the symmetry group of the simulated physical system (see section system). Values are as defined by spglib."),
        "crystal_system": Q("crystal_system", "str", description="Name of the crystal system. Can be one of the following: triclinic, monoclinic, orthorhombic, tetragonal, trigonal, hexagonal or cubic."),
        "hall_number": Q("hall_number", "int", description="The Hall number for this system."),
        "hall_symbol": Q("hall_symbol", "str", description="The Hall symbol for this system."),
        "international_short_symbol": Q("international_short_symbol", "str", description="Specifies the International Union of Crystallography (IUC) short symbol of the 3D space group of this system"),
        "origin_shift": Q("origin_shift", "float", shape=(3,), description="Vector $\\mathbf{p}$ from the origin of the standardized system to the origin of the original system. Together with the matrix $\\mathbf{P}$, found in space_group_3D_transformation_matrix, the transformation between the standardized…"),
        "point_group": Q("point_group", "str", description="Symbol of the crystallographic point group in the Hermann-Mauguin notation."),
        "space_group_number": Q("space_group_number", "int", description="Specifies the International Union of Crystallography (IUC) number of the 3D space group of this system."),
        "symmetry_method": Q("symmetry_method", "str", description="Identifies the source of the symmetry information contained within this section. If equal to 'spg_normalized' the information comes from a normalization step."),
        "transformation_matrix": Q("transformation_matrix", "float", shape=(3, 3), description="Matrix $\\mathbf{P}$ that is used to transform the standardized coordinates to the original coordinates. Together with the vector $\\mathbf{p}$, found in space_group_3D_origin_shift, the transformation between the standardized coordinates…")},
        {"system_original": S("system_original", "nomad.datamodel.metainfo.simulation.system.Atoms", True),
        "system_primitive": S("system_primitive", "nomad.datamodel.metainfo.simulation.system.Atoms", True),
        "system_std": S("system_std", "nomad.datamodel.metainfo.simulation.system.Atoms", True)},
        "Section containing information about the symmetry properties of the atomic system.",
    )

Symmetry._m_definition.cls = Symmetry


class System(_data.ArchiveSection):
    """Contains parameters describing a system of atomic configuration. These inclue the compound name, atomic positions, lattice vectors, contraints on the atoms, etc."""

    __slots__ = ()
    chemical_composition: str
    chemical_composition_anonymous: str
    chemical_composition_hill: str
    chemical_composition_reduced: str
    configuration_raw_gid: str
    is_representative: bool
    n_references: int
    name: str
    sub_system_ref: ArchiveReference
    systems_ref: list[ArchiveReference]
    type: str
    atoms: Atoms
    atoms_group: SectionList
    constraint: SectionList
    descriptors: Descriptors
    prototype: SectionList
    springer_material: SectionList
    symmetry: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.system.System",
        {"chemical_composition": Q("chemical_composition", "str", description="The full chemical composition of the system, based on atom species."),
        "chemical_composition_anonymous": Q("chemical_composition_anonymous", "str", description="The chemical composition without explicit element names of the system, based on atom species."),
        "chemical_composition_hill": Q("chemical_composition_hill", "str", description="The chemical composition in the hill convention of the system, based on atom species."),
        "chemical_composition_reduced": Q("chemical_composition_reduced", "str", description="The chemical composition as reduced formula of the system, based on atom species."),
        "configuration_raw_gid": Q("configuration_raw_gid", "str", description="checksum of the configuration_core, i.e. the geometry of the system. The values are not normalized in any way so equivalent configurations might have different values"),
        "is_representative": Q("is_representative", "bool", description="Most systems in a run are only minor variations of each other. Systems marked representative where chosen to be representative for all systems in the run."),
        "n_references": Q("n_references", "int", description="Number of references to the current section system."),
        "name": Q("name", "str", description="Specifies the name of the system. This information is provided by the user in some codes and is stored here for debugging or visualization purposes."),
        "sub_system_ref": Q("sub_system_ref", "reference", description="Links the current section system to a sub system."),
        "systems_ref": Q("systems_ref", "reference", shape=('n_references',), description="Links the current section system to other section systems. Such a link is necessary for example between the supercell and the reference unit cell in a phonon calculation. The relationship should be described by kind and the referred…"),
        "type": Q("type", "str", description="Type of the system (atom, bulk, surface, etc.) which is determined by the normalizer.")},
        {"atoms": S("atoms", "nomad.datamodel.metainfo.simulation.system.Atoms", False),
        "atoms_group": S("atoms_group", "nomad.datamodel.metainfo.simulation.system.AtomsGroup", True),
        "constraint": S("constraint", "nomad.datamodel.metainfo.simulation.system.Constraint", True),
        "descriptors": S("descriptors", "nomad.datamodel.metainfo.simulation.system.Descriptors", False),
        "prototype": S("prototype", "nomad.datamodel.metainfo.simulation.system.Prototype", True),
        "springer_material": S("springer_material", "nomad.datamodel.metainfo.simulation.system.SpringerMaterial", True),
        "symmetry": S("symmetry", "nomad.datamodel.metainfo.simulation.system.Symmetry", True)},
        "Contains parameters describing a system of atomic configuration. These inclue the compound name, atomic positions, lattice vectors, contraints on the atoms, etc.",
    )

System._m_definition.cls = System


class BarostatParameters_(Section):
    """Section containing the parameters pertaining to the barostat for a molecular dynamics run."""

    __slots__ = ()
    barostat_type: str
    compressibility: Quantity
    coupling_constant: Quantity
    coupling_type: str
    pressure_profile: str
    pressure_update_delta: float
    pressure_update_factor: float
    pressure_update_frequency: int
    reference_pressure: Quantity
    reference_pressure_end: Quantity
    reference_pressure_start: Quantity
    step_end: int
    step_start: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.BarostatParameters",
        {"barostat_type": Q("barostat_type", "enum", values=('berendsen', 'martyna_tuckerman_tobias_klein', 'nose_hoover', 'parrinello_rahman', 'stochastic_cell_rescaling'), description="The name of the barostat used for temperature control. If skipped or an empty string is used, it means no barostat was applied."),
        "compressibility": Q("compressibility", "float", unit="1 / pascal", shape=(3, 3), description="An estimate of the system's compressibility, used for box rescaling, stored in a 3x3 matrix indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. If None, it may…"),
        "coupling_constant": Q("coupling_constant", "float", unit="second", shape=(3, 3), description="The time constants for pressure coupling, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. 0 values along the off-diagonal indicate…"),
        "coupling_type": Q("coupling_type", "enum", values=('anisotropic', 'isotropic', 'semi_isotropic'), description="Describes the symmetry of pressure coupling. Specifics can be inferred from the `coupling constant`"),
        "pressure_profile": Q("pressure_profile", "enum", values=('constant', 'exponential', 'linear'), description="Type of pressure control procedure. Can be \"constant\" (no annealing), \"linear\", or \"exponential\". If linear, \"pressure_update_delta\" specifies the corresponding update parameter. If exponential, \"pressure_update_factor\" specifies the…"),
        "pressure_update_delta": Q("pressure_update_delta", "float", description="Amount to be added (subtracted if negative) to the current reference_pressure at a frequency of pressure_update_frequency when pressure_profile is \"linear\". The pressure temperature is then replaced by this new value until the next update."),
        "pressure_update_factor": Q("pressure_update_factor", "float", description="Factor to be multiplied to the current reference_pressure at a frequency of pressure_update_frequency when pressure_profile is exponential. The reference pressure is then replaced by this new value until the next update."),
        "pressure_update_frequency": Q("pressure_update_frequency", "int", description="Number of simulation steps between changing the target pressure."),
        "reference_pressure": Q("reference_pressure", "float", unit="pascal", shape=(3, 3), description="The target pressure for the simulation, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. Typically used when pressure_profile is \"constant\"."),
        "reference_pressure_end": Q("reference_pressure_end", "float", unit="pascal", shape=(3, 3), description="The final target pressure for the simulation, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. Typically used when pressure_profile is…"),
        "reference_pressure_start": Q("reference_pressure_start", "float", unit="pascal", shape=(3, 3), description="The initial target pressure for the simulation, stored in a 3x3 matrix, indicating the values for individual directions along the diagonal, and coupling between directions on the off-diagonal. Typically used when pressure_profile is…"),
        "step_end": Q("step_end", "int", description="Trajectory step number where this barostating ends."),
        "step_start": Q("step_start", "int", description="Trajectory step where this barostating starts.")},
        {},
        "Section containing the parameters pertaining to the barostat for a molecular dynamics run.",
    )

BarostatParameters_._m_definition.cls = BarostatParameters_


class SimulationWorkflow(_workflow.Workflow):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflow``."""

    __slots__ = ()
    method: SimulationWorkflowMethod
    results: SimulationWorkflowResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflow",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowResults", False)},
        "",
    )

SimulationWorkflow._m_definition.cls = SimulationWorkflow


class ChemicalReaction(SimulationWorkflow):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ChemicalReaction``."""

    __slots__ = ()
    method: ChemicalReactionMethod
    results: ChemicalReactionResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ChemicalReaction",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionResults", False)},
        "",
    )

ChemicalReaction._m_definition.cls = ChemicalReaction


class SimulationWorkflowMethod(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowMethod",
        {},
        {},
        "",
    )

SimulationWorkflowMethod._m_definition.cls = SimulationWorkflowMethod


class ChemicalReactionMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionMethod``."""

    __slots__ = ()
    reaction_type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionMethod",
        {"reaction_type": Q("reaction_type", "enum", values=('surface_adsorption',), description="The type of the chemical reaction.")},
        {},
        "",
    )

ChemicalReactionMethod._m_definition.cls = ChemicalReactionMethod


class ChemicalReactionResults(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionResults``."""

    __slots__ = ()
    activation_energy: Quantity
    reaction_energy: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ChemicalReactionResults",
        {"activation_energy": Q("activation_energy", "float", unit="joule", description="Calculated value of the activation energy, E_activation = E_transitions - E_reactants"),
        "reaction_energy": Q("reaction_energy", "float", unit="joule", description="Calculated value of the reaction energy, E_reaction= E_products - E_reactants")},
        {},
        "",
    )

ChemicalReactionResults._m_definition.cls = ChemicalReactionResults


class Property(_data.ArchiveSection):
    """Generic parent section for all property types."""

    __slots__ = ()
    error_type: str
    label: str
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Property",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "label": Q("label", "str", description="Name or description of the property."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level.")},
        {},
        "Generic parent section for all property types.",
    )

Property._m_definition.cls = Property


class CorrelationFunction_(Property):
    """Generic section containing information about a calculation of any time correlation function from a trajectory."""

    __slots__ = ()
    direction: str
    correlation_function_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.CorrelationFunction",
        {"direction": Q("direction", "enum", values=('x', 'xy', 'xyz', 'xz', 'y', 'yz', 'z'), description="Describes the direction in which the correlation function was calculated.")},
        {"correlation_function_values": S("correlation_function_values", "nomad.datamodel.metainfo.simulation.workflow.CorrelationFunctionValues", True)},
        "Generic section containing information about a calculation of any time correlation function from a trajectory.",
    )

CorrelationFunction_._m_definition.cls = CorrelationFunction_


class PropertyValues(Section):
    """Generic parent section for information regarding the values of a property."""

    __slots__ = ()
    errors: list[float]
    label: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PropertyValues",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the property."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property.")},
        {},
        "Generic parent section for information regarding the values of a property.",
    )

PropertyValues._m_definition.cls = PropertyValues


class CorrelationFunctionValues_(PropertyValues):
    """Generic section containing information regarding the values of a correlation function."""

    __slots__ = ()
    n_times: int
    times: Quantity
    value_magnitude: list[float]
    value_unit: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.CorrelationFunctionValues",
        {"n_times": Q("n_times", "int", description="Number of times windows for the calculation of the correlation function."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the correlation function."),
        "value_magnitude": Q("value_magnitude", "float", shape=('n_times',), description="Values of the property."),
        "value_unit": Q("value_unit", "str", description="Unit of the property, using UnitRegistry() notation.")},
        {},
        "Generic section containing information regarding the values of a correlation function.",
    )

CorrelationFunctionValues_._m_definition.cls = CorrelationFunctionValues_


class SerialSimulation(SimulationWorkflow):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SerialSimulation``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SerialSimulation",
        {},
        {},
        "",
    )

SerialSimulation._m_definition.cls = SerialSimulation


class DMFT_(SerialSimulation):
    """The DMFT workflow is generated in an extra EntryArchive IF both the TB SinglePoint and the DMFT SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: DMFTMethod
    results: DMFTResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.DMFT",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.DMFTMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.DMFTResults", False)},
        "The DMFT workflow is generated in an extra EntryArchive IF both the TB SinglePoint and the DMFT SinglePoint EntryArchives are present in the upload.",
    )

DMFT_._m_definition.cls = DMFT_


class DMFTMethod(SimulationWorkflowMethod):
    """Groups DFT, TB and DMFT input methodologies: starting XC functional, electrons representation (basis set), TB method reference, DMFT method reference."""

    __slots__ = ()
    dmft_method_ref: ArchiveReference
    electrons_representation: ArchiveReference
    starting_point: ArchiveReference
    tb_method_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.DMFTMethod",
        {"dmft_method_ref": Q("dmft_method_ref", "reference", description="DMFT methodology reference."),
        "electrons_representation": Q("electrons_representation", "reference", description="Basis set used."),
        "starting_point": Q("starting_point", "reference", description="Starting point (XC functional or HF) used."),
        "tb_method_ref": Q("tb_method_ref", "reference", description="TB methodology reference.")},
        {},
        "Groups DFT, TB and DMFT input methodologies: starting XC functional, electrons representation (basis set), TB method reference, DMFT method reference.",
    )

DMFTMethod._m_definition.cls = DMFTMethod


class SimulationWorkflowResults(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowResults``."""

    __slots__ = ()
    calculation_result_ref: ArchiveReference
    calculations_ref: list[ArchiveReference]
    n_calculations: int
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SimulationWorkflowResults",
        {"calculation_result_ref": Q("calculation_result_ref", "reference", description="Reference to calculation result. In the case of serial workflows, this corresponds to the final step in the simulation. For the parallel case, it refers to the reference calculation."),
        "calculations_ref": Q("calculations_ref", "reference", shape=('n_calculations',), description="List of references to each calculation section in the simulation."),
        "n_calculations": Q("n_calculations", "int", description="Number of calculations in workflow.")},
        {},
        "",
    )

SimulationWorkflowResults._m_definition.cls = SimulationWorkflowResults


class DMFTResults(SimulationWorkflowResults):
    """Groups DFT, TB and DMFT outputs: band gaps (all), DOS (DFT, TB), band structures (DFT, TB), Greens functions (DMFT). The ResultsNormalizer takes care of adding a label 'DFT', 'PROJECTION, or 'DMFT' in the method…"""

    __slots__ = ()
    band_gap_dft: list[ArchiveReference]
    band_gap_dmft: list[ArchiveReference]
    band_gap_tb: list[ArchiveReference]
    band_structure_dft: list[ArchiveReference]
    band_structure_tb: list[ArchiveReference]
    dos_dft: list[ArchiveReference]
    dos_tb: list[ArchiveReference]
    greens_functions_dmft: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.DMFTResults",
        {"band_gap_dft": Q("band_gap_dft", "reference", shape=('*',), description="DFT band gap."),
        "band_gap_dmft": Q("band_gap_dmft", "reference", shape=('*',), description="DMFT band gap."),
        "band_gap_tb": Q("band_gap_tb", "reference", shape=('*',), description="TB band gap."),
        "band_structure_dft": Q("band_structure_dft", "reference", shape=('*',), description="Ref to the DFT band structure."),
        "band_structure_tb": Q("band_structure_tb", "reference", shape=('*',), description="Ref to the TB band structure."),
        "dos_dft": Q("dos_dft", "reference", shape=('*',), description="Ref to the DFT density of states."),
        "dos_tb": Q("dos_tb", "reference", shape=('*',), description="Ref to the TB density of states."),
        "greens_functions_dmft": Q("greens_functions_dmft", "reference", shape=('*',), description="Ref to the DMFT Greens functions.")},
        {},
        "Groups DFT, TB and DMFT outputs: band gaps (all), DOS (DFT, TB), band structures (DFT, TB), Greens functions (DMFT). The ResultsNormalizer takes care of adding a label 'DFT', 'PROJECTION, or 'DMFT' in the method…",
    )

DMFTResults._m_definition.cls = DMFTResults


class Decomposition_(Section):
    """Section containing information about the system to which an unstable compound will decompose to."""

    __slots__ = ()
    formula: str
    fraction: float
    system_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Decomposition",
        {"formula": Q("formula", "str", description="Chemical formula of the resulting system."),
        "fraction": Q("fraction", "float", description="Amount of the resulting system."),
        "system_ref": Q("system_ref", "reference", description="Reference to the resulting system.")},
        {},
        "Section containing information about the system to which an unstable compound will decompose to.",
    )

Decomposition_._m_definition.cls = Decomposition_


class DiffusionConstantValues_(PropertyValues):
    """Section containing information regarding the diffusion constants."""

    __slots__ = ()
    error_type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.DiffusionConstantValues",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "value": Q("value", "float", unit="meter ** 2 / second", description="Values of the diffusion constants.")},
        {},
        "Section containing information regarding the diffusion constants.",
    )

DiffusionConstantValues_._m_definition.cls = DiffusionConstantValues_


class EOSFit_(Section):
    """Section containing results of an equation of state fit."""

    __slots__ = ()
    bulk_modulus: Quantity
    bulk_modulus_derivative: float
    equilibrium_energy: Quantity
    equilibrium_volume: Quantity
    fitted_energies: Quantity
    function_name: str
    rms_error: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EOSFit",
        {"bulk_modulus": Q("bulk_modulus", "float", unit="pascal", description="Calculated value of the bulk modulus by fitting the volume-energy data."),
        "bulk_modulus_derivative": Q("bulk_modulus_derivative", "float", description="Calculated value of the pressure derivative of the bulk modulus."),
        "equilibrium_energy": Q("equilibrium_energy", "float", unit="joule", description="Calculated value of the equilibrium energy by fitting the volume-energy data."),
        "equilibrium_volume": Q("equilibrium_volume", "float", unit="meter ** 3", description="Calculated value of the equilibrium volume by fitting the volume-energy data."),
        "fitted_energies": Q("fitted_energies", "float", unit="joule", shape=('n_points',), description="Array of the fitted energies corresponding to each volume."),
        "function_name": Q("function_name", "str", description="Specifies the function used to perform the fitting of the volume-energy data. Value can be one of birch_euler, birch_lagrange, birch_murnaghan, mie_gruneisen, murnaghan, pack_evans_james, poirier_tarantola, tait, vinet."),
        "rms_error": Q("rms_error", "float", description="Root-mean squared value of the error in the fitting.")},
        {},
        "Section containing results of an equation of state fit.",
    )

EOSFit_._m_definition.cls = EOSFit_


class ParallelSimulation(SimulationWorkflow):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ParallelSimulation``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ParallelSimulation",
        {},
        {},
        "",
    )

ParallelSimulation._m_definition.cls = ParallelSimulation


class Elastic_(ParallelSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.Elastic``."""

    __slots__ = ()
    method: ElasticMethod
    results: ElasticResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Elastic",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.ElasticMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.ElasticResults", False)},
        "",
    )

Elastic_._m_definition.cls = Elastic_


class ElasticMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ElasticMethod``."""

    __slots__ = ()
    calculation_method: str
    elastic_constants_order: int
    energy_stress_calculator: str
    fitting_error_maximum: float
    strain_maximum: float
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ElasticMethod",
        {"calculation_method": Q("calculation_method", "str", description="Method used to calculate elastic constants, can either be energy or stress."),
        "elastic_constants_order": Q("elastic_constants_order", "int", description="Order of the calculated elastic constants."),
        "energy_stress_calculator": Q("energy_stress_calculator", "str", description="Name of program used to calculate energy or stress."),
        "fitting_error_maximum": Q("fitting_error_maximum", "float", description="Maximum error in polynomial fit."),
        "strain_maximum": Q("strain_maximum", "float", description="Maximum strain applied to crystal.")},
        {},
        "",
    )

ElasticMethod._m_definition.cls = ElasticMethod


class ThermodynamicsResults(SimulationWorkflowResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsResults``."""

    __slots__ = ()
    enthalpy: Quantity
    entropy: Quantity
    gibbs_free_energy: Quantity
    heat_capacity_c_p: Quantity
    heat_capacity_c_v: Quantity
    heat_capacity_c_v_specific: Quantity
    helmholtz_free_energy: Quantity
    internal_energy: Quantity
    n_values: int
    pressure: Quantity
    temperature: Quantity
    vibrational_entropy: Quantity
    vibrational_free_energy: Quantity
    vibrational_free_energy_at_constant_volume: Quantity
    vibrational_free_energy_at_constant_volume_specific: Quantity
    vibrational_internal_energy: Quantity
    stability: Stability_
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsResults",
        {"enthalpy": Q("enthalpy", "float", unit="joule", shape=('n_values',), description="Calculated value of enthalpy."),
        "entropy": Q("entropy", "float", unit="joule / kelvin", shape=('n_values',), description="Calculated value of the entropy."),
        "gibbs_free_energy": Q("gibbs_free_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the Gibbs free energy, G."),
        "heat_capacity_c_p": Q("heat_capacity_c_p", "float", unit="joule / kelvin", shape=('n_values',), description="Heat capacity per cell unit at constant pressure."),
        "heat_capacity_c_v": Q("heat_capacity_c_v", "float", unit="joule / kelvin", shape=('n_values',), description="Heat capacity per cell unit at constant volume."),
        "heat_capacity_c_v_specific": Q("heat_capacity_c_v_specific", "float", unit="joule / kelvin / kilogram", shape=('n_values',), description="Specific heat capacity at constant volume."),
        "helmholtz_free_energy": Q("helmholtz_free_energy", "float", unit="joule", shape=('n_values',), description="Helmholtz free energy per unit cell at constant volume."),
        "internal_energy": Q("internal_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the internal energy, U."),
        "n_values": Q("n_values", "int", description="Number of thermodynamics property evaluations."),
        "pressure": Q("pressure", "float", unit="pascal", shape=('n_values',), description="Array containing the values of the pressure (one third of the trace of the stress tensor) corresponding to each property evaluation."),
        "temperature": Q("temperature", "float", unit="kelvin", shape=('n_values',), description="Specifies the temperatures at which properties such as the Helmholtz free energy are calculated."),
        "vibrational_entropy": Q("vibrational_entropy", "float", unit="joule / kelvin", shape=('n_values',), description="Calculated value of the vibrational entropy, S."),
        "vibrational_free_energy": Q("vibrational_free_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the vibrational free energy, F_vib."),
        "vibrational_free_energy_at_constant_volume": Q("vibrational_free_energy_at_constant_volume", "float", unit="joule", shape=('n_values',), description="Holds the vibrational free energy per cell unit at constant volume."),
        "vibrational_free_energy_at_constant_volume_specific": Q("vibrational_free_energy_at_constant_volume_specific", "float", unit="joule / kilogram", shape=('n_values',), description="Stores the specific vibrational free energy at constant volume."),
        "vibrational_internal_energy": Q("vibrational_internal_energy", "float", unit="joule", shape=('n_values',), description="Calculated value of the vibrational internal energy, U_vib.")},
        {"stability": S("stability", "nomad.datamodel.metainfo.simulation.workflow.Stability", False)},
        "",
    )

ThermodynamicsResults._m_definition.cls = ThermodynamicsResults


class ElasticResults(ThermodynamicsResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ElasticResults``."""

    __slots__ = ()
    bulk_modulus_hill: Quantity
    bulk_modulus_reuss: Quantity
    bulk_modulus_voigt: Quantity
    compliance_matrix_second_order: Quantity
    debye_temperature: Quantity
    deformation_types: list[str]
    eigenvalues_elastic: Quantity
    elastic_anisotropy: float
    elastic_constants_gradient_matrix_second_order: Quantity
    elastic_constants_matrix_second_order: Quantity
    elastic_constants_matrix_third_order: Quantity
    elastic_constants_notation_matrix_second_order: list[str]
    is_mechanically_stable: bool
    n_deformations: int
    n_strains: int
    poisson_ratio_hill: float
    poisson_ratio_reuss: float
    poisson_ratio_voigt: float
    pugh_ratio_hill: float
    shear_modulus_hill: Quantity
    shear_modulus_reuss: Quantity
    shear_modulus_voigt: Quantity
    speed_sound_average: Quantity
    speed_sound_longitudinal: Quantity
    speed_sound_transverse: Quantity
    young_modulus_hill: Quantity
    young_modulus_reuss: Quantity
    young_modulus_voigt: Quantity
    strain_diagrams: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ElasticResults",
        {"bulk_modulus_hill": Q("bulk_modulus_hill", "float", unit="pascal", description="Hill bulk modulus"),
        "bulk_modulus_reuss": Q("bulk_modulus_reuss", "float", unit="pascal", description="Reuss bulk modulus"),
        "bulk_modulus_voigt": Q("bulk_modulus_voigt", "float", unit="pascal", description="Voigt bulk modulus"),
        "compliance_matrix_second_order": Q("compliance_matrix_second_order", "float", unit="1 / pascal", shape=(6, 6), description="Elastic compliance matrix in 1/GPa"),
        "debye_temperature": Q("debye_temperature", "float", unit="kelvin", description="Debye temperature"),
        "deformation_types": Q("deformation_types", "str", shape=('n_deformations', 6), description="deformation types"),
        "eigenvalues_elastic": Q("eigenvalues_elastic", "float", unit="pascal", shape=(6,), description="Eigenvalues of the stiffness matrix"),
        "elastic_anisotropy": Q("elastic_anisotropy", "float", description="Elastic anisotropy"),
        "elastic_constants_gradient_matrix_second_order": Q("elastic_constants_gradient_matrix_second_order", "float", unit="newton", shape=(18, 18), description="gradient of the 2nd order elastic constant (stiffness) matrix in newton"),
        "elastic_constants_matrix_second_order": Q("elastic_constants_matrix_second_order", "float", unit="pascal", shape=(6, 6), description="2nd order elastic constant (stiffness) matrix in pascals"),
        "elastic_constants_matrix_third_order": Q("elastic_constants_matrix_third_order", "float", unit="pascal", shape=(6, 6, 6), description="3rd order elastic constant (stiffness) matrix in pascals"),
        "elastic_constants_notation_matrix_second_order": Q("elastic_constants_notation_matrix_second_order", "str", shape=(6, 6), description="Symmetry of the second-order elastic constant matrix in Voigt notation"),
        "is_mechanically_stable": Q("is_mechanically_stable", "bool", description="Indicates if structure is mechanically stable from the calculated values of the elastic constants."),
        "n_deformations": Q("n_deformations", "int", description="Number of deformed structures used to calculate the elastic constants. This is determined by the symmetry of the crystal."),
        "n_strains": Q("n_strains", "int", description="number of equally spaced strains applied to each deformed structure, which are generated between the maximum negative strain and the maximum positive one."),
        "poisson_ratio_hill": Q("poisson_ratio_hill", "float", description="Hill Poisson ratio"),
        "poisson_ratio_reuss": Q("poisson_ratio_reuss", "float", description="Reuss Poisson ratio"),
        "poisson_ratio_voigt": Q("poisson_ratio_voigt", "float", description="Voigt Poisson ratio"),
        "pugh_ratio_hill": Q("pugh_ratio_hill", "float", description="Pugh ratio defined as the ratio between the shear modulus and bulk modulus"),
        "shear_modulus_hill": Q("shear_modulus_hill", "float", unit="pascal", description="Hill shear modulus"),
        "shear_modulus_reuss": Q("shear_modulus_reuss", "float", unit="pascal", description="Reuss shear modulus"),
        "shear_modulus_voigt": Q("shear_modulus_voigt", "float", unit="pascal", description="Voigt shear modulus"),
        "speed_sound_average": Q("speed_sound_average", "float", unit="meter / second", description="Average speed of sound"),
        "speed_sound_longitudinal": Q("speed_sound_longitudinal", "float", unit="meter / second", description="Speed of sound along the longitudinal direction"),
        "speed_sound_transverse": Q("speed_sound_transverse", "float", unit="meter / second", description="Speed of sound along the transverse direction"),
        "young_modulus_hill": Q("young_modulus_hill", "float", unit="pascal", description="Hill Young modulus"),
        "young_modulus_reuss": Q("young_modulus_reuss", "float", unit="pascal", description="Reuss Young modulus"),
        "young_modulus_voigt": Q("young_modulus_voigt", "float", unit="pascal", description="Voigt Young modulus")},
        {"strain_diagrams": S("strain_diagrams", "nomad.datamodel.metainfo.simulation.workflow.StrainDiagrams", True)},
        "",
    )

ElasticResults._m_definition.cls = ElasticResults


class EnsembleProperty_(Property):
    """Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average)."""

    __slots__ = ()
    n_smooth: int
    n_variables: int
    variables_name: list[str]
    ensemble_property_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EnsembleProperty",
        {"n_smooth": Q("n_smooth", "int", description="Number of bins over which the running average was computed for the observable `values'."),
        "n_variables": Q("n_variables", "int", description="Number of variables along which the property is determined."),
        "variables_name": Q("variables_name", "str", shape=('n_variables',), description="Name/description of the independent variables along which the observable is defined.")},
        {"ensemble_property_values": S("ensemble_property_values", "nomad.datamodel.metainfo.simulation.workflow.EnsemblePropertyValues", True)},
        "Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average).",
    )

EnsembleProperty_._m_definition.cls = EnsembleProperty_


class EnsemblePropertyValues_(PropertyValues):
    """Generic section containing information regarding the values of an ensemble property."""

    __slots__ = ()
    bins_magnitude: list[float]
    bins_unit: str
    frame_end: int
    frame_start: int
    n_bins: int
    value_magnitude: list[float]
    value_unit: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EnsemblePropertyValues",
        {"bins_magnitude": Q("bins_magnitude", "float", shape=('n_bins',), description="Values of the variable along which the property is calculated."),
        "bins_unit": Q("bins_unit", "str", description="Unit of the given bins, using UnitRegistry() notation."),
        "frame_end": Q("frame_end", "int", description="Trajectory frame number where the ensemble averaging ends."),
        "frame_start": Q("frame_start", "int", description="Trajectory frame number where the ensemble averaging starts."),
        "n_bins": Q("n_bins", "int", description="Number of bins."),
        "value_magnitude": Q("value_magnitude", "float", shape=('n_bins',), description="Values of the property."),
        "value_unit": Q("value_unit", "str", description="Unit of the property, using UnitRegistry() notation.")},
        {},
        "Generic section containing information regarding the values of an ensemble property.",
    )

EnsemblePropertyValues_._m_definition.cls = EnsemblePropertyValues_


class EquationOfState_(ParallelSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.EquationOfState``."""

    __slots__ = ()
    method: EquationOfStateMethod
    results: EquationOfStateResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EquationOfState",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.EquationOfStateMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.EquationOfStateResults", False)},
        "",
    )

EquationOfState_._m_definition.cls = EquationOfState_


class EquationOfStateMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.EquationOfStateMethod``."""

    __slots__ = ()
    energy_calculator: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EquationOfStateMethod",
        {"energy_calculator": Q("energy_calculator", "str", description="Name of program used to calculate energy.")},
        {},
        "",
    )

EquationOfStateMethod._m_definition.cls = EquationOfStateMethod


class EquationOfStateResults(SimulationWorkflowResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.EquationOfStateResults``."""

    __slots__ = ()
    energies: Quantity
    n_points: int
    volumes: Quantity
    eos_fit: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.EquationOfStateResults",
        {"energies": Q("energies", "float", unit="joule", shape=('n_points',), description="Array of energies corresponding to each volume."),
        "n_points": Q("n_points", "int", description="Number of volume-energy pairs in data."),
        "volumes": Q("volumes", "float", unit="meter ** 3", shape=('n_points',), description="Array of volumes per atom for which the energies are evaluated.")},
        {"eos_fit": S("eos_fit", "nomad.datamodel.metainfo.simulation.workflow.EOSFit", True)},
        "",
    )

EquationOfStateResults._m_definition.cls = EquationOfStateResults


class GW__(SerialSimulation):
    """The GW workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the GW SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: GWMethod
    results: GWResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GW",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.GWMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.GWResults", False)},
        "The GW workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the GW SinglePoint EntryArchives are present in the upload.",
    )

GW__._m_definition.cls = GW__


class GWMethod(SimulationWorkflowMethod):
    """Groups DFT and GW input methodologies: starting XC functional, electrons representation (basis set), GW method reference."""

    __slots__ = ()
    electrons_representation: ArchiveReference
    gw_method_ref: ArchiveReference
    starting_point: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GWMethod",
        {"electrons_representation": Q("electrons_representation", "reference", description="Reference to the basis set used."),
        "gw_method_ref": Q("gw_method_ref", "reference", description="Reference to the GW methodology."),
        "starting_point": Q("starting_point", "reference", description="Reference to the starting point (XC functional or HF) used.")},
        {},
        "Groups DFT and GW input methodologies: starting XC functional, electrons representation (basis set), GW method reference.",
    )

GWMethod._m_definition.cls = GWMethod


class GWResults(SimulationWorkflowResults):
    """Groups DFT and GW outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method `get_gw_workflow_properties`."""

    __slots__ = ()
    band_gap_dft: list[ArchiveReference]
    band_gap_gw: list[ArchiveReference]
    band_structure_dft: list[ArchiveReference]
    band_structure_gw: list[ArchiveReference]
    dos_dft: list[ArchiveReference]
    dos_gw: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GWResults",
        {"band_gap_dft": Q("band_gap_dft", "reference", shape=('*',), description="Reference to the DFT band gap."),
        "band_gap_gw": Q("band_gap_gw", "reference", shape=('*',), description="Reference to the GW band gap."),
        "band_structure_dft": Q("band_structure_dft", "reference", shape=('*',), description="Reference to the DFT band structure."),
        "band_structure_gw": Q("band_structure_gw", "reference", shape=('*',), description="Reference to the GW band structure."),
        "dos_dft": Q("dos_dft", "reference", shape=('*',), description="Reference to the DFT density of states."),
        "dos_gw": Q("dos_gw", "reference", shape=('*',), description="Reference to the GW density of states.")},
        {},
        "Groups DFT and GW outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method `get_gw_workflow_properties`.",
    )

GWResults._m_definition.cls = GWResults


class GeometryOptimization_(SerialSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.GeometryOptimization``."""

    __slots__ = ()
    method: GeometryOptimizationMethod
    results: GeometryOptimizationResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GeometryOptimization",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationResults", False)},
        "",
    )

GeometryOptimization_._m_definition.cls = GeometryOptimization_


class GeometryOptimizationMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationMethod``."""

    __slots__ = ()
    convergence_tolerance_displacement_maximum: Quantity
    convergence_tolerance_energy_difference: Quantity
    convergence_tolerance_force_maximum: Quantity
    convergence_tolerance_stress_maximum: Quantity
    method: str
    optimization_steps_maximum: int
    save_frequency: int
    type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationMethod",
        {"convergence_tolerance_displacement_maximum": Q("convergence_tolerance_displacement_maximum", "float", unit="meter", description="The input maximum displacement tolerance criterion."),
        "convergence_tolerance_energy_difference": Q("convergence_tolerance_energy_difference", "float", unit="joule", description="The input energy difference tolerance criterion."),
        "convergence_tolerance_force_maximum": Q("convergence_tolerance_force_maximum", "float", unit="newton", description="The input maximum net force tolerance criterion."),
        "convergence_tolerance_stress_maximum": Q("convergence_tolerance_stress_maximum", "float", unit="pascal", description="The input maximum stress tolerance criterion."),
        "method": Q("method", "str", description="The method used for geometry optimization. Some known possible values are: `\"steepest_descent\"`, `\"conjugant_gradient\"`, `\"low_memory_broyden_fletcher_goldfarb_shanno\"`."),
        "optimization_steps_maximum": Q("optimization_steps_maximum", "int", description="Maximum number of optimization steps."),
        "save_frequency": Q("save_frequency", "int", description="The number of optimization steps between saving the calculation."),
        "type": Q("type", "enum", values=('atomic', 'cell_shape', 'cell_volume', 'static'), description="The type of geometry optimization, which denotes what is being optimized.")},
        {},
        "",
    )

GeometryOptimizationMethod._m_definition.cls = GeometryOptimizationMethod


class GeometryOptimizationResults(SimulationWorkflowResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationResults``."""

    __slots__ = ()
    energies: Quantity
    final_displacement_maximum: Quantity
    final_energy_difference: Quantity
    final_force_maximum: Quantity
    is_converged_geometry: bool
    optimization_steps: int
    steps: list[int]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.GeometryOptimizationResults",
        {"energies": Q("energies", "float", unit="joule", shape=('optimization_steps',), description="List of energy_total values gathered from the single configuration calculations that are a part of the optimization trajectory."),
        "final_displacement_maximum": Q("final_displacement_maximum", "float", unit="meter", description="The maximum displacement in the last optimization step with respect to previous."),
        "final_energy_difference": Q("final_energy_difference", "float", unit="joule", description="The difference in the energy_total between the last two steps during optimization."),
        "final_force_maximum": Q("final_force_maximum", "float", unit="newton", description="The maximum net force in the last optimization step."),
        "is_converged_geometry": Q("is_converged_geometry", "bool", description="Indicates if the geometry convergence criteria were fulfilled."),
        "optimization_steps": Q("optimization_steps", "int", description="Number of saved optimization steps."),
        "steps": Q("steps", "int", shape=('optimization_steps',), description="The step index corresponding to each saved configuration.")},
        {},
        "",
    )

GeometryOptimizationResults._m_definition.cls = GeometryOptimizationResults


class MaxEnt(SerialSimulation):
    """The MaxEnt (Maximum Entropy) workflow is generated in an extra EntryArchive IF both the DMFT SinglePoint and the MaxEnt SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: MaxEntMethod
    results: MaxEntResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MaxEnt",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.MaxEntMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.MaxEntResults", False)},
        "The MaxEnt (Maximum Entropy) workflow is generated in an extra EntryArchive IF both the DMFT SinglePoint and the MaxEnt SinglePoint EntryArchives are present in the upload.",
    )

MaxEnt._m_definition.cls = MaxEnt


class MaxEntMethod(SimulationWorkflowMethod):
    """Groups DMFT and MaxEnt input methodologies: DMFT method references, MaxEnt method reference."""

    __slots__ = ()
    dmft_method_ref: ArchiveReference
    maxent_method_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MaxEntMethod",
        {"dmft_method_ref": Q("dmft_method_ref", "reference", description="DMFT methodology reference."),
        "maxent_method_ref": Q("maxent_method_ref", "reference", description="MaxEnt methodology reference.")},
        {},
        "Groups DMFT and MaxEnt input methodologies: DMFT method references, MaxEnt method reference.",
    )

MaxEntMethod._m_definition.cls = MaxEntMethod


class MaxEntResults(SimulationWorkflowResults):
    """Groups DMFT and MaxEnt outputs: greens functions (DMFT, MaxEnt), band gaps (MaxEnt), DOS (MaxEnt), band structures (MaxEnt). The ResultsNormalizer takes care of adding a label 'DMFT' or 'MaxEnt' in the method…"""

    __slots__ = ()
    band_gap_maxent: list[ArchiveReference]
    dos_maxent: list[ArchiveReference]
    greens_functions_dmft: list[ArchiveReference]
    greens_functions_maxent: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MaxEntResults",
        {"band_gap_maxent": Q("band_gap_maxent", "reference", shape=('*',), description="MaxEnt band gap."),
        "dos_maxent": Q("dos_maxent", "reference", shape=('*',), description="Ref to the MaxEnt density of states (also called spectral function)."),
        "greens_functions_dmft": Q("greens_functions_dmft", "reference", shape=('*',), description="Ref to the DMFT Greens functions."),
        "greens_functions_maxent": Q("greens_functions_maxent", "reference", shape=('*',), description="Ref to the MaxEnt Greens functions.")},
        {},
        "Groups DMFT and MaxEnt outputs: greens functions (DMFT, MaxEnt), band gaps (MaxEnt), DOS (MaxEnt), band structures (MaxEnt). The ResultsNormalizer takes care of adding a label 'DMFT' or 'MaxEnt' in the method…",
    )

MaxEntResults._m_definition.cls = MaxEntResults


class MeanSquaredDisplacement_(CorrelationFunction_):
    """Section containing information about a calculation of any mean squared displacements (msds)."""

    __slots__ = ()
    mean_squared_displacement_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MeanSquaredDisplacement",
        {},
        {"mean_squared_displacement_values": S("mean_squared_displacement_values", "nomad.datamodel.metainfo.simulation.workflow.MeanSquaredDisplacementValues", True)},
        "Section containing information about a calculation of any mean squared displacements (msds).",
    )

MeanSquaredDisplacement_._m_definition.cls = MeanSquaredDisplacement_


class MeanSquaredDisplacementValues_(CorrelationFunctionValues_):
    """Section containing information regarding the values of a mean squared displacements (msds)."""

    __slots__ = ()
    errors: list[float]
    times: Quantity
    value: Quantity
    diffusion_constant: DiffusionConstantValues_
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MeanSquaredDisplacementValues",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the msds."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the msds."),
        "value": Q("value", "float", unit="meter ** 2", shape=('n_times',), description="Mean squared displacement values.")},
        {"diffusion_constant": S("diffusion_constant", "nomad.datamodel.metainfo.simulation.workflow.DiffusionConstantValues", False)},
        "Section containing information regarding the values of a mean squared displacements (msds).",
    )

MeanSquaredDisplacementValues_._m_definition.cls = MeanSquaredDisplacementValues_


class MolecularDynamics_(SerialSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.MolecularDynamics``."""

    __slots__ = ()
    method: MolecularDynamicsMethod
    results: MolecularDynamicsResults_
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MolecularDynamics",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsResults", False)},
        "",
    )

MolecularDynamics_._m_definition.cls = MolecularDynamics_


class MolecularDynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsMethod``."""

    __slots__ = ()
    coordinate_save_frequency: int
    force_save_frequency: int
    integration_timestep: Quantity
    integrator_type: str
    n_steps: int
    thermodynamic_ensemble: str
    thermodynamics_save_frequency: int
    velocity_save_frequency: int
    barostat_parameters: SectionList
    thermostat_parameters: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsMethod",
        {"coordinate_save_frequency": Q("coordinate_save_frequency", "int", description="The number of timesteps between saving the coordinates."),
        "force_save_frequency": Q("force_save_frequency", "int", description="The number of timesteps between saving the forces."),
        "integration_timestep": Q("integration_timestep", "float", unit="second", description="The timestep at which the numerical integration is performed."),
        "integrator_type": Q("integrator_type", "enum", values=('brownian', 'conjugant_gradient', 'langevin_goga', 'langevin_leap_frog', 'langevin_schneider', 'leap_frog', 'rRESPA_multitimescale', 'velocity_verlet'), description="Name of the integrator."),
        "n_steps": Q("n_steps", "int", description="Number of timesteps performed."),
        "thermodynamic_ensemble": Q("thermodynamic_ensemble", "enum", values=('NPH', 'NPT', 'NVE', 'NVT'), description="The type of thermodynamic ensemble that was simulated."),
        "thermodynamics_save_frequency": Q("thermodynamics_save_frequency", "int", description="The number of timesteps between saving the thermodynamic quantities."),
        "velocity_save_frequency": Q("velocity_save_frequency", "int", description="The number of timesteps between saving the velocities.")},
        {"barostat_parameters": S("barostat_parameters", "nomad.datamodel.metainfo.simulation.workflow.BarostatParameters", True),
        "thermostat_parameters": S("thermostat_parameters", "nomad.datamodel.metainfo.simulation.workflow.ThermostatParameters", True)},
        "",
    )

MolecularDynamicsMethod._m_definition.cls = MolecularDynamicsMethod


class MolecularDynamicsResults_(ThermodynamicsResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsResults``."""

    __slots__ = ()
    finished_normally: bool
    n_steps: int
    trajectory: list[ArchiveReference]
    correlation_functions: SectionList
    ensemble_properties: SectionList
    mean_squared_displacements: SectionList
    radial_distribution_functions: SectionList
    radius_of_gyration: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.MolecularDynamicsResults",
        {"finished_normally": Q("finished_normally", "bool", description="Indicates if calculation terminated normally."),
        "n_steps": Q("n_steps", "int", description="Number of trajectory steps"),
        "trajectory": Q("trajectory", "reference", shape=('n_steps',), description="Reference to the system of each step in the trajectory.")},
        {"correlation_functions": S("correlation_functions", "nomad.datamodel.metainfo.simulation.workflow.CorrelationFunction", True),
        "ensemble_properties": S("ensemble_properties", "nomad.datamodel.metainfo.simulation.workflow.EnsembleProperty", True),
        "mean_squared_displacements": S("mean_squared_displacements", "nomad.datamodel.metainfo.simulation.workflow.MeanSquaredDisplacement", True),
        "radial_distribution_functions": S("radial_distribution_functions", "nomad.datamodel.metainfo.simulation.workflow.RadialDistributionFunction", True),
        "radius_of_gyration": S("radius_of_gyration", "nomad.datamodel.metainfo.simulation.workflow.RadiusOfGyration", True)},
        "",
    )

MolecularDynamicsResults_._m_definition.cls = MolecularDynamicsResults_


class Phonon_(ParallelSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.Phonon``."""

    __slots__ = ()
    method: PhononMethod
    results: PhononResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Phonon",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.PhononMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.PhononResults", False)},
        "",
    )

Phonon_._m_definition.cls = Phonon_


class PhononMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.PhononMethod``."""

    __slots__ = ()
    force_calculator: str
    mesh_density: Quantity
    random_displacements: bool
    with_grueneisen_parameters: bool
    with_non_analytic_correction: bool
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PhononMethod",
        {"force_calculator": Q("force_calculator", "str", description="Name of the program used to calculate the forces."),
        "mesh_density": Q("mesh_density", "float", unit="1 / meter ** 3", description="Density of the k-mesh for sampling."),
        "random_displacements": Q("random_displacements", "bool", description="Identifies if displacements are made randomly."),
        "with_grueneisen_parameters": Q("with_grueneisen_parameters", "bool", description="Identifies if Grueneisen parameters are calculated."),
        "with_non_analytic_correction": Q("with_non_analytic_correction", "bool", description="Identifies if non-analytical term corrections are applied to dynamical matrix.")},
        {},
        "",
    )

PhononMethod._m_definition.cls = PhononMethod


class PhononResults(ThermodynamicsResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.PhononResults``."""

    __slots__ = ()
    band_structure: list[ArchiveReference]
    displacements: Quantity
    dos: list[ArchiveReference]
    group_velocity: Quantity
    n_atoms: int
    n_bands: int
    n_displacements: int
    n_imaginary_frequencies: int
    n_qpoints: int
    qpoints: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PhononResults",
        {"band_structure": Q("band_structure", "reference", shape=('n_data',), description="Reference to the electronic band structure data."),
        "displacements": Q("displacements", "float", unit="meter", shape=('n_displacements', 'n_atoms', 3), description="Value of the displacements applied to each atom in the simulation cell."),
        "dos": Q("dos", "reference", shape=('n_data',), description="Reference to the electronic density of states data."),
        "group_velocity": Q("group_velocity", "float", unit="meter / second", shape=('n_qpoints', 'n_bands', 3), description="Calculated value of the group velocity at each qpoint."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the simulation cell."),
        "n_bands": Q("n_bands", "int", description="Number of phonon bands."),
        "n_displacements": Q("n_displacements", "int", description="Number of independent displacements."),
        "n_imaginary_frequencies": Q("n_imaginary_frequencies", "int", description="Number of modes with imaginary frequencies."),
        "n_qpoints": Q("n_qpoints", "int", description="Number of q points for which phonon properties are evaluated."),
        "qpoints": Q("qpoints", "float", shape=('n_qpoints', 3), description="Value of the qpoints.")},
        {},
        "",
    )

PhononResults._m_definition.cls = PhononResults


class PhotonPolarization(ParallelSimulation):
    """The PhotonPolarization workflow is generated in an extra EntryArchive FOR all polarization EntryArchives present in the upload. It groups them for a set of given method parameters."""

    __slots__ = ()
    method: PhotonPolarizationMethod
    results: PhotonPolarizationResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarization",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarizationMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarizationResults", False)},
        "The PhotonPolarization workflow is generated in an extra EntryArchive FOR all polarization EntryArchives present in the upload. It groups them for a set of given method parameters.",
    )

PhotonPolarization._m_definition.cls = PhotonPolarization


class PhotonPolarizationMethod(SimulationWorkflowMethod):
    """Defines the full macroscopic dielectric tensor methodology: BSE method reference."""

    __slots__ = ()
    bse_method_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarizationMethod",
        {"bse_method_ref": Q("bse_method_ref", "reference", description="BSE methodology reference.")},
        {},
        "Defines the full macroscopic dielectric tensor methodology: BSE method reference.",
    )

PhotonPolarizationMethod._m_definition.cls = PhotonPolarizationMethod


class PhotonPolarizationResults(SimulationWorkflowResults):
    """Groups all polarization outputs: spectrum."""

    __slots__ = ()
    n_polarizations: int
    spectrum_polarization: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarizationResults",
        {"n_polarizations": Q("n_polarizations", "int", description="Number of polarizations for the phonons used for the calculations."),
        "spectrum_polarization": Q("spectrum_polarization", "reference", shape=('n_polarizations',), description="Spectrum for a given polarization of the photon.")},
        {},
        "Groups all polarization outputs: spectrum.",
    )

PhotonPolarizationResults._m_definition.cls = PhotonPolarizationResults


class RadialDistributionFunction_(EnsembleProperty_):
    """Section containing information about the calculation of radial distribution functions (rdfs)."""

    __slots__ = ()
    radial_distribution_function_values: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.RadialDistributionFunction",
        {},
        {"radial_distribution_function_values": S("radial_distribution_function_values", "nomad.datamodel.metainfo.simulation.workflow.RadialDistributionFunctionValues", True)},
        "Section containing information about the calculation of radial distribution functions (rdfs).",
    )

RadialDistributionFunction_._m_definition.cls = RadialDistributionFunction_


class RadialDistributionFunctionValues_(EnsemblePropertyValues_):
    """Section containing information regarding the values of radial distribution functions (rdfs)."""

    __slots__ = ()
    bins: Quantity
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.RadialDistributionFunctionValues",
        {"bins": Q("bins", "float", unit="meter", shape=('n_bins',), description="Distances along which the rdf was calculated."),
        "value": Q("value", "float", shape=('n_bins',), description="Values of the property.")},
        {},
        "Section containing information regarding the values of radial distribution functions (rdfs).",
    )

RadialDistributionFunctionValues_._m_definition.cls = RadialDistributionFunctionValues_


class TrajectoryProperty_(Property):
    """Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory."""

    __slots__ = ()
    errors: list[float]
    frames: list[int]
    n_frames: int
    times: Quantity
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.TrajectoryProperty",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the property."),
        "frames": Q("frames", "int", shape=('n_frames',), description="Frames for which the observable is stored."),
        "n_frames": Q("n_frames", "int", description="Number of frames for which the observable is stored."),
        "times": Q("times", "float", unit="second", shape=('n_frames',), description="Times for which the observable is stored."),
        "value": Q("value", "float", shape=('n_frames',), description="Values of the property.")},
        {},
        "Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory.",
    )

TrajectoryProperty_._m_definition.cls = TrajectoryProperty_


class RadiusOfGyration_(TrajectoryProperty_):
    """Section containing information about the calculation of radius of gyration (Rg)."""

    __slots__ = ()
    atomsgroup_ref: list[ArchiveReference]
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.RadiusOfGyration",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the molecule for which Rg was calculated."),
        "value": Q("value", "float", unit="meter", shape=('n_frames',), description="Values of the property.")},
        {},
        "Section containing information about the calculation of radius of gyration (Rg).",
    )

RadiusOfGyration_._m_definition.cls = RadiusOfGyration_


class SinglePoint_(SimulationWorkflow):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SinglePoint``."""

    __slots__ = ()
    method: SinglePointMethod
    results: SinglePointResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SinglePoint",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.SinglePointMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.SinglePointResults", False)},
        "",
    )

SinglePoint_._m_definition.cls = SinglePoint_


class SinglePointMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SinglePointMethod``."""

    __slots__ = ()
    method: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SinglePointMethod",
        {"method": Q("method", "str", description="Calculation method used.")},
        {},
        "",
    )

SinglePointMethod._m_definition.cls = SinglePointMethod


class SinglePointResults(SimulationWorkflowResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.SinglePointResults``."""

    __slots__ = ()
    band_structure: list[ArchiveReference]
    density_charge: list[ArchiveReference]
    dos: list[ArchiveReference]
    eigenvalues: list[ArchiveReference]
    final_scf_energy_difference: Quantity
    is_converged: bool
    n_data: int
    n_scf_steps: int
    potential: list[ArchiveReference]
    spectra: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.SinglePointResults",
        {"band_structure": Q("band_structure", "reference", shape=('n_data',), description="Reference to the electronic band structure data."),
        "density_charge": Q("density_charge", "reference", shape=('n_data',), description="Reference to the charge density data."),
        "dos": Q("dos", "reference", shape=('n_data',), description="Reference to the electronic density of states data."),
        "eigenvalues": Q("eigenvalues", "reference", shape=('n_data',), description="Reference to the eigenvalues."),
        "final_scf_energy_difference": Q("final_scf_energy_difference", "float", unit="joule", description="The difference in the energy between the last two scf steps."),
        "is_converged": Q("is_converged", "bool", description="Indicates if the convergence criteria were fullfilled."),
        "n_data": Q("n_data", "int"),
        "n_scf_steps": Q("n_scf_steps", "int", description="Number of self-consistent steps in the calculation."),
        "potential": Q("potential", "reference", shape=('n_data',), description="Reference to the potential data."),
        "spectra": Q("spectra", "reference", shape=('n_data',), description="Reference to the spectral data.")},
        {},
        "",
    )

SinglePointResults._m_definition.cls = SinglePointResults


class Stability_(Section):
    """Section containing information regarding the stability of the system."""

    __slots__ = ()
    delta_formation_energy: Quantity
    formation_energy: Quantity
    is_stable: bool
    n_references: int
    systems_ref: list[ArchiveReference]
    decomposition: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Stability",
        {"delta_formation_energy": Q("delta_formation_energy", "float", unit="joule", description="Energy with respect to the convex hull."),
        "formation_energy": Q("formation_energy", "float", unit="joule", description="Calculated value of the formation energy of the compound."),
        "is_stable": Q("is_stable", "bool", description="Indicates if a compound is stable."),
        "n_references": Q("n_references", "int", description="Number of reference systems."),
        "systems_ref": Q("systems_ref", "reference", shape=('n_references',), description="References to the reference systems.")},
        {"decomposition": S("decomposition", "nomad.datamodel.metainfo.simulation.workflow.Decomposition", True)},
        "Section containing information regarding the stability of the system.",
    )

Stability_._m_definition.cls = Stability_


class StrainDiagrams_(Section):
    """Section containing the information regarding the elastic strains."""

    __slots__ = ()
    eta: list[float]
    n_deformations: int
    n_eta: int
    polynomial_fit_order: int
    stress_voigt_component: int
    type: str
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.StrainDiagrams",
        {"eta": Q("eta", "float", shape=('n_deformations', 'n_eta'), description="eta values used the strain diagrams"),
        "n_deformations": Q("n_deformations", "int", description="Number of deformations."),
        "n_eta": Q("n_eta", "int", description="Number of strain values used in the strain diagram"),
        "polynomial_fit_order": Q("polynomial_fit_order", "int", description="Order of the polynomial fit"),
        "stress_voigt_component": Q("stress_voigt_component", "int", description="Voigt component corresponding to the strain diagram"),
        "type": Q("type", "str", description="Kind of strain diagram. Possible values are: energy; cross-validation (cross- validation error); d2E (second derivative of the energy wrt the strain)"),
        "value": Q("value", "float", shape=('n_deformations', 'n_eta'), description="Values of the energy(units:J)/d2E(units:Pa)/cross-validation (depending on the value of strain_diagram_type)")},
        {},
        "Section containing the information regarding the elastic strains.",
    )

StrainDiagrams_._m_definition.cls = StrainDiagrams_


class TB_(SerialSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.TB``."""

    __slots__ = ()
    method: TBMethod
    results: TBResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.TB",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.TBMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.TBResults", False)},
        "",
    )

TB_._m_definition.cls = TB_


class TBMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.TBMethod``."""

    __slots__ = ()
    tb_method_ref: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.TBMethod",
        {"tb_method_ref": Q("tb_method_ref", "reference", description="Reference to the tight-Binding methodology.")},
        {},
        "",
    )

TBMethod._m_definition.cls = TBMethod


class TBResults(SimulationWorkflowResults):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.TBResults``."""

    __slots__ = ()
    band_gap_first_principles: list[ArchiveReference]
    band_gap_tb: list[ArchiveReference]
    band_structure_first_principles: list[ArchiveReference]
    band_structure_tb: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.TBResults",
        {"band_gap_first_principles": Q("band_gap_first_principles", "reference", shape=('*',), description="Reference to the First-principles band gap."),
        "band_gap_tb": Q("band_gap_tb", "reference", shape=('*',), description="Reference to the TB band gap."),
        "band_structure_first_principles": Q("band_structure_first_principles", "reference", shape=('*',), description="Reference to the first-principles band structure."),
        "band_structure_tb": Q("band_structure_tb", "reference", shape=('*',), description="Reference to the tight-Binding band structure.")},
        {},
        "",
    )

TBResults._m_definition.cls = TBResults


class Thermodynamics__(SerialSimulation):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.Thermodynamics``."""

    __slots__ = ()
    method: ThermodynamicsMethod
    results: ThermodynamicsResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.Thermodynamics",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsResults", False)},
        "",
    )

Thermodynamics__._m_definition.cls = Thermodynamics__


class ThermodynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ThermodynamicsMethod",
        {},
        {},
        "",
    )

ThermodynamicsMethod._m_definition.cls = ThermodynamicsMethod


class ThermostatParameters_(Section):
    """Section containing the parameters pertaining to the thermostat for a molecular dynamics run."""

    __slots__ = ()
    coupling_constant: Quantity
    effective_mass: Quantity
    reference_temperature: Quantity
    reference_temperature_end: Quantity
    reference_temperature_start: Quantity
    step_end: int
    step_start: int
    temperature_profile: str
    temperature_update_delta: float
    temperature_update_factor: float
    temperature_update_frequency: int
    thermostat_type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.ThermostatParameters",
        {"coupling_constant": Q("coupling_constant", "float", unit="second", description="The time constant for temperature coupling. Need to describe what this means for the various thermostat options..."),
        "effective_mass": Q("effective_mass", "float", unit="kilogram", description="The effective or fictitious mass of the temperature resevoir."),
        "reference_temperature": Q("reference_temperature", "float", unit="kelvin", description="The target temperature for the simulation. Typically used when temperature_profile is \"constant\"."),
        "reference_temperature_end": Q("reference_temperature_end", "float", unit="kelvin", description="The final target temperature for the simulation. Typically used when temperature_profile is \"linear\" or \"exponential\"."),
        "reference_temperature_start": Q("reference_temperature_start", "float", unit="kelvin", description="The initial target temperature for the simulation. Typically used when temperature_profile is \"linear\" or \"exponential\"."),
        "step_end": Q("step_end", "int", description="Trajectory step number where this thermostating ends."),
        "step_start": Q("step_start", "int", description="Trajectory step where this thermostating starts."),
        "temperature_profile": Q("temperature_profile", "enum", values=('constant', 'exponential', 'linear'), description="Type of temperature control (i.e., annealing) procedure. Can be \"constant\" (no annealing), \"linear\", or \"exponential\". If linear, \"temperature_update_delta\" specifies the corresponding update parameter. If exponential,…"),
        "temperature_update_delta": Q("temperature_update_delta", "float", description="Amount to be added (subtracted if negative) to the current reference_temperature at a frequency of temperature_update_frequency when temperature_profile is \"linear\". The reference temperature is then replaced by this new value until the…"),
        "temperature_update_factor": Q("temperature_update_factor", "float", description="Factor to be multiplied to the current reference_temperature at a frequency of temperature_update_frequency when temperature_profile is exponential. The reference temperature is then replaced by this new value until the next update."),
        "temperature_update_frequency": Q("temperature_update_frequency", "int", description="Number of simulation steps between changing the target temperature."),
        "thermostat_type": Q("thermostat_type", "enum", values=('andersen', 'berendsen', 'brownian', 'langevin_goga', 'langevin_leap_frog', 'langevin_schneider', 'nose_hoover', 'velocity_rescaling', 'velocity_rescaling_langevin', 'velocity_rescaling_woodcock'), description="The name of the thermostat used for temperature control. If skipped or an empty string is used, it means no thermostat was applied.")},
        {},
        "Section containing the parameters pertaining to the thermostat for a molecular dynamics run.",
    )

ThermostatParameters_._m_definition.cls = ThermostatParameters_


class XS(SerialSimulation):
    """The XS workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the PhotonPolarization EntryArchives are present in the upload."""

    __slots__ = ()
    method: XSMethod
    results: XSResults
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.XS",
        {},
        {"method": S("method", "nomad.datamodel.metainfo.simulation.workflow.XSMethod", False),
        "results": S("results", "nomad.datamodel.metainfo.simulation.workflow.XSResults", False)},
        "The XS workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the PhotonPolarization EntryArchives are present in the upload.",
    )

XS._m_definition.cls = XS


class XSMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad.datamodel.metainfo.simulation.workflow.XSMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.XSMethod",
        {},
        {},
        "",
    )

XSMethod._m_definition.cls = XSMethod


class XSResults(SimulationWorkflowResults):
    """Groups DFT, GW and PhotonPolarization outputs: band gaps (DFT, GW), DOS (DFT, GW), band structures (DFT, GW), spectra (PhotonPolarization). The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method…"""

    __slots__ = ()
    band_gap_dft: list[ArchiveReference]
    band_gap_gw: list[ArchiveReference]
    band_structure_dft: list[ArchiveReference]
    band_structure_gw: list[ArchiveReference]
    dos_dft: list[ArchiveReference]
    dos_gw: list[ArchiveReference]
    spectra: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.simulation.workflow.XSResults",
        {"band_gap_dft": Q("band_gap_dft", "reference", shape=('*',), description="Reference to the DFT band gap."),
        "band_gap_gw": Q("band_gap_gw", "reference", shape=('*',), description="Reference to the GW band gap."),
        "band_structure_dft": Q("band_structure_dft", "reference", shape=('*',), description="Reference to the DFT density of states."),
        "band_structure_gw": Q("band_structure_gw", "reference", shape=('*',), description="Reference to the GW density of states."),
        "dos_dft": Q("dos_dft", "reference", shape=('*',), description="Reference to the DFT band structure."),
        "dos_gw": Q("dos_gw", "reference", shape=('*',), description="Reference to the GW band structure.")},
        {"spectra": S("spectra", "nomad.datamodel.metainfo.simulation.workflow.PhotonPolarizationResults", True)},
        "Groups DFT, GW and PhotonPolarization outputs: band gaps (DFT, GW), DOS (DFT, GW), band structures (DFT, GW), spectra (PhotonPolarization). The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method…",
    )

XSResults._m_definition.cls = XSResults
