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


class Atomic(Section):
    """Generic section containing the values and information reqarding an atomic quantity such as charges, forces, multipoles."""

    __slots__ = ()
    kind: str
    n_atoms: int
    n_orbitals: int
    n_spin_channels: int
    _m_definition = D(
        "runschema.calculation.Atomic",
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
        "runschema.calculation.AtomicGroup",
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
        "runschema.calculation.AtomicGroupValues",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the molecule for which Rg was calculated."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property.")},
        {},
        "Generic section containing information regarding the values of a trajectory property.",
    )

AtomicGroupValues._m_definition.cls = AtomicGroupValues


class AtomicValues(_data.ArchiveSection):
    """Generic section containing information regarding the values of an atomic quantity."""

    __slots__ = ()
    atom_index: int
    atom_label: str
    lm: list[int]
    m_kind: str
    orbital: str
    spin: int
    _m_definition = D(
        "runschema.calculation.AtomicValues",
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
        "runschema.calculation.BandEnergies",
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
        {"band_gap": S("band_gap", "runschema.calculation.BandGapDeprecated", True)},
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
        "runschema.calculation.BandGapDeprecated",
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
        "runschema.calculation.BandGap",
        {},
        {"provenance": S("provenance", "runschema.calculation.ElectronicStructureProvenance", False)},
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
        "runschema.calculation.BandStructure",
        {"energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "path_standard": Q("path_standard", "str", description="String to specify the standard used for the kpoints path within bravais lattice."),
        "reciprocal_cell": Q("reciprocal_cell", "float", unit="1 / meter", shape=(3, 3), description="The reciprocal cell within which the band structure is calculated.")},
        {"band_gap": S("band_gap", "runschema.calculation.BandGapDeprecated", True),
        "segment": S("segment", "runschema.calculation.BandEnergies", True)},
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
    electric_field_gradient: SectionList
    energy: Energy
    forces: Forces
    greens_functions: SectionList
    hopping_matrix: SectionList
    magnetic_shielding: SectionList
    magnetic_susceptibility: SectionList
    multipoles: SectionList
    potential: SectionList
    radius_of_gyration: SectionList
    spectra: SectionList
    spin_spin_coupling: SectionList
    stress: Stress
    thermodynamics: SectionList
    vibrational_frequencies: SectionList
    _m_definition = D(
        "runschema.calculation.BaseCalculation",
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
        {"band_gap": S("band_gap", "runschema.calculation.BandGap", True),
        "band_structure_electronic": S("band_structure_electronic", "runschema.calculation.BandStructure", True),
        "band_structure_phonon": S("band_structure_phonon", "runschema.calculation.BandStructure", True),
        "charges": S("charges", "runschema.calculation.Charges", True),
        "density_charge": S("density_charge", "runschema.calculation.Density", True),
        "dos_electronic": S("dos_electronic", "runschema.calculation.Dos", True),
        "dos_phonon": S("dos_phonon", "runschema.calculation.Dos", True),
        "eigenvalues": S("eigenvalues", "runschema.calculation.BandEnergies", True),
        "electric_field_gradient": S("electric_field_gradient", "runschema.calculation.ElectricFieldGradient", True),
        "energy": S("energy", "runschema.calculation.Energy", False),
        "forces": S("forces", "runschema.calculation.Forces", False),
        "greens_functions": S("greens_functions", "runschema.calculation.GreensFunctions", True),
        "hopping_matrix": S("hopping_matrix", "runschema.method.HoppingMatrix", True),
        "magnetic_shielding": S("magnetic_shielding", "runschema.calculation.MagneticShielding", True),
        "magnetic_susceptibility": S("magnetic_susceptibility", "runschema.calculation.MagneticSusceptibility", True),
        "multipoles": S("multipoles", "runschema.calculation.Multipoles", True),
        "potential": S("potential", "runschema.calculation.Potential", True),
        "radius_of_gyration": S("radius_of_gyration", "runschema.calculation.RadiusOfGyration", True),
        "spectra": S("spectra", "runschema.calculation.Spectra", True),
        "spin_spin_coupling": S("spin_spin_coupling", "runschema.calculation.SpinSpinCoupling", True),
        "stress": S("stress", "runschema.calculation.Stress", False),
        "thermodynamics": S("thermodynamics", "runschema.calculation.Thermodynamics", True),
        "vibrational_frequencies": S("vibrational_frequencies", "runschema.calculation.VibrationalFrequencies", True)},
        "Contains computed properties of a configuration as defined by the corresponding section system and with the simulation method defined by section method. The references to the system and method sections are given by system_ref and…",
    )

BaseCalculation._m_definition.cls = BaseCalculation


class Calculation(BaseCalculation):
    """Every calculation section contains the values computed during a *single configuration calculation*, i.e. a calculation performed on a given configuration of the system (as defined in section_system) and a given computational method…"""

    __slots__ = ()
    n_scf_iterations: int
    scf_iteration: SectionList
    _m_definition = D(
        "runschema.calculation.Calculation",
        {"n_scf_iterations": Q("n_scf_iterations", "int", description="Gives the number of performed self-consistent field (SCF) iterations.")},
        {"scf_iteration": S("scf_iteration", "runschema.calculation.ScfIteration", True)},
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
        "runschema.calculation.Charges",
        {"analysis_method": Q("analysis_method", "str", description="Analysis method employed in evaluating the atom and partial charges."),
        "n_electrons": Q("n_electrons", "float", shape=('n_atoms',), description="Value of the number of electrons on the atoms."),
        "spins": Q("spins", "float", shape=('n_atoms',), description="Value of the atomic spins."),
        "total": Q("total", "float", unit="coulomb", description="Value of the total charge of the system."),
        "value": Q("value", "float", unit="coulomb", shape=('n_atoms',), description="Value of the atomic charges calculated through analysis_method.")},
        {"orbital_projected": S("orbital_projected", "runschema.calculation.ChargesValue", True),
        "spin_projected": S("spin_projected", "runschema.calculation.ChargesValue", True)},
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
        "runschema.calculation.ChargesValue",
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
        "runschema.calculation.Volumetric",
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
    value_hdf5: Any
    _m_definition = D(
        "runschema.calculation.Density",
        {"value": Q("value", "float", unit="1 / meter ** 3", shape=('multiplicity', 'n_x', 'n_y', 'n_z'), description="Values of the potential evaluated at each grid point."),
        "value_hdf5": Q("value_hdf5", "other", description="Value of the charge density written on HDF5.")},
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
        "runschema.calculation.Dos",
        {"energies": Q("energies", "float", unit="joule", shape=('n_energies',), description="Contains the set of discrete energy values for the DOS."),
        "energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "energy_ref": Q("energy_ref", "float", unit="joule", description="Energy level denoting the origin along the energy axis, used for comparison and visualization. It is defined as the energy_highest_occupied and does not necessarily coincide with energy_fermi."),
        "n_energies": Q("n_energies", "int", description="Gives the number of energy values for the DOS, see energies."),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding DOS. It can take values of 0 or 1.")},
        {"atom_projected": S("atom_projected", "runschema.calculation.DosValues", True),
        "band_gap": S("band_gap", "runschema.calculation.BandGapDeprecated", True),
        "fingerprint": S("fingerprint", "runschema.calculation.DosFingerprint", False),
        "orbital_projected": S("orbital_projected", "runschema.calculation.DosValues", True),
        "species_projected": S("species_projected", "runschema.calculation.DosValues", True),
        "total": S("total", "runschema.calculation.DosValues", True)},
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
        "runschema.calculation.DosFingerprint",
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
        "runschema.calculation.DosValues",
        {"normalization_factor": Q("normalization_factor", "float", description="Normalization factor for DOS values to get a cell-independent intensive DOS, defined as the DOS integral from the lowest energy state to the Fermi level for a neutrally charged system."),
        "phonon_mode": Q("phonon_mode", "str", description="Phonon mode corresponding to the DOS used for phonon projections."),
        "value": Q("value", "float", unit="1 / joule", shape=('n_energies',), description="Values of DOS, i.e. number of states for a given energy. The set of discrete energy values is given in energies."),
        "value_integrated": Q("value_integrated", "float", shape=('n_energies',), description="A cumulative DOS starting from the mimunum energy available up to the energy level specified in `energies`.")},
        {},
        "Section containing information regarding the values of the density of states (DOS).",
    )

DosValues._m_definition.cls = DosValues


class ElectricFieldGradient(Section):
    """Section containing the information of electric field gradient tensors. These tensors are relevant for nuclear magnetic responses and address the interaction between the quadrupole moment of the nucleus and the electric field gradient…"""

    __slots__ = ()
    asymmetry_parameter: list[float]
    contribution: str
    quadrupolar_coupling_constant: list[float]
    value: Quantity
    _m_definition = D(
        "runschema.calculation.ElectricFieldGradient",
        {"asymmetry_parameter": Q("asymmetry_parameter", "float", shape=('n_atoms',), description="Asymmetry parameter for each atom in the unit cell. It is computed from the eigenvalues of the EFG tensor as:"),
        "contribution": Q("contribution", "enum", values=('local', 'non_local', 'total'), description="Type of contribution to the electric field gradient (EFG). The total EFG is composed of `local` and `non_local` contributions."),
        "quadrupolar_coupling_constant": Q("quadrupolar_coupling_constant", "float", shape=('n_atoms',), description="Quadrupolar coupling constant for each atom in the unit cell. It is computed from the eigenvalues of the EFG tensor as:"),
        "value": Q("value", "float", unit="volt / meter ** 2", shape=('n_atoms', 3, 3), description="Value of the electric field gradient (EFG) for each `contribution` per unit area. The first index runs for all the atoms in the unit cell, while 3x3 refers to each axis direction.")},
        {},
        "Section containing the information of electric field gradient tensors. These tensors are relevant for nuclear magnetic responses and address the interaction between the quadrupole moment of the nucleus and the electric field gradient…",
    )

ElectricFieldGradient._m_definition.cls = ElectricFieldGradient


class ElectronicStructureProvenance(_metainfo_common.ProvenanceTracker):
    """NOMAD section ``runschema.calculation.ElectronicStructureProvenance``."""

    __slots__ = ()
    band_structure: ArchiveReference
    dos: ArchiveReference
    methodology: ArchiveReference
    _m_definition = D(
        "runschema.calculation.ElectronicStructureProvenance",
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
        "runschema.calculation.Energy",
        {"change": Q("change", "float", unit="joule", description="Stores the change of total energy with respect to the previous step."),
        "chemical_potential": Q("chemical_potential", "float", unit="joule", description="Value of the chemical potential."),
        "enthalpy": Q("enthalpy", "float", unit="joule", description="Value of the calculated enthalpy per cell i.e. energy_total + pressure * volume."),
        "entropy": Q("entropy", "float", unit="joule / kelvin", description="Value of the entropy."),
        "fermi": Q("fermi", "float", unit="joule", description="Fermi energy (separates occupied from unoccupied single-particle states)"),
        "highest_occupied": Q("highest_occupied", "float", unit="joule", description="The highest occupied energy."),
        "internal": Q("internal", "float", unit="joule", description="Value of the internal energy."),
        "lowest_unoccupied": Q("lowest_unoccupied", "float", unit="joule", description="The lowest unoccupied energy.")},
        {"contributions": S("contributions", "runschema.calculation.EnergyEntry", True),
        "correction_entropy": S("correction_entropy", "runschema.calculation.EnergyEntry", False),
        "correction_hartree": S("correction_hartree", "runschema.calculation.EnergyEntry", False),
        "correction_xc": S("correction_xc", "runschema.calculation.EnergyEntry", False),
        "correlation": S("correlation", "runschema.calculation.EnergyEntry", False),
        "coulomb": S("coulomb", "runschema.calculation.EnergyEntry", False),
        "current": S("current", "runschema.calculation.EnergyEntry", False),
        "double_counting": S("double_counting", "runschema.calculation.EnergyEntry", False),
        "electronic": S("electronic", "runschema.calculation.EnergyEntry", False),
        "electrostatic": S("electrostatic", "runschema.calculation.EnergyEntry", False),
        "ewald": S("ewald", "runschema.calculation.EnergyEntry", False),
        "exchange": S("exchange", "runschema.calculation.EnergyEntry", False),
        "free": S("free", "runschema.calculation.EnergyEntry", False),
        "hartree_fock_x_scaled": S("hartree_fock_x_scaled", "runschema.calculation.EnergyEntry", False),
        "kinetic": S("kinetic", "runschema.calculation.EnergyEntry", False),
        "kinetic_electronic": S("kinetic_electronic", "runschema.calculation.EnergyEntry", False),
        "madelung": S("madelung", "runschema.calculation.EnergyEntry", False),
        "nuclear_repulsion": S("nuclear_repulsion", "runschema.calculation.EnergyEntry", False),
        "potential": S("potential", "runschema.calculation.EnergyEntry", False),
        "pressure_volume_work": S("pressure_volume_work", "runschema.calculation.EnergyEntry", False),
        "sum_eigenvalues": S("sum_eigenvalues", "runschema.calculation.EnergyEntry", False),
        "total": S("total", "runschema.calculation.EnergyEntry", False),
        "total_t0": S("total_t0", "runschema.calculation.EnergyEntry", False),
        "types": S("types", "runschema.calculation.EnergyEntry", True),
        "van_der_waals": S("van_der_waals", "runschema.calculation.EnergyEntry", False),
        "xc": S("xc", "runschema.calculation.EnergyEntry", False),
        "xc_potential": S("xc_potential", "runschema.calculation.EnergyEntry", False),
        "zero_point": S("zero_point", "runschema.calculation.EnergyEntry", False)},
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
        "runschema.calculation.EnergyEntry",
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
        "runschema.calculation.Forces",
        {},
        {"contributions": S("contributions", "runschema.calculation.ForcesEntry", True),
        "free": S("free", "runschema.calculation.ForcesEntry", False),
        "t0": S("t0", "runschema.calculation.ForcesEntry", False),
        "total": S("total", "runschema.calculation.ForcesEntry", False),
        "types": S("types", "runschema.calculation.ForcesEntry", True)},
        "Section containing all forces types and contributions.",
    )

Forces._m_definition.cls = Forces


class ForcesEntry(Atomic):
    """Section describing a contribution to or type of atomic forces."""

    __slots__ = ()
    value: Quantity
    value_raw: Quantity
    _m_definition = D(
        "runschema.calculation.ForcesEntry",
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
        "runschema.calculation.GreensFunctions",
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


class MagneticShielding(Section):
    """Section containing the information of magnetic shielding tensors. This is the nuclear response of a material to shield the effects of an applied external field. It is:"""

    __slots__ = ()
    isotropic_value: Quantity
    value: Quantity
    _m_definition = D(
        "runschema.calculation.MagneticShielding",
        {"isotropic_value": Q("isotropic_value", "float", unit="dimensionless", shape=('n_atoms',), description="Value of the isotropic part of the magnetic shielding tensor per atom. The first index runs for all the atoms in the unit cell. This quantity relates with magnetic shielding tensor as:"),
        "value": Q("value", "float", unit="dimensionless", shape=('n_atoms', 3, 3), description="Value of the magnetic shielding tensor per atom. The first index runs for all the atoms in the unit cell, while 3x3 refers to each axis direction. This quantity relates with the induced magnetic field in the presence of an external…")},
        {},
        "Section containing the information of magnetic shielding tensors. This is the nuclear response of a material to shield the effects of an applied external field. It is:",
    )

MagneticShielding._m_definition.cls = MagneticShielding


class MagneticSusceptibility(Section):
    """Section containing the information of magnetic susceptibility tensor. Degree of magnetization of a material in the presence of a magnetic field."""

    __slots__ = ()
    scale_dimension: str
    value: list[float]
    _m_definition = D(
        "runschema.calculation.MagneticSusceptibility",
        {"scale_dimension": Q("scale_dimension", "enum", values=('macroscopic', 'microscopic'), description="Identifier of the scale dimension of the magnetic susceptibility tensor."),
        "value": Q("value", "float", shape=(3, 3), description="Value of the magnetic susceptibility. The 3x3 refers to each axis direction.")},
        {},
        "Section containing the information of magnetic susceptibility tensor. Degree of magnetization of a material in the presence of a magnetic field.",
    )

MagneticSusceptibility._m_definition.cls = MagneticSusceptibility


class Multipoles(Section):
    """Section containing the multipoles (dipoles, quadrupoles, ...) for each atom."""

    __slots__ = ()
    kind: str
    dipole: MultipolesEntry
    higher_order: SectionList
    octupole: MultipolesEntry
    quadrupole: MultipolesEntry
    _m_definition = D(
        "runschema.calculation.Multipoles",
        {"kind": Q("kind", "str", description="Kind of the multipoles being described.")},
        {"dipole": S("dipole", "runschema.calculation.MultipolesEntry", False),
        "higher_order": S("higher_order", "runschema.calculation.MultipolesEntry", True),
        "octupole": S("octupole", "runschema.calculation.MultipolesEntry", False),
        "quadrupole": S("quadrupole", "runschema.calculation.MultipolesEntry", False)},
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
        "runschema.calculation.MultipolesEntry",
        {"n_multipoles": Q("n_multipoles", "int", description="Number of multipoles."),
        "origin": Q("origin", "float", unit="meter", shape=(3,), description="Origin in cartesian space."),
        "total": Q("total", "float", shape=('n_multipoles',), description="Total value of the multipoles."),
        "value": Q("value", "float", shape=('n_atoms', 'n_multipoles'), description="Value of the multipoles projected unto the atoms.")},
        {"orbital_projected": S("orbital_projected", "runschema.calculation.MultipolesValues", True)},
        "Section describing a multipole term. The unit of the values are given by C * m ^ n, where n = 1 for dipole, 2 for quadrupole, etc.",
    )

MultipolesEntry._m_definition.cls = MultipolesEntry


class MultipolesValues(AtomicValues):
    """Section containing the values of the multipoles projected unto an atom or orbital."""

    __slots__ = ()
    value: float
    _m_definition = D(
        "runschema.calculation.MultipolesValues",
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
        "runschema.calculation.Potential",
        {},
        {"effective": S("effective", "runschema.calculation.PotentialValue", True),
        "hartree": S("hartree", "runschema.calculation.PotentialValue", True)},
        "Section containing all potential types.",
    )

Potential._m_definition.cls = Potential


class PotentialValue(Volumetric):
    """Section containing the values of the potential evaluated on a uniform real-space grid."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "runschema.calculation.PotentialValue",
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
        "runschema.calculation.RadiusOfGyration",
        {},
        {"radius_of_gyration_values": S("radius_of_gyration_values", "runschema.calculation.RadiusOfGyrationValues", True)},
        "Section containing information about the calculation of radius of gyration (Rg).",
    )

RadiusOfGyration._m_definition.cls = RadiusOfGyration


class RadiusOfGyrationValues(AtomicGroupValues):
    """Section containing information regarding the values of radius of gyration (Rg)."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "runschema.calculation.RadiusOfGyrationValues",
        {"value": Q("value", "float", unit="meter", description="Value of Rg.")},
        {},
        "Section containing information regarding the values of radius of gyration (Rg).",
    )

RadiusOfGyrationValues._m_definition.cls = RadiusOfGyrationValues


class ScfIteration(BaseCalculation):
    """Every scf_iteration section represents a self-consistent field (SCF) iteration, and gives detailed information on the SCF procedure of the specified quantities."""

    __slots__ = ()
    _m_definition = D(
        "runschema.calculation.ScfIteration",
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
        "runschema.calculation.Spectra",
        {"energy_zero_ref": Q("energy_zero_ref", "float", unit="joule", description="Reference energy to set the origin of the spectra to 0 eV."),
        "excitation_energies": Q("excitation_energies", "float", unit="joule", shape=('n_energies',), description="Excitation energies."),
        "intensities": Q("intensities", "float", shape=('n_energies',), description="Excitation intensities in arbitrary units."),
        "intensities_units": Q("intensities_units", "str", description="Units in which the intensities of the spectra are returned by a calculation. The typical units for the dielectric constant are `F/m`."),
        "n_energies": Q("n_energies", "int", description="Number of excited states."),
        "oscillator_strengths": Q("oscillator_strengths", "float", shape=('n_energies',), description="Excited states oscillator strengths."),
        "transition_dipole_moments": Q("transition_dipole_moments", "float", unit="coulomb * meter", shape=('n_energies', 3), description="Transition dipole moments."),
        "type": Q("type", "str", description="A string identifier for the type of spectrum: XAS, RIXS, XES, ARPES, etc.")},
        {"provenance": S("provenance", "runschema.calculation.ElectronicStructureProvenance", True)},
        "Section containing the spectra properties.",
    )

Spectra._m_definition.cls = Spectra


class SpinSpinCoupling(Section):
    """Section containing the information of spin-spin couplings. These are the indirect interactions between 2 nuclear spins that arises from hyperfine interactions between the nuclei and local electrons."""

    __slots__ = ()
    contribution: str
    reduced_value: Quantity
    value: Quantity
    _m_definition = D(
        "runschema.calculation.SpinSpinCoupling",
        {"contribution": Q("contribution", "enum", values=('direct_dipolar', 'fermi_contact', 'orbital_diamagnetic', 'orbital_paramagnetic', 'spin_dipolar', 'total'), description="Type of contribution to the indirect spin-spin coupling. The total indirect spin-spin coupling is composed of:"),
        "reduced_value": Q("reduced_value", "float", unit="kelvin ** 2 / joule", shape=('n_atoms', 'n_atoms', 3, 3), description="Reduced value of the indirect spin-spin couplings for each contribution. The first and second indices run for all the combinations of pairs of atoms in the unit cell, while 3x3 refers to each axis direction. It relates with the normal…"),
        "value": Q("value", "float", unit="joule", shape=('n_atoms', 'n_atoms', 3, 3), description="Value of the indirect spin-spin couplings for each contribution. The first and second indices run for all the combinations of pairs of atoms in the unit cell, while 3x3 refers to each axis direction.")},
        {},
        "Section containing the information of spin-spin couplings. These are the indirect interactions between 2 nuclear spins that arises from hyperfine interactions between the nuclei and local electrons.",
    )

SpinSpinCoupling._m_definition.cls = SpinSpinCoupling


class Stress(Section):
    """Section containing all stress types and contributions."""

    __slots__ = ()
    contributions: SectionList
    total: StressEntry
    types: SectionList
    _m_definition = D(
        "runschema.calculation.Stress",
        {},
        {"contributions": S("contributions", "runschema.calculation.StressEntry", True),
        "total": S("total", "runschema.calculation.StressEntry", False),
        "types": S("types", "runschema.calculation.StressEntry", True)},
        "Section containing all stress types and contributions.",
    )

Stress._m_definition.cls = Stress


class StressEntry(Atomic):
    """Section describing a contribution to or a type of stress."""

    __slots__ = ()
    value: Quantity
    values_per_atom: Quantity
    _m_definition = D(
        "runschema.calculation.StressEntry",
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
        "runschema.calculation.Thermodynamics",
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
        "runschema.calculation.VibrationalFrequencies",
        {"n_frequencies": Q("n_frequencies", "int", description="Number of vibration frequencies"),
        "value": Q("value", "float", unit="1 / meter", shape=('n_frequencies',), description="Values of vibrational frequencies (m-1)")},
        {"infrared": S("infrared", "runschema.calculation.VibrationalFrequenciesValues", False),
        "raman": S("raman", "runschema.calculation.VibrationalFrequenciesValues", False)},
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
        "runschema.calculation.VibrationalFrequenciesValues",
        {"activity": Q("activity", "str", shape=('n_vibrations',), description="Describes the activity corresponding to each of the value of the vibration spectrum."),
        "description": Q("description", "str", description="Short description of the vibration."),
        "intensity": Q("intensity", "float", shape=('n_vibrations',), description="Intensity of the vibration."),
        "kind": Q("kind", "str", description="Kind of the vibration."),
        "n_vibrations": Q("n_vibrations", "int", description="Number of values in the vibration spectrum.")},
        {},
        "Section describing a vibrational spectrum.",
    )

VibrationalFrequenciesValues._m_definition.cls = VibrationalFrequenciesValues


class AtomParameters(Section):
    """Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind."""

    __slots__ = ()
    atom_index: int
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
        "runschema.method.AtomParameters",
        {"atom_index": Q("atom_index", "int", description="The atom index with respect to the parsed system atoms section."),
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
        {"core_hole": S("core_hole", "runschema.method.CoreHole", False),
        "hubbard_kanamori_model": S("hubbard_kanamori_model", "runschema.method.HubbardKanamoriModel", False),
        "pseudopotential": S("pseudopotential", "runschema.method.Pseudopotential", False)},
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
        "runschema.method.ExcitedStateMethodology",
        {"broadening": Q("broadening", "float", unit="joule", description="Lifetime broadening applied to the spectra in full-width at half maximum."),
        "n_empty_states": Q("n_empty_states", "int", description="Number of empty states used to calculate the excitations. This quantity is complementary to `n_states`."),
        "n_states": Q("n_states", "int", description="Number of states used to calculate the excitations."),
        "type": Q("type", "str", description="Type which allows to identify the excited-state calculation with a common string.")},
        {"frequency_mesh": S("frequency_mesh", "runschema.method.FrequencyMesh", False),
        "k_mesh": S("k_mesh", "runschema.method.KMesh", False),
        "q_mesh": S("q_mesh", "runschema.method.KMesh", False)},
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
        "runschema.method.BSE",
        {"solver": Q("solver", "enum", values=('Full-diagonalization', 'GMRES', 'Lanczos-Haydock', 'SLEPc', 'TDA'), description="Solver algotithm used to diagonalize the BSE Hamiltonian."),
        "type": Q("type", "enum", values=('IP', 'RPA', 'Singlet', 'Triplet'), description="Type of BSE hamiltonian solved:")},
        {"core_hole": S("core_hole", "runschema.method.CoreHoleSpectra", False),
        "screening": S("screening", "runschema.method.Screening", False)},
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
        "runschema.method.BasisSetMesh",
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
        "runschema.method.BasisSet",
        {"atom_parameters": Q("atom_parameters", "reference", description="Reference to a particular atom parameter setup further specifying the basis set."),
        "cutoff": Q("cutoff", "float", unit="joule", description="Spherical cutoff in reciprocal space for a plane-wave basis set. It is the energy of the highest plane-wave ($\\frac{\\hbar^2|k+G|^2}{2m_e}$) included in the basis set."),
        "cutoff_fractional": Q("cutoff_fractional", "float", description="The spherical cutoff parameter for the interstitial plane waves in the LAPW family. This cutoff is unitless, referring to the product of the smallest muffin-tin radius and the length of the cutoff reciprocal vector ($r_{MT} * |K_{cut}|$)."),
        "frozen_core": Q("frozen_core", "bool", description="Boolean denoting whether the frozen-core approximation was applied."),
        "scope": Q("scope", "str", shape=('*',), description="The extent of the electronic structure that the basis set encodes. The partitions could be energetic (e.g. `core`, `valence`) in nature, spatial (e.g. `muffin-tin`, `interstitial`), or cover Hamiltonian components (e.g. `kinetic…"),
        "spherical_harmonics_cutoff": Q("spherical_harmonics_cutoff", "int", description="Maximum angular momentum $l$ for the spherical harmonics."),
        "type": Q("type", "enum", values=('Bunge', 'Koga', 'gaussians', 'numeric AOs', 'pbeVaspFit2015', 'plane waves', 'psinc functions', 'real-space grid'), description="The type of basis set used by the program.")},
        {"atom_centered": S("atom_centered", "runschema.method.BasisSetAtomCentered", True),
        "orbital": S("orbital", "runschema.method.OrbitalAPW", True)},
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
        "runschema.method.BasisSetAtomCentered",
        {"atom_number": Q("atom_number", "int", description="Atomic number (i.e., number of protons) of the atom for which this basis set is constructed (0 means unspecified or a pseudo atom)."),
        "formula": Q("formula", "str", description="Generalized representation of the basis set, e.g. 'STO-3G', '6-31G(d)', 'cc-pVDZ', etc."),
        "n_basis_functions": Q("n_basis_functions", "int", description="Gives the number of different basis functions in a basis_set_atom_centered section. This equals the number of actual coefficients that are specified when using this basis set."),
        "name": Q("name", "str", description="Code-specific, but explicative, base name for the basis set.")},
        {"gaussian_basis_group": S("gaussian_basis_group", "runschema.method.GaussianBasisGroup", True)},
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
        "runschema.method.BasisSetContainer",
        {"native_tier": Q("native_tier", "str", description="The code-specific tag indicating the precision used for the basis set and meshes of numerical routines."),
        "scope": Q("scope", "str", shape=('*',), description="The extent of the electronic structure that the basis set encodes. The partitions could be energetic (e.g. `core`, `valence`) in nature, spatial (e.g. `muffin-tin`, `interstitial`), or cover Hamiltonian components (e.g. `kinetic…"),
        "type": Q("type", "enum", values=('(L)APW', '(L)APW+lo', 'APW', 'APW+lo', 'LAPW', 'LAPW+lo', 'atom-centered orbitals', 'gaussians + plane waves', 'not processed', 'plane waves', 'real-space grid', 'support functions', 'unavailable'), description="The type of basis set used by the program.")},
        {"basis_set": S("basis_set", "runschema.method.BasisSet", True)},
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
        "runschema.method.SingleElectronState",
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
        "runschema.method.CoreHole",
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
        "runschema.method.CoreHoleSpectra",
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
        "runschema.method.DFT",
        {"self_interaction_correction_method": Q("self_interaction_correction_method", "str", description="Contains the name for the self-interaction correction (SIC) treatment used to calculate the final energy and related quantities. If skipped or empty, no special correction is applied.")},
        {"xc_functional": S("xc_functional", "runschema.method.XCFunctional", False)},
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
        "runschema.method.DMFT",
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
        "runschema.method.Electronic",
        {"charge": Q("charge", "float", unit="coulomb", description="Stores the total charge of the system."),
        "method": Q("method", "str", description="Non-unique string identifying the used electronic structure method. It is not unique in the sense that two calculations with the same electronic structure method string may have not been performed with exactly the same method."),
        "n_bands": Q("n_bands", "int", description="Specifies the number of bands used in the calculation."),
        "n_electrons": Q("n_electrons", "float", description="Number of valence electrons in the system."),
        "n_spin_channels": Q("n_spin_channels", "int", description="Gives the number of spin channels."),
        "relativity_method": Q("relativity_method", "enum", values=('pseudo_scalar_relativistic', 'scalar_relativistic', 'scalar_relativistic_atomic_ZORA'), description="Describes the relativistic treatment used for the calculation of the final energy and related quantities. If skipped or empty, no relativistic treatment is applied."),
        "spin_target": Q("spin_target", "int", description="Stores the target (user-imposed) value of the spin multiplicity $M=2S+1$, where $S$ is the total spin. It is an integer number. This value is not necessarily the value obtained at the end of the calculation. See spin_S2 for the…"),
        "van_der_waals_method": Q("van_der_waals_method", "str", description="Describes the Van der Waals method. If skipped or an empty string is used, it means no Van der Waals correction is applied.")},
        {"smearing": S("smearing", "runschema.method.Smearing", False)},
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
        "runschema.method.ForceCalculations",
        {"coulomb_cutoff": Q("coulomb_cutoff", "float", unit="meter", description="Cutoff for calculating short-ranged Coulomb forces."),
        "coulomb_type": Q("coulomb_type", "enum", values=('cutoff', 'ewald', 'multilevel_summation', 'particle_mesh_ewald', 'particle_particle_particle_mesh', 'reaction_field'), description="Method used for calculating long-ranged Coulomb forces."),
        "vdw_cutoff": Q("vdw_cutoff", "float", unit="meter", description="Cutoff for calculating VDW forces.")},
        {"neighbor_searching": S("neighbor_searching", "runschema.method.NeighborSearching", False)},
        "Section containing the parameters for force calculations according to the referenced force field during a molecular dynamics run.",
    )

ForceCalculations._m_definition.cls = ForceCalculations


class ForceField(Section):
    """Section containing the parameters pertaining to a force field calculation."""

    __slots__ = ()
    force_calculations: ForceCalculations
    model: SectionList
    _m_definition = D(
        "runschema.method.ForceField",
        {},
        {"force_calculations": S("force_calculations", "runschema.method.ForceCalculations", False),
        "model": S("model", "runschema.method.Model", True)},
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
        "runschema.method.Mesh",
        {"dimensionality": Q("dimensionality", "int", description="Dimensionality of the mesh."),
        "grid": Q("grid", "int", shape=('dimensionality',), description="Amount of mesh point sampling along each axis, i.e. [nx, ny, nz]."),
        "multiplicities": Q("multiplicities", "float", shape=('*',), description="The amount of times the same point reappears. These are accounted for in `n_points`. A value larger than 1, typically indicates a symmtery operation that was applied to the mesh."),
        "n_points": Q("n_points", "int", description="Total number of points in the mesh, accounting for the multiplicities."),
        "points": Q("points", "other", shape=('*', 'dimensionality'), description="List of all the points in the mesh."),
        "sampling_method": Q("sampling_method", "enum", values=('Clenshaw-Curtis', 'Equidistant', 'Gamma-centered', 'Gamma-offcenter', 'Gauss-Hermite', 'Gauss-Laguerre', 'Gauss-Legendre', 'Line-path', 'Logarithmic', 'Monkhorst-Pack', 'Newton-Cotes', 'Tan'), description="Method used to generate the mesh:"),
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
        "runschema.method.FrequencyMesh",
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
        "runschema.method.Functional",
        {"name": Q("name", "str", description="Provides the name of one of the exchange and/or correlation (XC) functional following the libbx convention."),
        "parameters": Q("parameters", "other", description="Contains an associative list of non-default values of the parameters for the functional."),
        "weight": Q("weight", "float", description="Provides the value of the weight for the functional.")},
        {},
        "Section containing the parameters of an exchange or correlation functional.",
    )

Functional._m_definition.cls = Functional


class GW(ExcitedStateMethodology):
    """Section containing the various parameters that define a GW calculation."""

    __slots__ = ()
    analytical_continuation: str
    interval_qp_corrections: list[int]
    type: str
    screening: Screening
    _m_definition = D(
        "runschema.method.GW",
        {"analytical_continuation": Q("analytical_continuation", "enum", values=('contour_deformation', 'multi_pole', 'pade', 'ppm_FaridEngel', 'ppm_GodbyNeeds', 'ppm_HybertsenLouie', 'ppm_vonderLindenHorsh'), description="Analytical continuation approximations of the GW self-energy:"),
        "interval_qp_corrections": Q("interval_qp_corrections", "int", shape=(2,), description="Band indices (in an interval) for which the GW quasiparticle corrections are calculated."),
        "type": Q("type", "enum", values=('G0W0', 'ev-scGW', 'ev-scGW0', 'qp-scGW', 'qp-scGW0', 'scG0W', 'scGW', 'scGW0'), description="GW Hedin's self-consistency cycle:")},
        {"screening": S("screening", "runschema.method.Screening", False)},
        "Section containing the various parameters that define a GW calculation.",
    )

GW._m_definition.cls = GW


class GaussianBasisGroup(Section):
    """Section that describes a group of Gaussian contractions. Groups allow one to calculate the primitive Gaussian integrals once for several different linear combinations of them. This defines basis functions with radial part $f_i(r) =…"""

    __slots__ = ()
    contractions: list[float]
    exponents: Quantity
    ls: list[float]
    n_contractions: int
    n_exponents: int
    _m_definition = D(
        "runschema.method.GaussianBasisGroup",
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
        "runschema.method.HoppingMatrix",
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
        "runschema.method.HubbardKanamoriModel",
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
    atom_indices: list[int]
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
        "runschema.method.Interaction",
        {"atom_indices": Q("atom_indices", "int", shape=('n_interactions', 'n_atoms'), description="Indices of the atoms in the system described by the interaction. Can be a list of lists for interaction groupings."),
        "atom_labels": Q("atom_labels", "str", shape=('n_interactions', 'n_atoms'), description="Labels of the atoms described by the interaction. Can be a list of lists for interaction groupings."),
        "functional_form": Q("functional_form", "str", description="Specifies the functional form of the interaction potential."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms included in (each instance of) the interaction."),
        "n_interactions": Q("n_interactions", "int", description="Total number of interactions of this type for interaction groupings."),
        "n_parameters": Q("n_parameters", "int", description="Specifies the number of parameters in the interaction potential."),
        "name": Q("name", "str", description="Specifies the name of the potential. Can contain information on the species, cut-offs, potential versions."),
        "parameters": Q("parameters", "other", description="Dictionary of label and parameters of the interaction potential."),
        "type": Q("type", "str", description="Denotes the classification of the potential.")},
        {"contributions": S("contributions", "runschema.method.Interaction", True)},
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
        "runschema.method.KMesh",
        {"all_points": Q("all_points", "float", shape=('*', 3), description="Full list of the mesh points without any symmetry operations."),
        "high_symmetry_points": Q("high_symmetry_points", "str", shape=('*',), description="Named high symmetry points in the mesh."),
        "offset": Q("offset", "float", shape=(3,), description="Offset vector shifting the mesh with respect to a Gamma-centered case.")},
        {"line_path_segments": S("line_path_segments", "runschema.method.LinePathSegment", True)},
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
        "runschema.method.LatticeModelHamiltonian",
        {"lattice_name": Q("lattice_name", "str", description="Name of the lattice to identify the model. E.g., 'Square', 'Honeycomb'."),
        "n_neighbors": Q("n_neighbors", "int", description="Number of direct neighbors considered for the hopping integrals."),
        "t_parameters": Q("t_parameters", "other", shape=('n_neighbors',), description="Hopping parameters for simple models, with [t, t`, t``, etc].")},
        {"hopping_matrix": S("hopping_matrix", "runschema.method.HoppingMatrix", False),
        "hubbard_kanamori_model": S("hubbard_kanamori_model", "runschema.method.HubbardKanamoriModel", True)},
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
        "runschema.method.LinePathSegment",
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
    label: str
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
    gw: GW
    k_mesh: KMesh
    lattice_model_hamiltonian: SectionList
    molecule_parameters: SectionList
    photon: SectionList
    scf: Scf
    tb: TB
    time_mesh: SectionList
    _m_definition = D(
        "runschema.method.Method",
        {"core_method_ref": Q("core_method_ref", "reference", description="Links the current section method to a section method containing the core settings."),
        "label": Q("label", "enum", values=('BSE', 'DFT', 'DMFT', 'GW', 'NMR', 'TB', 'kMC'), description="Label to identify the method applied in the simulation. Allowed values are:"),
        "methods_ref": Q("methods_ref", "reference", shape=('n_references',), description="Links the section method to other method sections. For instance, one calculation is a perturbation performed using a self-consistent field (SCF) calculation as starting point, or a simulated system is partitioned in regions with…"),
        "n_references": Q("n_references", "int", description="Number of references to the current method."),
        "starting_method_ref": Q("starting_method_ref", "reference", description="Links the current section method to a section method containing the starting parameters."),
        "stress_tensor_method": Q("stress_tensor_method", "str", description="Specifies the method used to calculate stress_tensor for, e.g., molecular dynamics and geometry optimization.")},
        {"atom_parameters": S("atom_parameters", "runschema.method.AtomParameters", True),
        "bse": S("bse", "runschema.method.BSE", False),
        "core_hole": S("core_hole", "runschema.method.CoreHoleSpectra", False),
        "dft": S("dft", "runschema.method.DFT", False),
        "dmft": S("dmft", "runschema.method.DMFT", False),
        "electronic": S("electronic", "runschema.method.Electronic", False),
        "electrons_representation": S("electrons_representation", "runschema.method.BasisSetContainer", True),
        "force_field": S("force_field", "runschema.method.ForceField", False),
        "frequency_mesh": S("frequency_mesh", "runschema.method.FrequencyMesh", True),
        "gw": S("gw", "runschema.method.GW", False),
        "k_mesh": S("k_mesh", "runschema.method.KMesh", False),
        "lattice_model_hamiltonian": S("lattice_model_hamiltonian", "runschema.method.LatticeModelHamiltonian", True),
        "molecule_parameters": S("molecule_parameters", "runschema.method.MoleculeParameters", True),
        "photon": S("photon", "runschema.method.Photon", True),
        "scf": S("scf", "runschema.method.Scf", False),
        "tb": S("tb", "runschema.method.TB", False),
        "time_mesh": S("time_mesh", "runschema.method.TimeMesh", True)},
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
        "runschema.method.Model",
        {"name": Q("name", "str", description="Identifies the name of the model."),
        "reference": Q("reference", "str", description="Reference to the model e.g. DOI, URL.")},
        {"contributions": S("contributions", "runschema.method.Interaction", True)},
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
        "runschema.method.MoleculeParameters",
        {"label": Q("label", "str", description="String to identify the molecule."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms in the molecule.")},
        {"atom_parameters": S("atom_parameters", "runschema.method.AtomParameters", True)},
        "Contains method-related information about a kind of atom identified by label. This allows the assignment of an atom-centered basis set or pseudopotential for different atoms belonging to the same kind.",
    )

MoleculeParameters._m_definition.cls = MoleculeParameters


class NeighborSearching(Section):
    """Section containing the parameters for neighbor searching/lists during a molecular dynamics run."""

    __slots__ = ()
    neighbor_update_cutoff: Quantity
    neighbor_update_frequency: int
    _m_definition = D(
        "runschema.method.NeighborSearching",
        {"neighbor_update_cutoff": Q("neighbor_update_cutoff", "float", unit="meter", description="The distance cutoff for determining the neighbor list."),
        "neighbor_update_frequency": Q("neighbor_update_frequency", "int", description="Number of timesteps between updating the neighbor list.")},
        {},
        "Section containing the parameters for neighbor searching/lists during a molecular dynamics run.",
    )

NeighborSearching._m_definition.cls = NeighborSearching


class OrbitalAPW(Section):
    """Definiton of a APW wavefunction per orbital."""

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
        "runschema.method.OrbitalAPW",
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
        "Definiton of a APW wavefunction per orbital.",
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
        "runschema.method.Photon",
        {"energy": Q("energy", "float", unit="joule", description="Photon energy."),
        "momentum_transfer": Q("momentum_transfer", "float", shape=(3,), description="Momentum transfer which would be important for quadrupole or NRIXS or Raman."),
        "multipole_type": Q("multipole_type", "str", description="Type used for the multipolar expansion: dipole, quadrupole, NRIXS, Raman, etc."),
        "polarization": Q("polarization", "float", shape=(3,), description="Direction of the photon polarization in cartesian coordinates.")},
        {},
        "Section containing the details of the photon field used for spectrum calculations.",
    )

Photon._m_definition.cls = Photon


class Pseudopotential(Section):
    """NOMAD section ``runschema.method.Pseudopotential``."""

    __slots__ = ()
    cutoff: Quantity
    l_max: int
    lm_max: int
    name: str
    norm_conserving: bool
    type: str
    xc_functional_name: list[str]
    _m_definition = D(
        "runschema.method.Pseudopotential",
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
        "runschema.method.Scf",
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
        "runschema.method.Screening",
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
        "runschema.method.SlaterKoster",
        {},
        {"bonds": S("bonds", "runschema.method.SlaterKosterBond", True),
        "orbitals": S("orbitals", "runschema.method.TightBindingOrbital", True),
        "overlaps": S("overlaps", "runschema.method.SlaterKosterBond", True)},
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
        "runschema.method.TwoCenterBond",
        {"bond_label": Q("bond_label", "str", description="Name of the Slater-Koster bond to identify the bond.")},
        {"center1": S("center1", "runschema.method.TightBindingOrbital", False),
        "center2": S("center2", "runschema.method.TightBindingOrbital", False)},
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
        "runschema.method.SlaterKosterBond",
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
        "runschema.method.Smearing",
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
        "runschema.method.TB",
        {},
        {"slater_koster": S("slater_koster", "runschema.method.SlaterKoster", False),
        "wannier": S("wannier", "runschema.method.Wannier", False),
        "xtb": S("xtb", "runschema.method.xTB", False)},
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
        "runschema.method.TightBindingOrbital",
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
        "runschema.method.TimeMesh",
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
        "runschema.method.Wannier",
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
        "runschema.method.XCFunctional",
        {},
        {"contributions": S("contributions", "runschema.method.Functional", True),
        "correlation": S("correlation", "runschema.method.Functional", True),
        "exchange": S("exchange", "runschema.method.Functional", True),
        "hybrid": S("hybrid", "runschema.method.Functional", True)},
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
        "runschema.method.xTB",
        {},
        {"coulomb": S("coulomb", "runschema.method.Interaction", True),
        "hamiltonian": S("hamiltonian", "runschema.method.Interaction", True),
        "magnetic": S("magnetic", "runschema.method.Interaction", True),
        "overlap": S("overlap", "runschema.method.Interaction", True),
        "repulsion": S("repulsion", "runschema.method.Interaction", True)},
        "Section containing the parameters pertaining to an extended tight-binding (xTB) calculation.",
    )

xTB._m_definition.cls = xTB


class MessageRun(Section):
    """Contains warning, error, and info messages of the run."""

    __slots__ = ()
    type: str
    value: str
    _m_definition = D(
        "runschema.run.MessageRun",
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
        "runschema.run.Program",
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
        "runschema.run.Run",
        {"calculation_file_uri": Q("calculation_file_uri", "str", description="Contains the nomad uri of a raw the data file connected to the current run. There should be an value for the main_file_uri and all ancillary files."),
        "clean_end": Q("clean_end", "bool", description="Indicates whether this run terminated properly (true), or if it was killed or exited with an error code unequal to zero (false)."),
        "n_references": Q("n_references", "int", description="Number of references to the current section calculation."),
        "raw_id": Q("raw_id", "str", description="An optional calculation id, if one is found in the code input/output files."),
        "runs_ref": Q("runs_ref", "reference", shape=('n_references',), description="Links the the current section to other run sections. Such a link is necessary for example for workflows that may contain a series of runs."),
        "starting_run_ref": Q("starting_run_ref", "reference", description="Links the current section run to a section run containing the calculations from which the current section starts.")},
        {"calculation": S("calculation", "runschema.calculation.Calculation", True),
        "message": S("message", "runschema.run.MessageRun", False),
        "method": S("method", "runschema.method.Method", True),
        "program": S("program", "runschema.run.Program", False),
        "system": S("system", "runschema.system.System", True),
        "time_run": S("time_run", "runschema.run.TimeRun", False)},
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
        "runschema.run.TimeRun",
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
        "runschema.system.Atoms",
        {"atomic_numbers": Q("atomic_numbers", "int", shape=('n_atoms',), description="List of atomic numbers Z of the atoms identified in labels. If a species cannot be assigned Z, a negative value can also be used to distinguish it."),
        "bond_list": Q("bond_list", "int", shape=('*', 2), description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within the entire system."),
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
    bond_list: list[int]
    composition_formula: str
    index: int
    is_molecule: bool
    label: str
    n_atoms: int
    type: str
    atoms_group: SectionList
    _m_definition = D(
        "runschema.system.AtomsGroup",
        {"atom_indices": Q("atom_indices", "int", shape=('n_atoms',), description="Indices of the atoms in the group with respect to the system."),
        "bond_list": Q("bond_list", "int", shape=('*', 2), description="List of pairs of atom indices corresponding to bonds (e.g., as defined by a force field) within this atoms_group."),
        "composition_formula": Q("composition_formula", "str", description="The overall composition of the group with respect to its subgroups. The syntax for a groups composed of X and Y with x and y components of each, respectively, is X(x)Y(y)."),
        "index": Q("index", "int", description="Index of the group with respect to its parent group."),
        "is_molecule": Q("is_molecule", "bool", description="Denotes if the atoms in this group represent a molecule. That is, all atoms in the group are connected via bonds, and no other atoms contain bonds with these atoms."),
        "label": Q("label", "str", description="Label of the group."),
        "n_atoms": Q("n_atoms", "int", description="The total number of atoms in the group."),
        "type": Q("type", "str", description="Type of the group.")},
        {"atoms_group": S("atoms_group", "runschema.system.AtomsGroup", True)},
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
        "runschema.system.Constraint",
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
    mace: MACE
    soap: SOAP
    _m_definition = D(
        "runschema.system.Descriptors",
        {},
        {"mace": S("mace", "runschema.system.MACE", False),
        "soap": S("soap", "runschema.system.SOAP", False)},
        "Contains atomic descriptors and structural representations",
    )

Descriptors._m_definition.cls = Descriptors


class MACE(Section):
    """MACE descriptors and representations."""

    __slots__ = ()
    system_descriptor: list[float]
    _m_definition = D(
        "runschema.system.MACE",
        {"system_descriptor": Q("system_descriptor", "float", shape=('*',), description="MACE descriptors computed using the MACE-MP-0 foundation model and averaged across all atoms in the system.")},
        {},
        "MACE descriptors and representations.",
    )

MACE._m_definition.cls = MACE


class Prototype(Section):
    """Information on the prototype corresponding to the current section."""

    __slots__ = ()
    aflow_id: str
    aflow_url: str
    assignment_method: str
    label: str
    _m_definition = D(
        "runschema.system.Prototype",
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
    K: int
    R_mix: bool
    Z_mix: bool
    atom_sigma: float
    coupling: bool
    l_max: int
    n_max: int
    r_cut: float
    radial_basis: str
    structural_soap: list[float]
    sym_mix: bool
    _m_definition = D(
        "runschema.system.SOAP",
        {"K": Q("K", "int", description="Number of channels to use in tensor decomposition/sketching."),
        "R_mix": Q("R_mix", "bool", description="If True, the radial basis functions are mixed."),
        "Z_mix": Q("Z_mix", "bool", description="If True, the elements are mixed."),
        "atom_sigma": Q("atom_sigma", "float", description="Width of Gaussians used in density expansion"),
        "coupling": Q("coupling", "bool", description="If True, form tensor product between mixed channels, else form element-wise product."),
        "l_max": Q("l_max", "int", description="Order of Spherical harmonics."),
        "n_max": Q("n_max", "int", description="Number of radial basis functions in density expansion"),
        "r_cut": Q("r_cut", "float", description="Cutoff distance defining each local environment."),
        "radial_basis": Q("radial_basis", "str", description="Radial basis functions to use with SOAP descriptors."),
        "structural_soap": Q("structural_soap", "float", shape=('*',), description="1. Structure scaled so that the average nearest neighbour distance is 1.54 AA. Atoms in the initial structure without a neighbour within 10 AA do not count towards the scaling factor and structures with no neighbours within 10 AA are…"),
        "sym_mix": Q("sym_mix", "bool", description="If True, use symmetric tensor decomposition, otherwise use tensor sketching.")},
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
        "runschema.system.SpringerMaterial",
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
        "runschema.system.Symmetry",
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
        {"system_original": S("system_original", "runschema.system.Atoms", True),
        "system_primitive": S("system_primitive", "runschema.system.Atoms", True),
        "system_std": S("system_std", "runschema.system.Atoms", True)},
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
        "runschema.system.System",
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
        {"atoms": S("atoms", "runschema.system.Atoms", False),
        "atoms_group": S("atoms_group", "runschema.system.AtomsGroup", True),
        "constraint": S("constraint", "runschema.system.Constraint", True),
        "descriptors": S("descriptors", "runschema.system.Descriptors", False),
        "prototype": S("prototype", "runschema.system.Prototype", True),
        "springer_material": S("springer_material", "runschema.system.SpringerMaterial", True),
        "symmetry": S("symmetry", "runschema.system.Symmetry", True)},
        "Contains parameters describing a system of atomic configuration. These inclue the compound name, atomic positions, lattice vectors, contraints on the atoms, etc.",
    )

System._m_definition.cls = System
