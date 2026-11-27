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
from . import metainfo_common as _metainfo_common
from . import simulation_legacy as _simulation_legacy


class ExcitedStateMethodology(Section):
    """Methodology for a Excited-State calculation."""

    __slots__ = ()
    basis_set_type: str
    starting_point_names: list[str]
    starting_point_type: str
    type: str
    _m_definition = D(
        "nomad.datamodel.results.ExcitedStateMethodology",
        {"basis_set_type": Q("basis_set_type", "enum", values=('(L)APW+lo', 'gaussians', 'not processed', 'numeric AOs', 'plane waves', 'psinc functions', 'real-space grid', 'unavailable'), description="The used basis set functions."),
        "starting_point_names": Q("starting_point_names", "str", shape=('*',), description="The list of libXC functional names that where used in this entry."),
        "starting_point_type": Q("starting_point_type", "enum", values=('GGA', 'HF', 'LDA', 'hybrid', 'hyper-GGA', 'meta-GGA', 'not processed', 'unavailable'), description="The libXC based xc functional classification used in the starting point DFT simulation."),
        "type": Q("type", "str", description="Type which allows to identify the excited-state calculation with a common string.")},
        {},
        "Methodology for a Excited-State calculation.",
    )

ExcitedStateMethodology._m_definition.cls = ExcitedStateMethodology


class BSE(ExcitedStateMethodology):
    """Methodology for a BSE calculation."""

    __slots__ = ()
    gw_type: str
    solver: str
    type: str
    _m_definition = D(
        "nomad.datamodel.results.BSE",
        {"gw_type": Q("gw_type", "enum", values=('G0W0', 'ev-scGW', 'ev-scGW0', 'qp-scGW', 'qp-scGW0', 'scG0W', 'scGW', 'scGW0'), description="GW Hedin's self-consistency cycle:"),
        "solver": Q("solver", "enum", values=('Full-diagonalization', 'GMRES', 'Lanczos-Haydock', 'SLEPc', 'TDA'), description="Solver algotithm used to diagonalize the BSE Hamiltonian."),
        "type": Q("type", "enum", values=('IP', 'RPA', 'Singlet', 'Triplet'), description="Type of BSE hamiltonian solved:")},
        {},
        "Methodology for a BSE calculation.",
    )

BSE._m_definition.cls = BSE


class BandGapDeprecated(_metainfo_common.PropertySection):
    """Base class for breaking up circular dependencies between BandGap, Dos, and BandStructure."""

    __slots__ = ()
    energy_highest_occupied: Quantity
    energy_lowest_unoccupied: Quantity
    index: int
    type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.BandGapDeprecated",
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
    provenance: Section
    _m_definition = D(
        "nomad.datamodel.results.BandGap",
        {},
        {"provenance": S("provenance", "runschema.calculation.ElectronicStructureProvenance", False)},
        "Contains information for each present spin channel.",
    )

BandGap._m_definition.cls = BandGap


class BandStructure(Section):
    """Base class for band structure information."""

    __slots__ = ()
    label: str
    path_standard: str
    reciprocal_cell: ArchiveReference
    segment: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.results.BandStructure",
        {"label": Q("label", "str", description="Label to identify the bandstructure data, e.g. the method employed."),
        "path_standard": Q("path_standard", "str", description="String that identifies the possible standard used in sampling the reciprocal space."),
        "reciprocal_cell": Q("reciprocal_cell", "reference", description="The reciprocal cell within which the band structure is calculated."),
        "segment": Q("segment", "reference", shape=('*',), description="Collection of linear path segments in the reciprocal space. The segments are represented as third-order tensors: one dimension for the spin channels, one for the sequence of reciprocal space points for the segment, and one for the…")},
        {},
        "Base class for band structure information.",
    )

BandStructure._m_definition.cls = BandStructure


class BandStructureElectronic(BandStructure):
    """This section stores information on a electonic band structure evaluation along one-dimensional pathways in the reciprocal space."""

    __slots__ = ()
    energy_fermi: Quantity
    spin_polarized: bool
    band_gap: SectionList
    _m_definition = D(
        "nomad.datamodel.results.BandStructureElectronic",
        {"energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "spin_polarized": Q("spin_polarized", "bool", description="Whether the band structure is spin-polarized, i.e. is contains channels for both spin values.")},
        {"band_gap": S("band_gap", "nomad.datamodel.results.BandGapDeprecated", True)},
        "This section stores information on a electonic band structure evaluation along one-dimensional pathways in the reciprocal space.",
    )

BandStructureElectronic._m_definition.cls = BandStructureElectronic


class BandStructurePhonon(BandStructure):
    """This section stores information on a vibrational band structure evaluation along one-dimensional pathways in the reciprocal space."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.results.BandStructurePhonon",
        {},
        {},
        "This section stores information on a vibrational band structure evaluation along one-dimensional pathways in the reciprocal space.",
    )

BandStructurePhonon._m_definition.cls = BandStructurePhonon


class BulkModulus(Section):
    """Contains bulk modulus values calculated with different methodologies."""

    __slots__ = ()
    type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.BulkModulus",
        {"type": Q("type", "enum", values=('birch_euler', 'birch_lagrange', 'birch_murnaghan', 'mie_gruneisen', 'murnaghan', 'pack_evans_james', 'pourier_tarantola', 'reuss_average', 'tait', 'vinet', 'voigt_average', 'voigt_reuss_hill_average'), description="Describes the methodology for obtaining the value."),
        "value": Q("value", "float", unit="pascal", description="Bulk modulus value.")},
        {},
        "Contains bulk modulus values calculated with different methodologies.",
    )

BulkModulus._m_definition.cls = BulkModulus


class Catalyst(Section):
    """Section of adding properties of a heterogeneous catalyst."""

    __slots__ = ()
    catalyst_name: str
    catalyst_type: list[str]
    characterization_methods: list[str]
    preparation_method: str
    support: str
    surface_area: Quantity
    _m_definition = D(
        "nomad.datamodel.results.Catalyst",
        {"catalyst_name": Q("catalyst_name", "str", description="Custom name of the studied catalyst."),
        "catalyst_type": Q("catalyst_type", "str", shape=('*',), description="The type of catalyst, whether metal or oxide, model, bulk, supported, ect. Multiple values can apply."),
        "characterization_methods": Q("characterization_methods", "str", shape=('*',), description="A list of methods used to characterize the catalyst sample."),
        "preparation_method": Q("preparation_method", "str", description="The main preparation method of the catalyst sample."),
        "support": Q("support", "str", description="The support material of the catalyst (if any)."),
        "surface_area": Q("surface_area", "float", unit="meter ** 2 / gram", description="The surface area per catalyst mass.")},
        {},
        "Section of adding properties of a heterogeneous catalyst.",
    )

Catalyst._m_definition.cls = Catalyst


class CatalyticProperties(Section):
    """Properties relating to catalysis."""

    __slots__ = ()
    catalyst: Catalyst
    reaction: Reaction
    _m_definition = D(
        "nomad.datamodel.results.CatalyticProperties",
        {},
        {"catalyst": S("catalyst", "nomad.datamodel.results.Catalyst", False),
        "reaction": S("reaction", "nomad.datamodel.results.Reaction", False)},
        "Properties relating to catalysis.",
    )

CatalyticProperties._m_definition.cls = CatalyticProperties


class Cell(Section):
    """Properties of a unit cell."""

    __slots__ = ()
    a: Quantity
    alpha: Quantity
    atomic_density: Quantity
    b: Quantity
    beta: Quantity
    c: Quantity
    gamma: Quantity
    mass_density: Quantity
    volume: Quantity
    _m_definition = D(
        "nomad.datamodel.results.Cell",
        {"a": Q("a", "float", unit="meter", description="Length of the first basis vector."),
        "alpha": Q("alpha", "float", unit="radian", description="Angle between second and third basis vector."),
        "atomic_density": Q("atomic_density", "float", unit="1 / meter ** 3", description="Atomic density of the material (atoms/volume).'"),
        "b": Q("b", "float", unit="meter", description="Length of the second basis vector."),
        "beta": Q("beta", "float", unit="radian", description="Angle between first and third basis vector."),
        "c": Q("c", "float", unit="meter", description="Length of the third basis vector."),
        "gamma": Q("gamma", "float", unit="radian", description="Angle between first and second basis vector."),
        "mass_density": Q("mass_density", "float", unit="kilogram / meter ** 3", description="Mass density of the material."),
        "volume": Q("volume", "float", unit="meter ** 3", description="Volume of the cell.")},
        {},
        "Properties of a unit cell.",
    )

Cell._m_definition.cls = Cell


class Coordination(Section):
    """Coordination number of an element, which represents the number of atoms directly bonded to the element."""

    __slots__ = ()
    coordination_number: int
    element: str
    _m_definition = D(
        "nomad.datamodel.results.Coordination",
        {"coordination_number": Q("coordination_number", "int", description="The number of neighbours directly connected to an atom"),
        "element": Q("element", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'X', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="Chemical symbol of element, whose coordination number is being determined.")},
        {},
        "Coordination number of an element, which represents the number of atoms directly bonded to the element.",
    )

Coordination._m_definition.cls = Coordination


class CoreHole(_simulation_legacy.CoreHole):
    """NOMAD section ``nomad.datamodel.results.CoreHole``."""

    __slots__ = ()
    degeneracy: int
    j_quantum_number: list[float]
    l_quantum_symbol: str
    mj_quantum_number: list[float]
    ml_quantum_symbol: str
    ms_quantum_symbol: str
    n_electrons_excited: float
    n_quantum_number: int
    occupation: float
    _m_definition = D(
        "nomad.datamodel.results.CoreHole",
        {"degeneracy": Q("degeneracy", "int", description="The number of states under the filling constraints applied to the orbital set. This implicitly assumes that all orbitals in the set are degenerate."),
        "j_quantum_number": Q("j_quantum_number", "float", shape=('1..2',), description="Total angular momentum quantum number $j = |l-s| ... l+s$. **Necessary with strong L-S coupling or non-collinear spin systems.**"),
        "l_quantum_symbol": Q("l_quantum_symbol", "str", description="Azimuthal $l$ in symbolic form."),
        "mj_quantum_number": Q("mj_quantum_number", "float", shape=('*',), description="Azimuthal projection of the $j$ vector. **Necessary with strong L-S coupling or non-collinear spin systems.**"),
        "ml_quantum_symbol": Q("ml_quantum_symbol", "str", description="Magnetic quantum number $m_l$ in symbolic form."),
        "ms_quantum_symbol": Q("ms_quantum_symbol", "str", description="Spin quantum number $m_s$ in symbolic form."),
        "n_electrons_excited": Q("n_electrons_excited", "float", description="The electron charge excited for modelling purposes. Choices that deviate from 0 or 1 typically leverage Janak composition. Unless the `initial` state is chosen, the model corresponds to a single electron being excited in physical reality."),
        "n_quantum_number": Q("n_quantum_number", "int", description="Principal quantum number $n$."),
        "occupation": Q("occupation", "float", description="The total number of electrons within the state (as defined by degeneracy) after exciting the model charge.")},
        {},
        "",
    )

CoreHole._m_definition.cls = CoreHole


class DFT(Section):
    """Methodology for a DFT calculation."""

    __slots__ = ()
    basis_set_type: str
    core_electron_treatment: str
    exact_exchange_mixing_factor: float
    jacobs_ladder: str
    relativity_method: str
    scf_threshold_energy_change: Quantity
    smearing_kind: str
    smearing_width: float
    spin_polarized: bool
    van_der_Waals_method: str
    xc_functional_names: list[str]
    xc_functional_type: str
    hubbard_kanamori_model: SectionList
    _m_definition = D(
        "nomad.datamodel.results.DFT",
        {"basis_set_type": Q("basis_set_type", "enum", values=('(L)APW+lo', 'gaussians', 'not processed', 'numeric AOs', 'plane waves', 'psinc functions', 'real-space grid', 'unavailable'), description="The used basis set functions."),
        "core_electron_treatment": Q("core_electron_treatment", "enum", values=('all electron frozen core', 'full all electron', 'pseudopotential', 'unavailable'), description="How the core electrons are described."),
        "exact_exchange_mixing_factor": Q("exact_exchange_mixing_factor", "float", description="Amount of exact exchange mixed in with the XC functional (value range = [0,1])."),
        "jacobs_ladder": Q("jacobs_ladder", "enum", values=('GGA', 'LDA', 'hybrid', 'hyper-GGA', 'meta-GGA', 'not processed', 'unavailable'), description="Functional classification in line with Jacob's Ladder. For more information, see https://doi.org/10.1063/1.1390175 (original paper); https://doi.org/10.1103/PhysRevLett.91.146401 (meta-GGA); and https://doi.org/10.1063/1.1904565…"),
        "relativity_method": Q("relativity_method", "enum", values=('pseudo_scalar_relativistic', 'scalar_relativistic', 'scalar_relativistic_atomic_ZORA'), description="Describes the relativistic treatment used for the calculation of the final energy and related quantities. If skipped or empty, no relativistic treatment is applied."),
        "scf_threshold_energy_change": Q("scf_threshold_energy_change", "float", unit="joule", description="Specifies the threshold for the total energy change between two subsequent self-consistent field (SCF) iterations. The SCF is considered converged when the total-energy change between two SCF cycles is below the threshold (possibly in…"),
        "smearing_kind": Q("smearing_kind", "str", description="Specifies the kind of smearing on the electron occupation used to calculate the free energy (see energy_free)"),
        "smearing_width": Q("smearing_width", "float", description="Specifies the width of the smearing in energy for the electron occupation used to calculate the free energy (see energy_free)."),
        "spin_polarized": Q("spin_polarized", "bool", description="Whether the calculation is spin-polarized."),
        "van_der_Waals_method": Q("van_der_Waals_method", "str", description="The used van der Waals method."),
        "xc_functional_names": Q("xc_functional_names", "str", shape=('*',), description="The list of libXC functional names that where used in this entry."),
        "xc_functional_type": Q("xc_functional_type", "enum", values=('GGA', 'LDA', 'hybrid', 'hyper-GGA', 'meta-GGA', 'not processed', 'unavailable'), description="Functional classification in line with Jacob's Ladder. For more information, see https://doi.org/10.1063/1.1390175 (original paper); https://doi.org/10.1103/PhysRevLett.91.146401 (meta-GGA); and https://doi.org/10.1063/1.1904565…")},
        {"hubbard_kanamori_model": S("hubbard_kanamori_model", "nomad.datamodel.results.HubbardKanamoriModel", True)},
        "Methodology for a DFT calculation.",
    )

DFT._m_definition.cls = DFT


class DMFT(Section):
    """Methodology for a DMFT calculation."""

    __slots__ = ()
    analytical_continuation: str
    impurity_solver_type: str
    inverse_temperature: Quantity
    jh: Quantity
    magnetic_state: str
    u: Quantity
    _m_definition = D(
        "nomad.datamodel.results.DMFT",
        {"analytical_continuation": Q("analytical_continuation", "enum", values=('MaxEnt', 'Pade', 'SVD', 'Stochastic'), description="Analytical continuation used to continuate the imaginary space Green's functions into the real frequencies space."),
        "impurity_solver_type": Q("impurity_solver_type", "enum", values=('CT-AUX', 'CT-HYB', 'CT-INT', 'ED', 'IPT', 'MPS', 'NCA', 'NRG', 'OCA', 'hubbard_I', 'slave_bosons'), description="Impurity solver method used in the DMFT loop:"),
        "inverse_temperature": Q("inverse_temperature", "float", unit="1 / joule", description="Inverse temperature = 1/(kB*T)."),
        "jh": Q("jh", "float", unit="joule", description="Value of the (interorbital) Hund's coupling."),
        "magnetic_state": Q("magnetic_state", "enum", values=('antiferromagnetic', 'ferromagnetic', 'paramagnetic'), description="Magnetic state in which the DMFT calculation is done:"),
        "u": Q("u", "float", unit="joule", description="Value of the (intraorbital) Hubbard interaction")},
        {},
        "Methodology for a DMFT calculation.",
    )

DMFT._m_definition.cls = DMFT


class DOS(Section):
    """Base class for density of states information."""

    __slots__ = ()
    energies: ArchiveReference
    total: list[ArchiveReference]
    _m_definition = D(
        "nomad.datamodel.results.DOS",
        {"energies": Q("energies", "reference", description="Array containing the set of discrete energy values for the density of states (DOS)."),
        "total": Q("total", "reference", shape=('*',), description="Density of states (DOS) values for the entire system and all species.")},
        {},
        "Base class for density of states information.",
    )

DOS._m_definition.cls = DOS


class DOSElectronic(DOS):
    """Contains the total electronic density of states."""

    __slots__ = ()
    energy_fermi: Quantity
    label: str
    spin_polarized: bool
    band_gap: SectionList
    _m_definition = D(
        "nomad.datamodel.results.DOSElectronic",
        {"energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "label": Q("label", "str", description="Label to identify the DOS data, e.g. the method employed."),
        "spin_polarized": Q("spin_polarized", "bool", description="Whether the DOS is spin-polarized, i.e. is contains channels for both spin values.")},
        {"band_gap": S("band_gap", "nomad.datamodel.results.BandGapDeprecated", True)},
        "Contains the total electronic density of states.",
    )

DOSElectronic._m_definition.cls = DOSElectronic


class DOSElectronicNew(Section):
    """Contains the electronic Density of States (DOS). This section can be repeated to refer to different methodologies (e.g., label = 'DFT', 'GW', 'TB', etc.), and it can be spin-polarized or not. The sub-section data points to each (if…"""

    __slots__ = ()
    has_projected: bool
    label: str
    spin_polarized: bool
    data: SectionList
    _m_definition = D(
        "nomad.datamodel.results.DOSElectronicNew",
        {"has_projected": Q("has_projected", "bool", description="Whether the DOS has information about projections (species-, atom-, and/or orbital- projected)."),
        "label": Q("label", "str", description="Label to identify the method employed to obtain the DOS data ('DFT', 'GW', etc.)."),
        "spin_polarized": Q("spin_polarized", "bool", description="Whether the DOS is spin-polarized, i.e. is contains channels for both spin values.")},
        {"data": S("data", "nomad.datamodel.results.DOSNew", True)},
        "Contains the electronic Density of States (DOS). This section can be repeated to refer to different methodologies (e.g., label = 'DFT', 'GW', 'TB', etc.), and it can be spin-polarized or not. The sub-section data points to each (if…",
    )

DOSElectronicNew._m_definition.cls = DOSElectronicNew


class DOSNew(Section):
    """Section containign the density of states data."""

    __slots__ = ()
    atom_projected: list[ArchiveReference]
    energies: ArchiveReference
    energy_fermi: Quantity
    energy_ref: Quantity
    orbital_projected: list[ArchiveReference]
    species_projected: list[ArchiveReference]
    spin_channel: int
    total: ArchiveReference
    band_gap: SectionList
    _m_definition = D(
        "nomad.datamodel.results.DOSNew",
        {"atom_projected": Q("atom_projected", "reference", shape=('*',), description="Projected DOS values per atom."),
        "energies": Q("energies", "reference", description="Total DOS values for the entire system and all species."),
        "energy_fermi": Q("energy_fermi", "float", unit="joule", description="Fermi energy."),
        "energy_ref": Q("energy_ref", "float", unit="joule", description="Energy level denoting the origin along the energy axis, used for comparison and visualization. It is defined as the energy_highest_occupied and does not necessarily coincide with energy_fermi."),
        "orbital_projected": Q("orbital_projected", "reference", shape=('*',), description="Projected DOS values per orbital and per atom."),
        "species_projected": Q("species_projected", "reference", shape=('*',), description="Projected DOS values per species."),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding DOS. It can take values of 0 or 1."),
        "total": Q("total", "reference", description="Total DOS values for the entire system and all species.")},
        {"band_gap": S("band_gap", "nomad.datamodel.results.BandGapDeprecated", True)},
        "Section containign the density of states data.",
    )

DOSNew._m_definition.cls = DOSNew


class DOSPhonon(DOS):
    """Contains the phonon density of states."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.results.DOSPhonon",
        {},
        {},
        "Contains the phonon density of states.",
    )

DOSPhonon._m_definition.cls = DOSPhonon


class DensityCharge(Section):
    """Contains the charge density."""

    __slots__ = ()
    value_hdf5: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.DensityCharge",
        {"value_hdf5": Q("value_hdf5", "reference")},
        {},
        "Contains the charge density.",
    )

DensityCharge._m_definition.cls = DensityCharge


class DiffractionPattern(Section):
    """Diffraction pattern."""

    __slots__ = ()
    incident_beam_wavelength: Quantity
    intensity: list[float]
    q_vector: Quantity
    two_theta_angles: Quantity
    _m_definition = D(
        "nomad.datamodel.results.DiffractionPattern",
        {"incident_beam_wavelength": Q("incident_beam_wavelength", "float", unit="meter", description="The wavelength of the incident beam."),
        "intensity": Q("intensity", "float", shape=('*',), description="Array containing the set of intensities."),
        "q_vector": Q("q_vector", "float", unit="1 / meter", shape=('*',), description="The scattering vector *Q*."),
        "two_theta_angles": Q("two_theta_angles", "float", unit="degree", shape=('*',), description="Array containing the set of 2-theta angles.")},
        {},
        "Diffraction pattern.",
    )

DiffractionPattern._m_definition.cls = DiffractionPattern


class DynamicalProperties(Section):
    """Dynamical properties."""

    __slots__ = ()
    mean_squared_displacement: SectionList
    _m_definition = D(
        "nomad.datamodel.results.DynamicalProperties",
        {},
        {"mean_squared_displacement": S("mean_squared_displacement", "nomad.datamodel.results.MeanSquaredDisplacement", True)},
        "Dynamical properties.",
    )

DynamicalProperties._m_definition.cls = DynamicalProperties


class EELSInstrument(Section):
    """Base class for an EELS instrument."""

    __slots__ = ()
    acquisition_mode: str
    beam_current: str
    beam_energy: Quantity
    dark_current: bool
    detector_type: str
    guntype: str
    max_energy: Quantity
    min_energy: Quantity
    resolution: Quantity
    step_size: str
    _m_definition = D(
        "nomad.datamodel.results.EELSInstrument",
        {"acquisition_mode": Q("acquisition_mode", "str", description="Acquisition mode for the counts in the detector."),
        "beam_current": Q("beam_current", "str", description="Incoming beam current."),
        "beam_energy": Q("beam_energy", "float", unit="volt", description="Incoming beam energy."),
        "dark_current": Q("dark_current", "bool", description="Is dark current or noise to be substract included in the output?"),
        "detector_type": Q("detector_type", "str", description="Detector type."),
        "guntype": Q("guntype", "str", description="Gun type of the detector."),
        "max_energy": Q("max_energy", "float", unit="joule", description="Maximum energy of the detector."),
        "min_energy": Q("min_energy", "float", unit="joule", description="Minimum energy of the detector."),
        "resolution": Q("resolution", "float", unit="joule", description="Energy resolution of the detector."),
        "step_size": Q("step_size", "str", description="Step size for axes in units of energy / pixel.")},
        {},
        "Base class for an EELS instrument.",
    )

EELSInstrument._m_definition.cls = EELSInstrument


class EELSMethodology(Section):
    """Base class for the EELS methodology."""

    __slots__ = ()
    detector_type: str
    max_energy: Quantity
    min_energy: Quantity
    resolution: Quantity
    _m_definition = D(
        "nomad.datamodel.results.EELSMethodology",
        {"detector_type": Q("detector_type", "str", description="Detector type."),
        "max_energy": Q("max_energy", "float", unit="joule", description="Maximum energy of the detector."),
        "min_energy": Q("min_energy", "float", unit="joule", description="Minimum energy of the detector."),
        "resolution": Q("resolution", "float", unit="joule", description="Energy resolution of the detector.")},
        {},
        "Base class for the EELS methodology.",
    )

EELSMethodology._m_definition.cls = EELSMethodology


class ELN(Section):
    """NOMAD section ``nomad.datamodel.results.ELN``."""

    __slots__ = ()
    descriptions: list[str]
    instruments: list[str]
    lab_ids: list[str]
    methods: list[str]
    names: list[str]
    sections: list[str]
    tags: list[str]
    _m_definition = D(
        "nomad.datamodel.results.ELN",
        {"descriptions": Q("descriptions", "str", shape=('*',), description="'Human descriptions that appear in ELN entries."),
        "instruments": Q("instruments", "str", shape=('*',), description="The name or type of instrument used in an activity, e.g. process or measurement."),
        "lab_ids": Q("lab_ids", "str", shape=('*',), description="The laboratory specific id for any item, e.g. sample, chemical, instrument."),
        "methods": Q("methods", "str", shape=('*',), description="The name or the applied method in an activity, e.g. process or measurement"),
        "names": Q("names", "str", shape=('*',), description="Short human readable and descriptive names that appear in ELN entries."),
        "sections": Q("sections", "str", shape=('*',), description="The type of sections used in entries to search for. By default these are the names of the used section definitions."),
        "tags": Q("tags", "str", shape=('*',), description="Short tags that are useful to quickly search based on various user defined criteria.")},
        {},
        "",
    )

ELN._m_definition.cls = ELN


class ElectricFieldGradient(Section):
    """Base class for the electric field gradient information. This section is relevant for NMR and describes the potential generated by the nuclei in the system."""

    __slots__ = ()
    contribution: str
    value: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.ElectricFieldGradient",
        {"contribution": Q("contribution", "enum", values=('local', 'non_local', 'total'), description="Type of contribution to the electric field gradient (EFG). The total EFG is composed of `local` and `non_local` contributions."),
        "value": Q("value", "reference")},
        {},
        "Base class for the electric field gradient information. This section is relevant for NMR and describes the potential generated by the nuclei in the system.",
    )

ElectricFieldGradient._m_definition.cls = ElectricFieldGradient


class ElectronicProperties(Section):
    """Electronic properties."""

    __slots__ = ()
    band_gap: SectionList
    band_structure_electronic: SectionList
    density_charge: SectionList
    dos_electronic: SectionList
    dos_electronic_new: SectionList
    electric_field_gradient: SectionList
    greens_functions_electronic: SectionList
    _m_definition = D(
        "nomad.datamodel.results.ElectronicProperties",
        {},
        {"band_gap": S("band_gap", "nomad.datamodel.results.BandGap", True),
        "band_structure_electronic": S("band_structure_electronic", "nomad.datamodel.results.BandStructureElectronic", True),
        "density_charge": S("density_charge", "nomad.datamodel.results.DensityCharge", True),
        "dos_electronic": S("dos_electronic", "nomad.datamodel.results.DOSElectronic", True),
        "dos_electronic_new": S("dos_electronic_new", "nomad.datamodel.results.DOSElectronicNew", True),
        "electric_field_gradient": S("electric_field_gradient", "nomad.datamodel.results.ElectricFieldGradient", True),
        "greens_functions_electronic": S("greens_functions_electronic", "nomad.datamodel.results.GreensFunctionsElectronic", True)},
        "Electronic properties.",
    )

ElectronicProperties._m_definition.cls = ElectronicProperties


class ElementalComposition(Section):
    """Section containing information about the concentration of an element, given by its atomic and mass fraction within the system or material."""

    __slots__ = ()
    atomic_fraction: float
    element: str
    mass: Quantity
    mass_fraction: float
    _m_definition = D(
        "nomad.datamodel.results.ElementalComposition",
        {"atomic_fraction": Q("atomic_fraction", "float", description="The atomic fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1."),
        "element": Q("element", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="The symbol of the element, e.g. 'Pb'."),
        "mass": Q("mass", "float", unit="kilogram", description="The (average) mass of the element."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of the element in the system it is contained within. Per definition a positive value less than or equal to 1.")},
        {},
        "Section containing information about the concentration of an element, given by its atomic and mass fraction within the system or material.",
    )

ElementalComposition._m_definition.cls = ElementalComposition


class QuantityDynamic(Section):
    """Contains the values for a quantity at different times."""

    __slots__ = ()
    time: Quantity
    time_start: Quantity
    time_step: Quantity
    _m_definition = D(
        "nomad.datamodel.results.QuantityDynamic",
        {"time": Q("time", "float", unit="second", description="The explicit times at which the values are evaluated. Provide either this or time_step and time_start."),
        "time_start": Q("time_start", "float", unit="second", description="The time at which the evaluation started. Provide either this and time_step or the explicit times."),
        "time_step": Q("time_step", "float", unit="second", description="The time step between successive evaluations. Provide either this and time_start or the explicit times.")},
        {},
        "Contains the values for a quantity at different times.",
    )

QuantityDynamic._m_definition.cls = QuantityDynamic


class EnergyDynamic(QuantityDynamic):
    """Contains energy values evaluated at different times."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.EnergyDynamic",
        {"value": Q("value", "float", unit="joule", description="The energy values.")},
        {},
        "Contains energy values evaluated at different times.",
    )

EnergyDynamic._m_definition.cls = EnergyDynamic


class EnergyFreeHelmholtz(Section):
    """Contains the values of the Helmholtz free energy per atom at constant volume and at different temperatures."""

    __slots__ = ()
    energies: ArchiveReference
    temperatures: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.EnergyFreeHelmholtz",
        {"energies": Q("energies", "reference", description="The Helmholtz free energies per atom at constant volume."),
        "temperatures": Q("temperatures", "reference", description="The temperatures at which Helmholtz free energies are calculated.")},
        {},
        "Contains the values of the Helmholtz free energy per atom at constant volume and at different temperatures.",
    )

EnergyFreeHelmholtz._m_definition.cls = EnergyFreeHelmholtz


class EnergyVolumeCurve(Section):
    """Energy volume curve."""

    __slots__ = ()
    energies_fit: ArchiveReference
    energies_raw: ArchiveReference
    type: str
    volumes: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.EnergyVolumeCurve",
        {"energies_fit": Q("energies_fit", "reference"),
        "energies_raw": Q("energies_raw", "reference"),
        "type": Q("type", "enum", values=('birch_euler', 'birch_lagrange', 'birch_murnaghan', 'mie_gruneisen', 'murnaghan', 'pack_evans_james', 'pourier_tarantola', 'raw', 'tait', 'vinet')),
        "volumes": Q("volumes", "reference")},
        {},
        "Energy volume curve.",
    )

EnergyVolumeCurve._m_definition.cls = EnergyVolumeCurve


class GW(ExcitedStateMethodology):
    """Methodology for a GW calculation."""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad.datamodel.results.GW",
        {"type": Q("type", "enum", values=('G0W0', 'ev-scGW', 'ev-scGW0', 'qp-scGW', 'qp-scGW0', 'scG0W', 'scGW', 'scGW0'), description="GW Hedin's self-consistency cycle:")},
        {},
        "Methodology for a GW calculation.",
    )

GW._m_definition.cls = GW


class GeometryOptimization(Section):
    """Geometry optimization results and settings."""

    __slots__ = ()
    convergence_tolerance_energy_difference: Quantity
    convergence_tolerance_force_maximum: Quantity
    energies: ArchiveReference
    final_displacement_maximum: Quantity
    final_energy_difference: Quantity
    final_force_maximum: Quantity
    system_optimized: ArchiveReference
    trajectory: list[ArchiveReference]
    type: str
    _m_definition = D(
        "nomad.datamodel.results.GeometryOptimization",
        {"convergence_tolerance_energy_difference": Q("convergence_tolerance_energy_difference", "float", unit="joule", description="The input energy difference tolerance criterion."),
        "convergence_tolerance_force_maximum": Q("convergence_tolerance_force_maximum", "float", unit="newton", description="The input maximum net force tolerance criterion."),
        "energies": Q("energies", "reference", description="List of energy_total values gathered from the single configuration calculations that are a part of the optimization trajectory."),
        "final_displacement_maximum": Q("final_displacement_maximum", "float", unit="meter", description="The maximum displacement in the last optimization step with respect to previous."),
        "final_energy_difference": Q("final_energy_difference", "float", unit="joule", description="The difference in the energy_total between the last two steps during optimization."),
        "final_force_maximum": Q("final_force_maximum", "float", unit="newton", description="The maximum net force in the last optimization step."),
        "system_optimized": Q("system_optimized", "reference", description="Contains the optimized geometry that is the result of a geometry optimization."),
        "trajectory": Q("trajectory", "reference", shape=('0..*',), description="List of references to each section_single_configuration_calculation in the optimization trajectory."),
        "type": Q("type", "str")},
        {},
        "Geometry optimization results and settings.",
    )

GeometryOptimization._m_definition.cls = GeometryOptimization


class GreensFunctionsElectronic(Section):
    """Base class for Green's functions information."""

    __slots__ = ()
    chemical_potential: ArchiveReference
    frequencies: ArchiveReference
    greens_function_freq: ArchiveReference
    greens_function_iw: ArchiveReference
    greens_function_tau: ArchiveReference
    hybridization_function_freq: ArchiveReference
    label: str
    matsubara_freq: ArchiveReference
    orbital_occupations: ArchiveReference
    quasiparticle_weights: ArchiveReference
    self_energy_freq: ArchiveReference
    self_energy_iw: ArchiveReference
    tau: ArchiveReference
    type: str
    _m_definition = D(
        "nomad.datamodel.results.GreensFunctionsElectronic",
        {"chemical_potential": Q("chemical_potential", "reference", description="Chemical potential."),
        "frequencies": Q("frequencies", "reference", description="Array containing the set of discrete real frequencies."),
        "greens_function_freq": Q("greens_function_freq", "reference", description="Green's function values in real frequencies."),
        "greens_function_iw": Q("greens_function_iw", "reference", description="Green's functions values in imaginary (Matsubara) frequencies."),
        "greens_function_tau": Q("greens_function_tau", "reference", description="Green's functions values in imaginary times."),
        "hybridization_function_freq": Q("hybridization_function_freq", "reference", description="Hybridization function values in real frequencies."),
        "label": Q("label", "str", description="Label to identify the Greens functions data, e.g. the method employed."),
        "matsubara_freq": Q("matsubara_freq", "reference", description="Array containing the set of discrete imaginary (Matsubara) frequencies."),
        "orbital_occupations": Q("orbital_occupations", "reference", description="Orbital occupation per correlated atom in the unit cell and per spin."),
        "quasiparticle_weights": Q("quasiparticle_weights", "reference", description="Quasiparticle weights of each orbital per site and spin. Calculated from: Z = inv(1.0 - d [Re Sigma] / dw at w=0) it takes values ∈ [0.0, 1.0], being Z=1 non-correlated, and Z=0 in a Mott state."),
        "self_energy_freq": Q("self_energy_freq", "reference", description="Self-energy values in real frequencies."),
        "self_energy_iw": Q("self_energy_iw", "reference", description="Self-energy values in imaginary (Matsubara) frequencies."),
        "tau": Q("tau", "reference", description="Array containing the set of discrete imaginary times."),
        "type": Q("type", "enum", values=('impurity', 'lattice'), description="Type of Green's function calculated from the mapping of the Hubbard-Kanamori model into the Anderson impurity model. These calculations are converged if both types of Green's functions converge to each other (G_impurity == G_lattice).")},
        {},
        "Base class for Green's functions information.",
    )

GreensFunctionsElectronic._m_definition.cls = GreensFunctionsElectronic


class HeatCapacityConstantVolume(Section):
    """Contains the values of the specific (per mass) and isochoric (constant volume) heat capacity at different temperatures."""

    __slots__ = ()
    heat_capacities: ArchiveReference
    temperatures: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.HeatCapacityConstantVolume",
        {"heat_capacities": Q("heat_capacities", "reference", description="Specific heat capacity values at constant volume."),
        "temperatures": Q("temperatures", "reference", description="The temperatures at which heat capacities are calculated.")},
        {},
        "Contains the values of the specific (per mass) and isochoric (constant volume) heat capacity at different temperatures.",
    )

HeatCapacityConstantVolume._m_definition.cls = HeatCapacityConstantVolume


class HubbardKanamoriModel(Section):
    """Setup of the Hubbard model used in DFT+U"""

    __slots__ = ()
    atom_label: str
    double_counting_correction: str
    j: Quantity
    orbital: str
    u: Quantity
    u_effective: Quantity
    _m_definition = D(
        "nomad.datamodel.results.HubbardKanamoriModel",
        {"atom_label": Q("atom_label", "str", description="String used to identify the atoms of this kind. This should correspond to the atom labels of the configuration. It is possible for one atom kind to have multiple labels (in order to allow two atoms of the same kind to have two…"),
        "double_counting_correction": Q("double_counting_correction", "str", description="Name of the double counting correction algorithm applied."),
        "j": Q("j", "float", unit="joule", description="Value of the exchange interaction. In rotational invariant systems, j = jh."),
        "orbital": Q("orbital", "str", description="Orbital label corresponding to the Hubbard model. The typical orbitals with strong Hubbard interactions have partially filled '3d', '4d' and '4f' orbitals."),
        "u": Q("u", "float", unit="joule", description="Value of the (intraorbital) Hubbard interaction"),
        "u_effective": Q("u_effective", "float", unit="joule", description="Value of the effective U parameter (u - j).")},
        {},
        "Setup of the Hubbard model used in DFT+U",
    )

HubbardKanamoriModel._m_definition.cls = HubbardKanamoriModel


class LatticeParameters(Section):
    """Lattice parameters of a cell."""

    __slots__ = ()
    a: Quantity
    alpha: Quantity
    b: Quantity
    beta: Quantity
    c: Quantity
    gamma: Quantity
    _m_definition = D(
        "nomad.datamodel.results.LatticeParameters",
        {"a": Q("a", "float", unit="meter", description="Length of the first basis vector."),
        "alpha": Q("alpha", "float", unit="radian", description="Angle between second and third basis vector."),
        "b": Q("b", "float", unit="meter", description="Length of the second basis vector."),
        "beta": Q("beta", "float", unit="radian", description="Angle between first and third basis vector."),
        "c": Q("c", "float", unit="meter", description="Length of the third basis vector."),
        "gamma": Q("gamma", "float", unit="radian", description="Angle between first and second basis vector.")},
        {},
        "Lattice parameters of a cell.",
    )

LatticeParameters._m_definition.cls = LatticeParameters


class MDPropertySection(_metainfo_common.PropertySection):
    """Base class for referring to molecular dynamics properties."""

    __slots__ = ()
    provenance: MDProvenance
    _m_definition = D(
        "nomad.datamodel.results.MDPropertySection",
        {},
        {"provenance": S("provenance", "nomad.datamodel.results.MDProvenance", False)},
        "Base class for referring to molecular dynamics properties.",
    )

MDPropertySection._m_definition.cls = MDPropertySection


class MDProvenance(_metainfo_common.ProvenanceTracker):
    """Contains provenance information for properties derived from molecular dynamics simulations."""

    __slots__ = ()
    molecular_dynamics: MolecularDynamics
    _m_definition = D(
        "nomad.datamodel.results.MDProvenance",
        {},
        {"molecular_dynamics": S("molecular_dynamics", "nomad.datamodel.results.MolecularDynamics", False)},
        "Contains provenance information for properties derived from molecular dynamics simulations.",
    )

MDProvenance._m_definition.cls = MDProvenance


class MagneticProperties(Section):
    """Magnetic properties."""

    __slots__ = ()
    magnetic_shielding: SectionList
    magnetic_susceptibility: SectionList
    spin_spin_coupling: SectionList
    _m_definition = D(
        "nomad.datamodel.results.MagneticProperties",
        {},
        {"magnetic_shielding": S("magnetic_shielding", "nomad.datamodel.results.MagneticShielding", True),
        "magnetic_susceptibility": S("magnetic_susceptibility", "nomad.datamodel.results.MagneticSusceptibility", True),
        "spin_spin_coupling": S("spin_spin_coupling", "nomad.datamodel.results.SpinSpinCoupling", True)},
        "Magnetic properties.",
    )

MagneticProperties._m_definition.cls = MagneticProperties


class MagneticShielding(Section):
    """Base class for the atomic magnetic shielding information."""

    __slots__ = ()
    value: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.MagneticShielding",
        {"value": Q("value", "reference")},
        {},
        "Base class for the atomic magnetic shielding information.",
    )

MagneticShielding._m_definition.cls = MagneticShielding


class SourceInformation(Section):
    """Base class used to easy identification of a property obtained from an experimental setup or from performing a computational simulation."""

    __slots__ = ()
    source: str
    _m_definition = D(
        "nomad.datamodel.results.SourceInformation",
        {"source": Q("source", "enum", values=('experiment', 'simulation'), description="Identifier for the source of the data: 'experiment' or 'simulation'.")},
        {},
        "Base class used to easy identification of a property obtained from an experimental setup or from performing a computational simulation.",
    )

SourceInformation._m_definition.cls = SourceInformation


class MagneticSusceptibility(SourceInformation):
    """Base class for the magnetic susceptibility information."""

    __slots__ = ()
    scale_dimension: str
    value: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.MagneticSusceptibility",
        {"scale_dimension": Q("scale_dimension", "enum", values=('macroscopic', 'microscopic'), description="Identifier of the scale dimension of the magnetic susceptibility tensor."),
        "value": Q("value", "reference")},
        {},
        "Base class for the magnetic susceptibility information.",
    )

MagneticSusceptibility._m_definition.cls = MagneticSusceptibility


class Material(Section):
    """Section containing information on the material composition and structure."""

    __slots__ = ()
    building_block: str
    chemical_formula_anonymous: str
    chemical_formula_descriptive: str
    chemical_formula_hill: str
    chemical_formula_iupac: str
    chemical_formula_reduced: str
    chemical_formula_reduced_fragments: list[str]
    compound_type: list[str]
    dimensionality: str
    elements: list[str]
    elements_exclusive: str
    functional_type: list[str]
    material_id: str
    material_name: str
    n_elements: int
    structural_type: str
    elemental_composition: SectionList
    symmetry: Symmetry
    topology: SectionList
    _m_definition = D(
        "nomad.datamodel.results.Material",
        {"building_block": Q("building_block", "enum", values=('2D material', 'molecule', 'monomer', 'surface'), description="More exact classification for this system, i.e. the type of \"building block\" it represents."),
        "chemical_formula_anonymous": Q("chemical_formula_anonymous", "str", description="Formula with the elements ordered by their reduced integer chemical proportion number, and the chemical species replaced by alphabetically ordered letters. The proportion number is omitted if it is 1. E.g. H2O becomes A2B and H2O2…"),
        "chemical_formula_descriptive": Q("chemical_formula_descriptive", "str", description="The chemical formula for a structure as a string in a form chosen by the API implementation."),
        "chemical_formula_hill": Q("chemical_formula_hill", "str", description="The chemical formula for a structure in Hill form with element symbols followed by non-reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "chemical_formula_iupac": Q("chemical_formula_iupac", "str", description="Formula where the elements are ordered using a formal list loosely based on electronegativity as defined in the IUPAC nomenclature of inorganic chemistry (2005). Contains reduced integer chemical proportion numbers where the proportion…"),
        "chemical_formula_reduced": Q("chemical_formula_reduced", "str", description="Alphabetically sorted chemical formula with reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "chemical_formula_reduced_fragments": Q("chemical_formula_reduced_fragments", "str", shape=('*',), description="Alphabetically sorted chemical formula with reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "compound_type": Q("compound_type", "str", shape=('0..*',), description="Classification based on the chemical formula."),
        "dimensionality": Q("dimensionality", "enum", values=('0D', '1D', '2D', '3D'), description="Dimensionality of the system. For atomistic systems this is automatically evaluated by using the topology-scaling algorithm: https://doi.org/10.1103/PhysRevLett.118.106101."),
        "elements": Q("elements", "enum", shape=('0..*',), values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'X', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="Names of the different elements present in the structure."),
        "elements_exclusive": Q("elements_exclusive", "str", description="String containing the chemical elements in alphabetical order and separated by a single whitespace. This quantity can be used for exclusive element searches where you want to find entries/materials with only certain given elements."),
        "functional_type": Q("functional_type", "str", shape=('0..*',), description="Classification based on the functional properties."),
        "material_id": Q("material_id", "str", description="A fixed length, unique material identifier in the form of a hash digest."),
        "material_name": Q("material_name", "str", description="Meaningful names for this a material if any can be assigned."),
        "n_elements": Q("n_elements", "int", description="Number of different elements in the structure as an integer."),
        "structural_type": Q("structural_type", "enum", values=('1D', '2D', 'atom', 'bulk', 'molecule / cluster', 'not processed', 'surface', 'unavailable'), description="Structural class determined from the atomic structure.")},
        {"elemental_composition": S("elemental_composition", "nomad.datamodel.results.ElementalComposition", True),
        "symmetry": S("symmetry", "nomad.datamodel.results.Symmetry", False),
        "topology": S("topology", "nomad.datamodel.results.System", True)},
        "Section containing information on the material composition and structure.",
    )

Material._m_definition.cls = Material


class MeanSquaredDisplacement(MDPropertySection):
    """Mean Squared Displacements."""

    __slots__ = ()
    diffusion_constant_error_type: str
    diffusion_constant_errors: list[float]
    diffusion_constant_value: Quantity
    direction: str
    error_type: str
    errors: list[float]
    label: str
    n_times: int
    times: Quantity
    type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.MeanSquaredDisplacement",
        {"diffusion_constant_error_type": Q("diffusion_constant_error_type", "str", description="Describes the type of error reported for this observable."),
        "diffusion_constant_errors": Q("diffusion_constant_errors", "float", shape=('*',), description="Error associated with the determination of the property."),
        "diffusion_constant_value": Q("diffusion_constant_value", "float", unit="meter ** 2 / second", description="Values of the diffusion constants."),
        "direction": Q("direction", "enum", values=('x', 'xy', 'xyz', 'xz', 'y', 'yz', 'z'), description="Describes the direction in which the correlation function was calculated."),
        "error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the msds."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property."),
        "n_times": Q("n_times", "int", description="Number of times windows for the calculation of the correlation function."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the msds."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level."),
        "value": Q("value", "float", unit="meter ** 2", shape=('n_times',), description="Mean squared displacement values.")},
        {},
        "Mean Squared Displacements.",
    )

MeanSquaredDisplacement._m_definition.cls = MeanSquaredDisplacement


class MeasurementMethod(Section):
    """Contains method details for a measurement entry."""

    __slots__ = ()
    xrd: XRDMethod
    _m_definition = D(
        "nomad.datamodel.results.MeasurementMethod",
        {},
        {"xrd": S("xrd", "nomad.datamodel.results.XRDMethod", False)},
        "Contains method details for a measurement entry.",
    )

MeasurementMethod._m_definition.cls = MeasurementMethod


class MechanicalProperties(Section):
    """Mechanical properties."""

    __slots__ = ()
    bulk_modulus: SectionList
    energy_volume_curve: SectionList
    shear_modulus: SectionList
    _m_definition = D(
        "nomad.datamodel.results.MechanicalProperties",
        {},
        {"bulk_modulus": S("bulk_modulus", "nomad.datamodel.results.BulkModulus", True),
        "energy_volume_curve": S("energy_volume_curve", "nomad.datamodel.results.EnergyVolumeCurve", True),
        "shear_modulus": S("shear_modulus", "nomad.datamodel.results.ShearModulus", True)},
        "Mechanical properties.",
    )

MechanicalProperties._m_definition.cls = MechanicalProperties


class Method(Section):
    """Contains a summary of the methodology that has been used in this entry. This methodology applies to all of the reported properties and determines the result of a single energy evalution. The individual properties may be further…"""

    __slots__ = ()
    equation_of_state_id: str
    method_id: str
    method_name: str
    parameter_variation_id: str
    workflow_name: str
    measurement: MeasurementMethod
    simulation: Simulation
    _m_definition = D(
        "nomad.datamodel.results.Method",
        {"equation_of_state_id": Q("equation_of_state_id", "str", description="Identifier that can be used to group entries within an equation of state calculation. Only available for a subset of entries for which the structure and methodology have been identified with precision."),
        "method_id": Q("method_id", "str", description="Identifier for the used method. Only available for a subset of entries for which the methodology has been identified with precision."),
        "method_name": Q("method_name", "enum", values=('BSE', 'CoreHole', 'DFT', 'DMFT', 'EELS', 'GW', 'NMR', 'TB', 'XPS', 'XRD', 'kMC', 'quantum cms', 'unavailable'), description="Common name for the used method."),
        "parameter_variation_id": Q("parameter_variation_id", "str", description="Identifier that can be used to group entries that target the same structure but with varying parameter settings. Only available for a subset of entries for which the structure and methodology have been identified with precision."),
        "workflow_name": Q("workflow_name", "str")},
        {"measurement": S("measurement", "nomad.datamodel.results.MeasurementMethod", False),
        "simulation": S("simulation", "nomad.datamodel.results.Simulation", False)},
        "Contains a summary of the methodology that has been used in this entry. This methodology applies to all of the reported properties and determines the result of a single energy evalution. The individual properties may be further…",
    )

Method._m_definition.cls = Method


class MolecularDynamics(Section):
    """Methodology for molecular dynamics."""

    __slots__ = ()
    ensemble_type: str
    time_step: Quantity
    _m_definition = D(
        "nomad.datamodel.results.MolecularDynamics",
        {"ensemble_type": Q("ensemble_type", "enum", values=('NPH', 'NPT', 'NVE', 'NVT'), description="The type of thermodynamic ensemble that was simulated."),
        "time_step": Q("time_step", "float", unit="second", description="The timestep at which the numerical integration is performed.")},
        {},
        "Methodology for molecular dynamics.",
    )

MolecularDynamics._m_definition.cls = MolecularDynamics


class OptoelectronicProperties(Section):
    """Optoelectronic properties."""

    __slots__ = ()
    solar_cell: SolarCell
    _m_definition = D(
        "nomad.datamodel.results.OptoelectronicProperties",
        {},
        {"solar_cell": S("solar_cell", "nomad.datamodel.results.SolarCell", False)},
        "Optoelectronic properties.",
    )

OptoelectronicProperties._m_definition.cls = OptoelectronicProperties


class Precision(Section):
    """Contains parameters for controlling or evaluating the convergence of the electronic structure."""

    __slots__ = ()
    apw_cutoff: float
    basis_set: str
    k_line_density: Quantity
    native_tier: str
    planewave_cutoff: Quantity
    _m_definition = D(
        "nomad.datamodel.results.Precision",
        {"apw_cutoff": Q("apw_cutoff", "float", description="The spherical cutoff parameter for the interstitial plane waves in the LAPW family. This cutoff is unitless, referring to the product of the smallest muffin-tin radius and the length of the cutoff reciprocal vector ($r_{MT} * |K_{cut}|$)."),
        "basis_set": Q("basis_set", "enum", values=('(L)APW', '(L)APW+lo', 'APW', 'APW+lo', 'LAPW', 'LAPW+lo', 'atom-centered orbitals', 'gaussians + plane waves', 'not processed', 'plane waves', 'real-space grid', 'support functions', 'unavailable'), description="The type of basis set used by the program."),
        "k_line_density": Q("k_line_density", "float", unit="meter", description="Amount of sampled k-points per unit reciprocal length along each axis. Contains the least precise density out of all axes. Should only be compared between calulations of similar dimensionality."),
        "native_tier": Q("native_tier", "str", description="The code-specific tag indicating the precision used for the basis set and meshes of numerical routines."),
        "planewave_cutoff": Q("planewave_cutoff", "float", unit="joule", description="Spherical cutoff in reciprocal space for a plane-wave basis set. It is the energy of the highest plane-wave ($\\frac{\\hbar^2|k+G|^2}{2m_e}$) included in the basis set.")},
        {},
        "Contains parameters for controlling or evaluating the convergence of the electronic structure.",
    )

Precision._m_definition.cls = Precision


class PressureDynamic(QuantityDynamic):
    """Contains pressure values evaluated at different times."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.PressureDynamic",
        {"value": Q("value", "float", unit="pascal", description="The pressure values.")},
        {},
        "Contains pressure values evaluated at different times.",
    )

PressureDynamic._m_definition.cls = PressureDynamic


class Reagent(Section):
    """A participant in a catalytic reaction"""

    __slots__ = ()
    mole_fraction_in: list[float]
    mole_fraction_out: list[float]
    name: str
    _m_definition = D(
        "nomad.datamodel.results.Reagent",
        {"mole_fraction_in": Q("mole_fraction_in", "float", shape=('*',), description="Amount fraction or mole fraction of the reagent in the initial reaction mixture. Should be a value between 0 and 1."),
        "mole_fraction_out": Q("mole_fraction_out", "float", shape=('*',), description="Amount or mole fraction of the reagent after passing the reactor or at a specified reaction time. Should be a value between 0 and 1."),
        "name": Q("name", "str", description="IUPAC name of the reagent.")},
        {},
        "A participant in a catalytic reaction",
    )

Reagent._m_definition.cls = Reagent


class Product(Reagent):
    """A product of a catalytic reaction. A product here is usually identified by having a selectivity, or a fraction_out but no/zero fraction_in."""

    __slots__ = ()
    faradaic_efficiency: list[float]
    name: str
    selectivity: list[float]
    space_time_yield: Quantity
    _m_definition = D(
        "nomad.datamodel.results.Product",
        {"faradaic_efficiency": Q("faradaic_efficiency", "float", shape=('*',), description="In an electrochemical reaction, the faradaic efficiency is the ratio of the collected product to the theoretical amount of product that could be produced from the charge passed through the cell, in %."),
        "name": Q("name", "str", description="Name of the product, preferably the IUPAC name."),
        "selectivity": Q("selectivity", "float", shape=('*',), description="Selectivity of the product, in %."),
        "space_time_yield": Q("space_time_yield", "float", unit="1 / second", shape=('*',), description="Space-time-yield of the product, in mass product per mass catalyst per time.")},
        {},
        "A product of a catalytic reaction. A product here is usually identified by having a selectivity, or a fraction_out but no/zero fraction_in.",
    )

Product._m_definition.cls = Product


class Properties(Section):
    """Contains the physical properties that have been calculated or used in this entry."""

    __slots__ = ()
    available_properties: list[str]
    n_calculations: int
    catalytic: CatalyticProperties
    dynamical: DynamicalProperties
    electronic: ElectronicProperties
    geometry_optimization: GeometryOptimization
    magnetic: MagneticProperties
    mechanical: MechanicalProperties
    optoelectronic: OptoelectronicProperties
    spectroscopic: SpectroscopicProperties
    structural: StructuralProperties
    structures: Structures
    thermodynamic: ThermodynamicProperties
    vibrational: VibrationalProperties
    _m_definition = D(
        "nomad.datamodel.results.Properties",
        {"available_properties": Q("available_properties", "str", shape=('0..*',), description="Subset of the property names that are present in this entry."),
        "n_calculations": Q("n_calculations", "int", description="The number of performed single configuration calculations.'")},
        {"catalytic": S("catalytic", "nomad.datamodel.results.CatalyticProperties", False),
        "dynamical": S("dynamical", "nomad.datamodel.results.DynamicalProperties", False),
        "electronic": S("electronic", "nomad.datamodel.results.ElectronicProperties", False),
        "geometry_optimization": S("geometry_optimization", "nomad.datamodel.results.GeometryOptimization", False),
        "magnetic": S("magnetic", "nomad.datamodel.results.MagneticProperties", False),
        "mechanical": S("mechanical", "nomad.datamodel.results.MechanicalProperties", False),
        "optoelectronic": S("optoelectronic", "nomad.datamodel.results.OptoelectronicProperties", False),
        "spectroscopic": S("spectroscopic", "nomad.datamodel.results.SpectroscopicProperties", False),
        "structural": S("structural", "nomad.datamodel.results.StructuralProperties", False),
        "structures": S("structures", "nomad.datamodel.results.Structures", False),
        "thermodynamic": S("thermodynamic", "nomad.datamodel.results.ThermodynamicProperties", False),
        "vibrational": S("vibrational", "nomad.datamodel.results.VibrationalProperties", False)},
        "Contains the physical properties that have been calculated or used in this entry.",
    )

Properties._m_definition.cls = Properties


class QuantumCMS(Section):
    """NOMAD section ``nomad.datamodel.results.QuantumCMS``."""

    __slots__ = ()
    computation_datetime: datetime
    number_of_shots: int
    quantum_computer_system: str
    quantum_computing_libraries: list[str]
    quantum_volume: int
    transformation: str
    quantum_circuit: QuantumCircuit
    _m_definition = D(
        "nomad.datamodel.results.QuantumCMS",
        {"computation_datetime": Q("computation_datetime", "datetime"),
        "number_of_shots": Q("number_of_shots", "int"),
        "quantum_computer_system": Q("quantum_computer_system", "str"),
        "quantum_computing_libraries": Q("quantum_computing_libraries", "str", shape=('0..*',)),
        "quantum_volume": Q("quantum_volume", "int"),
        "transformation": Q("transformation", "str")},
        {"quantum_circuit": S("quantum_circuit", "nomad.datamodel.results.QuantumCircuit", False)},
        "",
    )

QuantumCMS._m_definition.cls = QuantumCMS


class QuantumCircuit(Section):
    """NOMAD section ``nomad.datamodel.results.QuantumCircuit``."""

    __slots__ = ()
    number_of_registers: int
    processors: list[str]
    simulated: bool
    _m_definition = D(
        "nomad.datamodel.results.QuantumCircuit",
        {"number_of_registers": Q("number_of_registers", "int"),
        "processors": Q("processors", "str", shape=('0..*',)),
        "simulated": Q("simulated", "bool")},
        {},
        "",
    )

QuantumCircuit._m_definition.cls = QuantumCircuit


class RadialDistributionFunction(MDPropertySection):
    """Radial distribution function."""

    __slots__ = ()
    bins: Quantity
    frame_end: int
    frame_start: int
    label: str
    n_bins: int
    type: str
    value: list[float]
    _m_definition = D(
        "nomad.datamodel.results.RadialDistributionFunction",
        {"bins": Q("bins", "float", unit="meter", shape=('n_bins',), description="Distances along which the rdf was calculated."),
        "frame_end": Q("frame_end", "int", description="Trajectory frame number where the ensemble averaging ends."),
        "frame_start": Q("frame_start", "int", description="Trajectory frame number where the ensemble averaging starts."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property."),
        "n_bins": Q("n_bins", "int", description="Number of bins."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level."),
        "value": Q("value", "float", shape=('n_bins',), description="Values of the property.")},
        {},
        "Radial distribution function.",
    )

RadialDistributionFunction._m_definition.cls = RadialDistributionFunction


class RadiusOfGyration(QuantityDynamic, MDPropertySection):
    """Contains Radius of Gyration values as a trajectory."""

    __slots__ = ()
    atomsgroup_ref: list[ArchiveReference]
    kind: str
    label: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.RadiusOfGyration",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the molecule for which Rg was calculated."),
        "kind": Q("kind", "str", description="Kind of the quantity."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property."),
        "value": Q("value", "float", unit="meter", description="Value of Rg.")},
        {},
        "Contains Radius of Gyration values as a trajectory.",
    )

RadiusOfGyration._m_definition.cls = RadiusOfGyration


class Rate(Section):
    """Section bundling multiple representations of catalytic reaction rates."""

    __slots__ = ()
    name: str
    rate: Quantity
    reaction_rate: Quantity
    specific_mass_rate: Quantity
    specific_surface_area_rate: Quantity
    turnover_frequency: Quantity
    _m_definition = D(
        "nomad.datamodel.results.Rate",
        {"name": Q("name", "str", description="IUPAC name of the reagent whose rate is captured."),
        "rate": Q("rate", "float", unit="1 / second", shape=('*',), description="The rate calculated from the mass of reactant or product converted/produced, per total catalyst mass per time."),
        "reaction_rate": Q("reaction_rate", "float", unit="mole / gram / second", shape=('*',), description="The rate of the number of reactant or product molecules converted/produced, per mass of total catalyst, per time."),
        "specific_mass_rate": Q("specific_mass_rate", "float", unit="mole / gram / second", shape=('*',), description="The specific rate of the reactant, per mass of active catalyst component (e.g. metal)."),
        "specific_surface_area_rate": Q("specific_surface_area_rate", "float", unit="mole / meter ** 2 / second", shape=('*',), description="The specific rate of the reactant, per surface area of active catalyst."),
        "turnover_frequency": Q("turnover_frequency", "float", unit="1 / second", shape=('*',), description="The turnover frequency, calculated from mol of reactant or product per number of sites over time.")},
        {},
        "Section bundling multiple representations of catalytic reaction rates.",
    )

Rate._m_definition.cls = Rate


class Reactant(Reagent):
    """A reactant in a catalytic test reaction. A reactant is identified by having a conversion."""

    __slots__ = ()
    conversion: list[float]
    _m_definition = D(
        "nomad.datamodel.results.Reactant",
        {"conversion": Q("conversion", "float", shape=('*',), description="A dimensionless quantity describing the consumption of a reactant in a chemical reaction, in %.")},
        {},
        "A reactant in a catalytic test reaction. A reactant is identified by having a conversion.",
    )

Reactant._m_definition.cls = Reactant


class Reaction(Section):
    """A collection of specifications and properties of a full catalytic reaction. This may include reaction conditions, results and mechanistic aspects of a reaction."""

    __slots__ = ()
    name: str
    type: list[str]
    products: SectionList
    rates: SectionList
    reactants: SectionList
    reaction_conditions: ReactionConditions
    reaction_mechanism: SectionList
    _m_definition = D(
        "nomad.datamodel.results.Reaction",
        {"name": Q("name", "str", description="Name of the catalytic test reaction."),
        "type": Q("type", "str", shape=('*',), description="Classification of the catalytic process as thermal, electrochemical, photo- or photoelectrochemical catalysis. Furthermore added classification grouping reactions according to common conditions or reactants such as oxidation,…")},
        {"products": S("products", "nomad.datamodel.results.Product", True),
        "rates": S("rates", "nomad.datamodel.results.Rate", True),
        "reactants": S("reactants", "nomad.datamodel.results.Reactant", True),
        "reaction_conditions": S("reaction_conditions", "nomad.datamodel.results.ReactionConditions", False),
        "reaction_mechanism": S("reaction_mechanism", "nomad.datamodel.results.ReactionStep", True)},
        "A collection of specifications and properties of a full catalytic reaction. This may include reaction conditions, results and mechanistic aspects of a reaction.",
    )

Reaction._m_definition.cls = Reaction


class ReactionConditions(Section):
    """Conditions under which a catalytic test reaction was performed."""

    __slots__ = ()
    current_density: Quantity
    electrical_potential: Quantity
    flow_rate: Quantity
    gas_hourly_space_velocity: Quantity
    pressure: Quantity
    temperature: Quantity
    time_on_stream: Quantity
    weight_hourly_space_velocity: Quantity
    _m_definition = D(
        "nomad.datamodel.results.ReactionConditions",
        {"current_density": Q("current_density", "float", unit="ampere / meter ** 2", shape=('*',), description="The current density in an electrochemical reaction."),
        "electrical_potential": Q("electrical_potential", "float", unit="volt", shape=('*',), description="The voltage applied or measured in an electrochemical reaction."),
        "flow_rate": Q("flow_rate", "float", unit="meter ** 3 / second", shape=('*',), description="The volumetric gas flow in volume per time."),
        "gas_hourly_space_velocity": Q("gas_hourly_space_velocity", "float", unit="1 / second", shape=('*',), description="The gas hourly space velocity in 1/time (gas flow per catalyst volume)."),
        "pressure": Q("pressure", "float", unit="pascal", shape=('*',), description="The pressure during the catalytic test reaction."),
        "temperature": Q("temperature", "float", unit="kelvin", shape=('*',), description="The reaction temperature(s) in the catalytic reactor during a chemical reaction."),
        "time_on_stream": Q("time_on_stream", "float", unit="second", shape=('*',), description="The time since starting the catalytic reaction, can be time on stream of the catalyst in a flow reactor or the reaction time of a batch reaction."),
        "weight_hourly_space_velocity": Q("weight_hourly_space_velocity", "float", unit="milliliter / gram / second", shape=('*',), description="The weight hourly space velocity in 1/time (gas flow per catalyst mass).")},
        {},
        "Conditions under which a catalytic test reaction was performed.",
    )

ReactionConditions._m_definition.cls = ReactionConditions


class ReactionStep(Section):
    """Properties of single steps of a catalytic reaction mechanism."""

    __slots__ = ()
    activation_energy: Quantity
    final_states: list[str]
    initial_states: list[str]
    reaction_enthalpy: Quantity
    _m_definition = D(
        "nomad.datamodel.results.ReactionStep",
        {"activation_energy": Q("activation_energy", "float", unit="joule", description="The (apparent) activation energy of the catalyzed reaction or reaction step."),
        "final_states": Q("final_states", "str", shape=('*',), description="The names of products of the reaction or elementary step."),
        "initial_states": Q("initial_states", "str", shape=('*',), description="The names of reactants of the reaction or elementary step."),
        "reaction_enthalpy": Q("reaction_enthalpy", "float", unit="joule", description="The reaction enthalpy of the reaction or reaction step.")},
        {},
        "Properties of single steps of a catalytic reaction mechanism.",
    )

ReactionStep._m_definition.cls = ReactionStep


class Relation(Section):
    """Contains information about the relation between two different systems."""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad.datamodel.results.Relation",
        {"type": Q("type", "enum", values=('conventional_cell', 'group', 'primitive_cell', 'root', 'subsystem'), description="The type of relation between a system and it's parent.")},
        {},
        "Contains information about the relation between two different systems.",
    )

Relation._m_definition.cls = Relation


class Results(Section):
    """Contains a summary of the entry contents."""

    __slots__ = ()
    eln: ELN
    material: Material
    method: Method
    properties: Properties
    _m_definition = D(
        "nomad.datamodel.results.Results",
        {},
        {"eln": S("eln", "nomad.datamodel.results.ELN", False),
        "material": S("material", "nomad.datamodel.results.Material", False),
        "method": S("method", "nomad.datamodel.results.Method", False),
        "properties": S("properties", "nomad.datamodel.results.Properties", False)},
        "Contains a summary of the entry contents.",
    )

Results._m_definition.cls = Results


class ShearModulus(Section):
    """Contains shear modulus values calculated with different methodologies."""

    __slots__ = ()
    type: str
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.ShearModulus",
        {"type": Q("type", "enum", values=('reuss_average', 'voigt_average', 'voigt_reuss_hill_average'), description="Describes the methodology for obtaining the value."),
        "value": Q("value", "float", unit="pascal", description="Shear modulus value.")},
        {},
        "Contains shear modulus values calculated with different methodologies.",
    )

ShearModulus._m_definition.cls = ShearModulus


class Simulation(Section):
    """Contains method details for a simulation entry."""

    __slots__ = ()
    program_name: str
    program_version: str
    program_version_internal: str
    bse: BSE
    dft: DFT
    dmft: DMFT
    gw: GW
    precision: Precision
    quantum_cms: QuantumCMS
    tb: TB
    _m_definition = D(
        "nomad.datamodel.results.Simulation",
        {"program_name": Q("program_name", "str", description="The name of the used program."),
        "program_version": Q("program_version", "str", description="The version of the used program."),
        "program_version_internal": Q("program_version_internal", "str", description="The version tag used internally by the development team.")},
        {"bse": S("bse", "nomad.datamodel.results.BSE", False),
        "dft": S("dft", "nomad.datamodel.results.DFT", False),
        "dmft": S("dmft", "nomad.datamodel.results.DMFT", False),
        "gw": S("gw", "nomad.datamodel.results.GW", False),
        "precision": S("precision", "nomad.datamodel.results.Precision", False),
        "quantum_cms": S("quantum_cms", "nomad.datamodel.results.QuantumCMS", False),
        "tb": S("tb", "nomad.datamodel.results.TB", False)},
        "Contains method details for a simulation entry.",
    )

Simulation._m_definition.cls = Simulation


class SolarCell(Section):
    """Properties of solar cells."""

    __slots__ = ()
    absorber: list[str]
    absorber_fabrication: list[str]
    back_contact: list[str]
    device_architecture: str
    device_area: Quantity
    device_stack: list[str]
    efficiency: float
    electron_transport_layer: list[str]
    fill_factor: float
    hole_transport_layer: list[str]
    illumination_intensity: Quantity
    open_circuit_voltage: Quantity
    short_circuit_current_density: Quantity
    substrate: list[str]
    _m_definition = D(
        "nomad.datamodel.results.SolarCell",
        {"absorber": Q("absorber", "str", shape=('0..*',), description="Absorber layers used in the solar cell."),
        "absorber_fabrication": Q("absorber_fabrication", "str", shape=('0..*',), description="Technique describing the fabrication of the absorber layer. Examples are: `Spin-coating`, `Evaporation`, `Doctor blading`, ..."),
        "back_contact": Q("back_contact", "str", shape=('0..*',), description="Back contact layers used in the solar cell."),
        "device_architecture": Q("device_architecture", "str", description="Device architecture of the solar cell. Examples are: `pn-Heterojunction`, `pin`, `nip`, ..."),
        "device_area": Q("device_area", "float", unit="meter ** 2", description="The total area of the cell during IV and stability measurements under illumination."),
        "device_stack": Q("device_stack", "str", shape=('0..*',), description="Layers of the entire device."),
        "efficiency": Q("efficiency", "float", description="Power conversion effciency of a solar cell in percentage %."),
        "electron_transport_layer": Q("electron_transport_layer", "str", shape=('0..*',), description="Electron selective contact layers used in the solar cell."),
        "fill_factor": Q("fill_factor", "float", description="Fill factor of a solar cell in absolute values (from 0 to 1)."),
        "hole_transport_layer": Q("hole_transport_layer", "str", shape=('0..*',), description="Hole selective contact layers used in the solar cell."),
        "illumination_intensity": Q("illumination_intensity", "float", unit="watt / meter ** 2", description="The light intensity during the IV measurement."),
        "open_circuit_voltage": Q("open_circuit_voltage", "float", unit="volt", description="Open circuit voltage of a solar cell."),
        "short_circuit_current_density": Q("short_circuit_current_density", "float", unit="ampere / meter ** 2", description="Short circuit current density of a solar cell."),
        "substrate": Q("substrate", "str", shape=('0..*',), description="Substrate layers used in the solar cell.")},
        {},
        "Properties of solar cells.",
    )

SolarCell._m_definition.cls = SolarCell


class Spectra(Section):
    """Base class for Spectra calculation information as obtained from an experiment or a computation."""

    __slots__ = ()
    energies: Quantity
    intensities: list[float]
    intensities_units: str
    label: str
    n_energies: int
    type: str
    provenance: SpectraProvenance
    _m_definition = D(
        "nomad.datamodel.results.Spectra",
        {"energies": Q("energies", "float", unit="joule", shape=('n_energies',), description="Excitation energies for which the spectra is obtained."),
        "intensities": Q("intensities", "float", shape=('n_energies',), description="Intensitites obtained at each excitation energy. This can be computationally calculated, or electron counts coming from an experiment. In arbitrary units."),
        "intensities_units": Q("intensities_units", "str", description="Units in which the intensities of the spectra are returned. It can be `F/m` as for the dielectric constant, or `counts` for the data of a CCD device."),
        "label": Q("label", "enum", values=('computation', 'experiment'), description="Identifier for the source of the spectra data, either 'computation' or 'experiment'."),
        "n_energies": Q("n_energies", "int", description="Number of excitation energies."),
        "type": Q("type", "enum", values=('EELS', 'EXAFS', 'RXIS', 'XANES', 'XAS', 'XES', 'XPS', 'unavailable'), description="Identifier for the methodology done to obtain the spectra data: EELS, XAS, XPS, etc.")},
        {"provenance": S("provenance", "nomad.datamodel.results.SpectraProvenance", False)},
        "Base class for Spectra calculation information as obtained from an experiment or a computation.",
    )

Spectra._m_definition.cls = Spectra


class SpectraProvenance(_metainfo_common.ProvenanceTracker):
    """Contains provenance information (mainly the methodology section) for spectra properties derived from an experiment or a calculation."""

    __slots__ = ()
    eels: EELSMethodology
    electronic_structure: SectionList
    _m_definition = D(
        "nomad.datamodel.results.SpectraProvenance",
        {},
        {"eels": S("eels", "nomad.datamodel.results.EELSMethodology", False),
        "electronic_structure": S("electronic_structure", "runschema.calculation.ElectronicStructureProvenance", True)},
        "Contains provenance information (mainly the methodology section) for spectra properties derived from an experiment or a calculation.",
    )

SpectraProvenance._m_definition.cls = SpectraProvenance


class SpectroscopicProperties(Section):
    """Spectroscopic properties."""

    __slots__ = ()
    spectra: SectionList
    _m_definition = D(
        "nomad.datamodel.results.SpectroscopicProperties",
        {},
        {"spectra": S("spectra", "nomad.datamodel.results.Spectra", True)},
        "Spectroscopic properties.",
    )

SpectroscopicProperties._m_definition.cls = SpectroscopicProperties


class SpinSpinCoupling(SourceInformation):
    """Base class for the spin-spin coupling information."""

    __slots__ = ()
    contribution: str
    reduced_value: ArchiveReference
    value: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.results.SpinSpinCoupling",
        {"contribution": Q("contribution", "enum", values=('direct_dipolar', 'fermi_contact', 'orbital_diamagnetic', 'orbital_paramagnetic', 'spin_dipolar', 'total'), description="Type of contribution to the indirect spin-spin coupling. The total indirect spin-spin coupling is composed of:"),
        "reduced_value": Q("reduced_value", "reference"),
        "value": Q("value", "reference")},
        {},
        "Base class for the spin-spin coupling information.",
    )

SpinSpinCoupling._m_definition.cls = SpinSpinCoupling


class StructuralProperties(Section):
    """Structural properties."""

    __slots__ = ()
    diffraction_pattern: SectionList
    radial_distribution_function: SectionList
    radius_of_gyration: SectionList
    _m_definition = D(
        "nomad.datamodel.results.StructuralProperties",
        {},
        {"diffraction_pattern": S("diffraction_pattern", "nomad.datamodel.results.DiffractionPattern", True),
        "radial_distribution_function": S("radial_distribution_function", "nomad.datamodel.results.RadialDistributionFunction", True),
        "radius_of_gyration": S("radius_of_gyration", "nomad.datamodel.results.RadiusOfGyration", True)},
        "Structural properties.",
    )

StructuralProperties._m_definition.cls = StructuralProperties


class Structure(Section):
    """Describes an atomistic structure."""

    __slots__ = ()
    atomic_density: Quantity
    cartesian_site_positions: Quantity
    cell_volume: Quantity
    dimension_types: list[int]
    lattice_vectors: Quantity
    mass_density: Quantity
    n_sites: int
    nperiodic_dimensions: int
    species_at_sites: list[str]
    lattice_parameters: LatticeParameters
    species: SectionList
    wyckoff_sets: SectionList
    _m_definition = D(
        "nomad.datamodel.results.Structure",
        {"atomic_density": Q("atomic_density", "float", unit="1 / meter ** 3", description="Atomic density of the material (atoms/volume).'"),
        "cartesian_site_positions": Q("cartesian_site_positions", "float", unit="meter", shape=('n_sites', 3), description="Cartesian positions of each site. A site is an atom, a site potentially occupied by an atom, or a placeholder for a virtual mixture of atoms (e.g., in a virtual crystal approximation)."),
        "cell_volume": Q("cell_volume", "float", unit="meter ** 3", description="Volume of the cell."),
        "dimension_types": Q("dimension_types", "int", shape=(3,), description="List of three integers. For each of the three directions indicated by the three lattice vectors (see property lattice_vectors). This list indicates if the direction is periodic (value 1) or non-periodic (value 0). Note: the elements in…"),
        "lattice_vectors": Q("lattice_vectors", "float", unit="meter", shape=(3, 3), description="The three lattice vectors in Cartesian coordinates."),
        "mass_density": Q("mass_density", "float", unit="kilogram / meter ** 3", description="Mass density of the material."),
        "n_sites": Q("n_sites", "int", description="An integer specifying the length of the cartesian_site_positions property."),
        "nperiodic_dimensions": Q("nperiodic_dimensions", "int", description="An integer specifying the number of periodic dimensions in the structure, equivalent to the number of non-zero entries in dimension_types."),
        "species_at_sites": Q("species_at_sites", "str", shape=('n_sites',), description="Name of the species at each site (where values for sites are specified with the same order of the cartesian_site_positions property). The properties of the species are found in the species property.")},
        {"lattice_parameters": S("lattice_parameters", "nomad.datamodel.results.LatticeParameters", False),
        "species": S("species", "nomad.datamodel.optimade.Species", True),
        "wyckoff_sets": S("wyckoff_sets", "nomad.datamodel.results.WyckoffSet", True)},
        "Describes an atomistic structure.",
    )

Structure._m_definition.cls = Structure


class Structures(Section):
    """Contains full atomistic representations of the material in different forms."""

    __slots__ = ()
    structure_conventional: Structure
    structure_original: Structure
    structure_primitive: Structure
    _m_definition = D(
        "nomad.datamodel.results.Structures",
        {},
        {"structure_conventional": S("structure_conventional", "nomad.datamodel.results.Structure", False),
        "structure_original": S("structure_original", "nomad.datamodel.results.Structure", False),
        "structure_primitive": S("structure_primitive", "nomad.datamodel.results.Structure", False)},
        "Contains full atomistic representations of the material in different forms.",
    )

Structures._m_definition.cls = Structures


class Symmetry(Section):
    """Section containing information about the symmetry of the material. All of these properties are derived by running a symmetry analysis on a representative geometry from the original data. This original geometry is stored in…"""

    __slots__ = ()
    bravais_lattice: str
    crystal_system: str
    hall_number: int
    hall_symbol: str
    point_group: str
    prototype_aflow_id: str
    prototype_formula: str
    space_group_number: int
    space_group_symbol: str
    structure_name: str
    strukturbericht_designation: str
    _m_definition = D(
        "nomad.datamodel.results.Symmetry",
        {"bravais_lattice": Q("bravais_lattice", "enum", values=('aP', 'cF', 'cI', 'cP', 'hP', 'hR', 'mP', 'mS', 'oF', 'oI', 'oP', 'oS', 'tI', 'tP'), description="Identifier for the Bravais lattice in Pearson notation. The first lowercase letter identifies the crystal family and can be one of the following: a (triclinic), b (monoclinic), o (orthorhombic), t (tetragonal), h (hexagonal) or c…"),
        "crystal_system": Q("crystal_system", "enum", values=('cubic', 'hexagonal', 'monoclinic', 'orthorhombic', 'tetragonal', 'triclinic', 'trigonal'), description="Name of the crystal system."),
        "hall_number": Q("hall_number", "int", description="The Hall number for this system."),
        "hall_symbol": Q("hall_symbol", "str", description="The Hall symbol for this system."),
        "point_group": Q("point_group", "str", description="Symbol of the crystallographic point group in the Hermann-Mauguin notation."),
        "prototype_aflow_id": Q("prototype_aflow_id", "str", description="The identifier of this structure in the AFLOW encyclopedia of crystallographic prototypes: http://www.aflowlib.org/prototype-encyclopedia/index.html"),
        "prototype_formula": Q("prototype_formula", "str", description="The formula of the prototypical material for this structure."),
        "space_group_number": Q("space_group_number", "int", description="Specifies the International Union of Crystallography (IUC) number of the 3D space group of this system."),
        "space_group_symbol": Q("space_group_symbol", "str", description="The International Union of Crystallography (IUC) short symbol of the 3D space group of this system."),
        "structure_name": Q("structure_name", "enum", values=('4-member ring', 'Heusler', 'bcc', 'bct', 'bct5', 'clathrate', 'cuprite', 'diamond', 'fcc', 'fct', 'half-Heusler', 'hcp', 'perovskite', 'rock salt', 'rutile', 'simple cubic', 'wurtzite', 'zincblende'), description="A common name for this structure, e.g. fcc, bcc."),
        "strukturbericht_designation": Q("strukturbericht_designation", "str", description="Classification of the material according to the historically grown 'strukturbericht'.")},
        {},
        "Section containing information about the symmetry of the material. All of these properties are derived by running a symmetry analysis on a representative geometry from the original data. This original geometry is stored in…",
    )

Symmetry._m_definition.cls = Symmetry


class SymmetryNew(Section):
    """Section containing information about the symmetry properties of a conventional cell related to a system."""

    __slots__ = ()
    bravais_lattice: str
    choice: str
    crystal_system: str
    hall_number: int
    hall_symbol: str
    origin_shift: list[float]
    point_group: str
    prototype_label_aflow: str
    prototype_name: str
    space_group_number: int
    space_group_symbol: str
    strukturbericht_designation: str
    symmetry_method: str
    symmorphic: bool
    transformation_matrix: list[float]
    wyckoff_sets: SectionList
    _m_definition = D(
        "nomad.datamodel.results.SymmetryNew",
        {"bravais_lattice": Q("bravais_lattice", "enum", values=('aP', 'cF', 'cI', 'cP', 'hP', 'hR', 'mP', 'mS', 'oF', 'oI', 'oP', 'oS', 'tI', 'tP'), description="Identifier for the Bravais lattice in Pearson notation. The first lowercase letter identifies the crystal family and can be one of the following: a (triclinic), b (monoclinic), o (orthorhombic), t (tetragonal), h (hexagonal) or c…"),
        "choice": Q("choice", "str", description="String that specifies the centering, origin and basis vector settings of the 3D space group that defines the symmetry group of the simulated physical system (see section system). Values are as defined by spglib."),
        "crystal_system": Q("crystal_system", "enum", values=('cubic', 'hexagonal', 'monoclinic', 'orthorhombic', 'tetragonal', 'triclinic', 'trigonal'), description="Name of the crystal system."),
        "hall_number": Q("hall_number", "int", description="The Hall number for this system."),
        "hall_symbol": Q("hall_symbol", "str", description="The Hall symbol for this system."),
        "origin_shift": Q("origin_shift", "float", shape=(3,), description="Vector $\\mathbf{p}$ from the origin of the standardized system to the origin of the original system. Together with the matrix $\\mathbf{P}$, found in space_group_3D_transformation_matrix, the transformation between the standardized…"),
        "point_group": Q("point_group", "str", description="Symbol of the crystallographic point group in the Hermann-Mauguin notation."),
        "prototype_label_aflow": Q("prototype_label_aflow", "str", description="AFLOW label of the prototype (see http://aflowlib.org/CrystalDatabase/prototype_index.html) identified on the basis of the space_group and normalized_wyckoff."),
        "prototype_name": Q("prototype_name", "enum", values=('4-member ring', 'Heusler', 'bcc', 'bct', 'bct5', 'clathrate', 'cuprite', 'diamond', 'fcc', 'fct', 'half-Heusler', 'hcp', 'perovskite', 'rock salt', 'rutile', 'simple cubic', 'wurtzite', 'zincblende'), description="A common name for this prototypical structure, e.g. fcc, bcc."),
        "space_group_number": Q("space_group_number", "int", description="Specifies the International Union of Crystallography (IUC) number of the 3D space group of this system."),
        "space_group_symbol": Q("space_group_symbol", "str", description="The International Union of Crystallography (IUC) short symbol of the 3D space group of this system."),
        "strukturbericht_designation": Q("strukturbericht_designation", "str", description="Classification of the material according to the historically grown 'strukturbericht'."),
        "symmetry_method": Q("symmetry_method", "str", description="Identifies the source of the symmetry information contained within this section. If equal to 'spg_normalized' the information comes from a normalization step."),
        "symmorphic": Q("symmorphic", "bool", description="Specifies if the space group is symmorphic. Set to True if all translations are zero."),
        "transformation_matrix": Q("transformation_matrix", "float", shape=(3, 3), description="Matrix $\\mathbf{P}$ that is used to transform the standardized coordinates to the original coordinates. Together with the vector $\\mathbf{p}$, found in space_group_3D_origin_shift, the transformation between the standardized coordinates…")},
        {"wyckoff_sets": S("wyckoff_sets", "nomad.datamodel.results.WyckoffSet", True)},
        "Section containing information about the symmetry properties of a conventional cell related to a system.",
    )

SymmetryNew._m_definition.cls = SymmetryNew


class System(Section):
    """Describes a a structural part that has been identified within the entry. May be related to other systems."""

    __slots__ = ()
    accessible_surface_area: Quantity
    accessible_volume: Quantity
    atomic_fraction: float
    atoms_ref: ArchiveReference
    building_block: str
    chemical_formula_anonymous: str
    chemical_formula_descriptive: str
    chemical_formula_hill: str
    chemical_formula_iupac: str
    chemical_formula_reduced: str
    chemical_formula_reduced_fragments: list[str]
    child_systems: list[str]
    compound_type: list[str]
    description: str
    dimensionality: str
    elements: list[str]
    elements_exclusive: str
    functional_type: list[str]
    indices: list[int]
    label: str
    largest_cavity_diameter: Quantity
    largest_included_sphere_along_free_sphere_path: Quantity
    mass_fraction: float
    material_id: str
    material_name: str
    method: str
    n_atoms: int
    n_channels: int
    n_elements: int
    parent_system: str
    pore_limiting_diameter: Quantity
    sbu_coordination_number: int
    sbu_type: str
    structural_type: str
    system_id: str
    void_fraction: float
    active_orbitals: CoreHole
    atoms: Section
    cell: Cell
    elemental_composition: SectionList
    metal_coordination: SectionList
    symmetry: SymmetryNew
    system_relation: Relation
    _m_definition = D(
        "nomad.datamodel.results.System",
        {"accessible_surface_area": Q("accessible_surface_area", "float", unit="meter ** 2", description="The surface area accessible is the area that is accessible to guest molecules in a porous system. It is generally considered to be the entire surface area that can be spanned by a probe of a specific radius. In NOMAD, by default we use…"),
        "accessible_volume": Q("accessible_volume", "float", unit="meter ** 3", description="Volume of unoccupied space in a system that can be accessible to guest molecules, like solvents."),
        "atomic_fraction": Q("atomic_fraction", "float", description="The atomic fraction of this system in the full structure it is contained in. Per definition a positive value less than or equal to 1."),
        "atoms_ref": Q("atoms_ref", "reference", description="Reference to an atomistic structure that is associated with this system."),
        "building_block": Q("building_block", "enum", values=('2D material', 'molecule', 'monomer', 'surface'), description="More exact classification for this system, i.e. the type of \"building block\" it represents."),
        "chemical_formula_anonymous": Q("chemical_formula_anonymous", "str", description="Formula with the elements ordered by their reduced integer chemical proportion number, and the chemical species replaced by alphabetically ordered letters. The proportion number is omitted if it is 1. E.g. H2O becomes A2B and H2O2…"),
        "chemical_formula_descriptive": Q("chemical_formula_descriptive", "str", description="The chemical formula for a structure as a string in a form chosen by the API implementation."),
        "chemical_formula_hill": Q("chemical_formula_hill", "str", description="The chemical formula for a structure in Hill form with element symbols followed by non-reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "chemical_formula_iupac": Q("chemical_formula_iupac", "str", description="Formula where the elements are ordered using a formal list loosely based on electronegativity as defined in the IUPAC nomenclature of inorganic chemistry (2005). Contains reduced integer chemical proportion numbers where the proportion…"),
        "chemical_formula_reduced": Q("chemical_formula_reduced", "str", description="Alphabetically sorted chemical formula with reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "chemical_formula_reduced_fragments": Q("chemical_formula_reduced_fragments", "str", shape=('*',), description="Alphabetically sorted chemical formula with reduced integer chemical proportion numbers. The proportion number is omitted if it is 1."),
        "child_systems": Q("child_systems", "str", shape=('*',), description="References to the child systems."),
        "compound_type": Q("compound_type", "str", shape=('0..*',), description="Classification based on the chemical formula."),
        "description": Q("description", "str", description="A short description about this part of the topology."),
        "dimensionality": Q("dimensionality", "enum", values=('0D', '1D', '2D', '3D'), description="Dimensionality of the system. For atomistic systems this is automatically evaluated by using the topology-scaling algorithm: https://doi.org/10.1103/PhysRevLett.118.106101."),
        "elements": Q("elements", "enum", shape=('0..*',), values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'X', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="Names of the different elements present in the structure."),
        "elements_exclusive": Q("elements_exclusive", "str", description="String containing the chemical elements in alphabetical order and separated by a single whitespace. This quantity can be used for exclusive element searches where you want to find entries/materials with only certain given elements."),
        "functional_type": Q("functional_type", "str", shape=('0..*',), description="Classification based on the functional properties."),
        "indices": Q("indices", "int", shape=('*', '*'), description="Indices of the atoms belonging to this group. These indices refer to the system specified in atoms_ref. Each row represents a new instance."),
        "label": Q("label", "str", description="Descriptive label that identifies this structural part."),
        "largest_cavity_diameter": Q("largest_cavity_diameter", "float", unit="meter", description="The largest cavity diameter is the largest sphere that can be inserted in a porous system without overlapping with any of the atoms in the system."),
        "largest_included_sphere_along_free_sphere_path": Q("largest_included_sphere_along_free_sphere_path", "float", unit="meter", description="The largest included sphere along free sphere path is largest sphere that can be inserted in the pore."),
        "mass_fraction": Q("mass_fraction", "float", description="The mass fraction of this system in the full structure it is contained within. Per definition a positive value less than or equal to 1."),
        "material_id": Q("material_id", "str", description="A fixed length, unique material identifier in the form of a hash digest."),
        "material_name": Q("material_name", "str", description="Meaningful names for this a material if any can be assigned."),
        "method": Q("method", "enum", values=('matid', 'parser', 'porosity', 'user'), description="The method used for identifying this system."),
        "n_atoms": Q("n_atoms", "int", description="The total number of species (atoms, particles) in the system."),
        "n_channels": Q("n_channels", "int", description="Number of channels present in the porous system, which correspond to the number of pores within the system."),
        "n_elements": Q("n_elements", "int", description="Number of different elements in the structure as an integer."),
        "parent_system": Q("parent_system", "str", description="Reference to the parent system."),
        "pore_limiting_diameter": Q("pore_limiting_diameter", "float", unit="meter", description="The pore limiting diameter is the largest sphere that can freely diffuse through the porous network without overlapping with any of the atoms in the system."),
        "sbu_coordination_number": Q("sbu_coordination_number", "int", description="The number of connecting point in the secondary building units(sbu), which corresponds to the to the number of point of extension in the secondary building unit. Some common terminology include 1 : monotopic 2 : ditopic 3 : tritopic 4 :…"),
        "sbu_type": Q("sbu_type", "str", description="The topological representation of the metal secondary building units (sbus). The shape of most metal sbus are well defined and form the basis of most popular MOFs. The most common example is the paddlewheel, rodlike mofs, irmofs, uio66"),
        "structural_type": Q("structural_type", "enum", values=('1D', '2D', 'active orbitals', 'atom', 'bulk', 'group', 'molecule', 'molecule / cluster', 'monomer', 'not processed', 'surface', 'unavailable'), description="Structural class determined from the atomic structure."),
        "system_id": Q("system_id", "str", description="That path of this section within the metainfo that is used as a unique identifier."),
        "void_fraction": Q("void_fraction", "float", description="Ratio of the the volume of the unoccupied space in the system to the volume of the entire system. It is a good proxy to determine how porous a system is. Highly porous systems often have a larger void fraction, meanwhile compact or…")},
        {"active_orbitals": S("active_orbitals", "nomad.datamodel.results.CoreHole", False),
        "atoms": S("atoms", "runschema.system.Atoms", False),
        "cell": S("cell", "nomad.datamodel.results.Cell", False),
        "elemental_composition": S("elemental_composition", "nomad.datamodel.results.ElementalComposition", True),
        "metal_coordination": S("metal_coordination", "nomad.datamodel.results.Coordination", True),
        "symmetry": S("symmetry", "nomad.datamodel.results.SymmetryNew", False),
        "system_relation": S("system_relation", "nomad.datamodel.results.Relation", False)},
        "Describes a a structural part that has been identified within the entry. May be related to other systems.",
    )

System._m_definition.cls = System


class TB(Section):
    """Methodology for a Tight-Binding calculation."""

    __slots__ = ()
    localization_type: str
    type: str
    _m_definition = D(
        "nomad.datamodel.results.TB",
        {"localization_type": Q("localization_type", "enum", values=('maximally_localized', 'single_shot'), description="Localization type of the Wannier orbitals."),
        "type": Q("type", "enum", values=('DFTB', 'Slater-Koster', 'Wannier', 'not processed', 'xTB'), description="Tight-binding model type: Slater Koster fitting, DFTB approximation, xTB perturbation theory, or Wannier projection.")},
        {},
        "Methodology for a Tight-Binding calculation.",
    )

TB._m_definition.cls = TB


class TemperatureDynamic(QuantityDynamic):
    """Contains temperature values evaluated at different times."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.TemperatureDynamic",
        {"value": Q("value", "float", unit="kelvin", description="The temperature value.")},
        {},
        "Contains temperature values evaluated at different times.",
    )

TemperatureDynamic._m_definition.cls = TemperatureDynamic


class ThermodynamicProperties(Section):
    """Thermodynamic properties."""

    __slots__ = ()
    trajectory: SectionList
    _m_definition = D(
        "nomad.datamodel.results.ThermodynamicProperties",
        {},
        {"trajectory": S("trajectory", "nomad.datamodel.results.Trajectory", True)},
        "Thermodynamic properties.",
    )

ThermodynamicProperties._m_definition.cls = ThermodynamicProperties


class Trajectory(MDPropertySection):
    """Thermodynamic properties reported for an ensemble evolving in time."""

    __slots__ = ()
    available_properties: list[str]
    energy_potential: EnergyDynamic
    pressure: PressureDynamic
    temperature: TemperatureDynamic
    volume: VolumeDynamic
    _m_definition = D(
        "nomad.datamodel.results.Trajectory",
        {"available_properties": Q("available_properties", "enum", shape=('0..*',), values=('energy_potential', 'pressure', 'temperature', 'volume'), description="Subset of the property names that are present in this trajectory.")},
        {"energy_potential": S("energy_potential", "nomad.datamodel.results.EnergyDynamic", False),
        "pressure": S("pressure", "nomad.datamodel.results.PressureDynamic", False),
        "temperature": S("temperature", "nomad.datamodel.results.TemperatureDynamic", False),
        "volume": S("volume", "nomad.datamodel.results.VolumeDynamic", False)},
        "Thermodynamic properties reported for an ensemble evolving in time.",
    )

Trajectory._m_definition.cls = Trajectory


class VibrationalProperties(Section):
    """Vibrational properties."""

    __slots__ = ()
    band_structure_phonon: BandStructurePhonon
    dos_phonon: DOSPhonon
    energy_free_helmholtz: EnergyFreeHelmholtz
    heat_capacity_constant_volume: HeatCapacityConstantVolume
    _m_definition = D(
        "nomad.datamodel.results.VibrationalProperties",
        {},
        {"band_structure_phonon": S("band_structure_phonon", "nomad.datamodel.results.BandStructurePhonon", False),
        "dos_phonon": S("dos_phonon", "nomad.datamodel.results.DOSPhonon", False),
        "energy_free_helmholtz": S("energy_free_helmholtz", "nomad.datamodel.results.EnergyFreeHelmholtz", False),
        "heat_capacity_constant_volume": S("heat_capacity_constant_volume", "nomad.datamodel.results.HeatCapacityConstantVolume", False)},
        "Vibrational properties.",
    )

VibrationalProperties._m_definition.cls = VibrationalProperties


class VolumeDynamic(QuantityDynamic):
    """Contains volume values evaluated at different times."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad.datamodel.results.VolumeDynamic",
        {"value": Q("value", "float", unit="meter ** 3", description="The volume values.")},
        {},
        "Contains volume values evaluated at different times.",
    )

VolumeDynamic._m_definition.cls = VolumeDynamic


class WyckoffSet(Section):
    """Section for storing Wyckoff set information. Only available for conventional cells that have undergone symmetry analysis."""

    __slots__ = ()
    element: str
    indices: list[int]
    wyckoff_letter: str
    x: float
    y: float
    z: float
    _m_definition = D(
        "nomad.datamodel.results.WyckoffSet",
        {"element": Q("element", "str", description="Chemical element at this Wyckoff position."),
        "indices": Q("indices", "int", shape=('1..*',), description="Indices of the atoms belonging to this group."),
        "wyckoff_letter": Q("wyckoff_letter", "str", description="The Wyckoff letter for this set."),
        "x": Q("x", "float", description="The free parameter x if present."),
        "y": Q("y", "float", description="The free parameter y if present."),
        "z": Q("z", "float", description="The free parameter z if present.")},
        {},
        "Section for storing Wyckoff set information. Only available for conventional cells that have undergone symmetry analysis.",
    )

WyckoffSet._m_definition.cls = WyckoffSet


class XRDMethod(Section):
    """Methodology for an X-Ray Diffraction measurement."""

    __slots__ = ()
    diffraction_method_name: str
    _m_definition = D(
        "nomad.datamodel.results.XRDMethod",
        {"diffraction_method_name": Q("diffraction_method_name", "enum", values=('Grazing Incidence X-Ray Diffraction (GIXRD)', 'High-Resolution X-Ray Diffraction (HRXRD)', 'Powder X-Ray Diffraction (PXRD)', 'Reciprocal Space Mapping (RSM)', 'Single Crystal X-Ray Diffraction (SCXRD)', 'Small-Angle X-Ray Scattering (SAXS)', 'X-Ray Reflectivity (XRR)', 'unavailable'), description="The diffraction method used to obtain the diffraction pattern. | X-Ray Diffraction Method | Description |…")},
        {},
        "Methodology for an X-Ray Diffraction measurement.",
    )

XRDMethod._m_definition.cls = XRDMethod
