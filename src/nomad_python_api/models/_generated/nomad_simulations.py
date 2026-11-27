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
from . import basesections as _basesections
from . import basesections_v2 as _basesections_v2
from . import data as _data
from . import metainfo_common as _metainfo_common
from . import workflow as _workflow


class ParticleState(_basesections_v2.Entity):
    """Generic base section for particle-level entities in a simulation. `ParticleState` defines representation-agnostic quantities that can be shared across particle kinds. Domain-specific quantities should be introduced in specialized…"""

    __slots__ = ()
    label: str
    mass: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.ParticleState",
        {"label": Q("label", "str", description="User- or program-package-defined identifier for this particle."),
        "mass": Q("mass", "float", unit="kilogram", description="Mass associated with this particle/site, in kilograms.")},
        {},
        "Generic base section for particle-level entities in a simulation. `ParticleState` defines representation-agnostic quantities that can be shared across particle kinds. Domain-specific quantities should be introduced in specialized…",
    )

ParticleState._m_definition.cls = ParticleState


class AtomsState(ParticleState):
    """A base section to define each atom's state information. This section stores intrinsic atom/site-level descriptors (element identity, atomic number, mass, formal integer charge, spin, site label) and an optional `electronic_state`…"""

    __slots__ = ()
    atomic_number: int
    charge: int
    chemical_symbol: str
    label: str
    spin: int
    electronic_state: ElectronicState
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.AtomsState",
        {"atomic_number": Q("atomic_number", "int", description="Atomic number Z. This quantity is equivalent to `chemical_symbol`."),
        "charge": Q("charge", "int", description="Formal integer charge of the atom, defined as the number of extra electrons (negative) or holes (positive) relative to the neutral atom. For neutral atoms `charge = 0`."),
        "chemical_symbol": Q("chemical_symbol", "enum", values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="Symbol of the element, e.g. 'H', 'Pb'. This quantity is equivalent to `atomic_numbers`."),
        "label": Q("label", "str", description="User- or program-package-defined identifier for this atomic site. e.g. 'H1', 'H1a', 'C_eq'. It doesn't replace `chemical_symbol`, but merely gives users a more specialized token for the unique site name."),
        "spin": Q("spin", "int", description="Total spin quantum number, S.")},
        {"electronic_state": S("electronic_state", "nomad_simulations.schema_packages.atoms_state.ElectronicState", False)},
        "A base section to define each atom's state information. This section stores intrinsic atom/site-level descriptors (element identity, atomic number, mass, formal integer charge, spin, site label) and an optional `electronic_state`…",
    )

AtomsState._m_definition.cls = AtomsState


class BaseSpinOrbitalState(_basesections_v2.Entity):
    """NOMAD section ``nomad_simulations.schema_packages.atoms_state.BaseSpinOrbitalState``."""

    __slots__ = ()
    n_quantum_number: int
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.BaseSpinOrbitalState",
        {"n_quantum_number": Q("n_quantum_number", "int", description="Principal quantum number (n) of the electronic state. Must be > 0.")},
        {},
        "",
    )

BaseSpinOrbitalState._m_definition.cls = BaseSpinOrbitalState


class CGBeadState(ParticleState):
    """A section to define coarse-grained bead state information."""

    __slots__ = ()
    alt_labels: list[str]
    bead_symbol: str
    charge: Quantity
    label: str
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.CGBeadState",
        {"alt_labels": Q("alt_labels", "str", shape=('*',), description="A list of bead labels for multifaceted bead characterization."),
        "bead_symbol": Q("bead_symbol", "str", description="Symbol(s) describing the (base) CG particle type. Equivalent to chemical_symbol for atomic elements."),
        "charge": Q("charge", "float", unit="coulomb", description="Total charge of the particle."),
        "label": Q("label", "str", description="User- or program-package-defined identifier for this bead site. This could be used to store primary FF labels in cases where only a secondary specification is required. Otherwise, `alt_labels` are used to document more complex bead…")},
        {},
        "A section to define coarse-grained bead state information.",
    )

CGBeadState._m_definition.cls = CGBeadState


class ElectronicState(_basesections_v2.Entity):
    """A navigation and projection structure for organizing electronic states in a hierarchical manner. This section does NOT describe a quantum state itself - that role belongs to `spin_orbit_state` (a `BaseSpinOrbitalState` instance).…"""

    __slots__ = ()
    degeneracy: int
    name: str
    occupation: float
    point_group: str
    symmetry_label: str
    basis_orbitals: SectionList
    spin_orbit_state: BaseSpinOrbitalState
    sub_states: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.ElectronicState",
        {"degeneracy": Q("degeneracy", "int", description="The degeneracy of this electronic state level. - For single orbitals: typically 1 (if ml, ms specified) or 2*l+1 (orbital only) - For manifolds: sum of constituent state degeneracies - For symmetry-adapted states: dimension of…"),
        "name": Q("name", "str", description="Descriptive name for this electronic state or decomposition level. May inherit information from parent levels (e.g., \"3d xy spin-up\")."),
        "occupation": Q("occupation", "float", description="Electronic occupation of this state or manifold."),
        "point_group": Q("point_group", "str", description="Point-group symmetry of the environment relevant for this electronic state. Used when decomposing states by crystal field or ligand field symmetry."),
        "symmetry_label": Q("symmetry_label", "str", description="Irreducible representation label under the specified point group symmetry. Examples: 't2g', 'eg' (octahedral), 'a1g', 'b1g' (tetragonal), etc. Used for crystal field or symmetry-adapted decompositions.")},
        {"basis_orbitals": S("basis_orbitals", "nomad_simulations.schema_packages.atoms_state.BaseSpinOrbitalState", True),
        "spin_orbit_state": S("spin_orbit_state", "nomad_simulations.schema_packages.atoms_state.BaseSpinOrbitalState", False),
        "sub_states": S("sub_states", "nomad_simulations.schema_packages.atoms_state.ElectronicState", True)},
        "A navigation and projection structure for organizing electronic states in a hierarchical manner. This section does NOT describe a quantum state itself - that role belongs to `spin_orbit_state` (a `BaseSpinOrbitalState` instance).…",
    )

ElectronicState._m_definition.cls = ElectronicState


class CoreHole(ElectronicState):
    """A section used to define the core-hole state of an atom by extending the `ElectronicState` section with core-hole specific properties like excited electron count and DSCF state."""

    __slots__ = ()
    dscf_state: str
    n_excited_electrons: float
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.CoreHole",
        {"dscf_state": Q("dscf_state", "enum", values=('final', 'initial'), description="Tag used to identify the role in the workflow of the same name. Allowed values are 'initial' (not to be confused with the _initial-state approximation_) and 'final'. If 'initial' is used, then `n_excited_electrons` is set to 0 and the…"),
        "n_excited_electrons": Q("n_excited_electrons", "float", description="The electron charge excited for modelling purposes. This is a number between 0 and 1 (Janak state). If `dscf_state` is set to 'initial', then this quantity is set to None (but assumed as excited state).")},
        {},
        "A section used to define the core-hole state of an atom by extending the `ElectronicState` section with core-hole specific properties like excited electron count and DSCF state.",
    )

CoreHole._m_definition.cls = CoreHole


class SphericalSymmetryState(BaseSpinOrbitalState):
    """Describes a quantum state under spherical symmetry. Supports SOC and relativistic effects. The system is only defined up to the given quantum numbers. States with a wider degeneracy are possible by keeping some quantum numbers undefined."""

    __slots__ = ()
    coupling_origin: str
    j_quantum_number: float
    kappa_quantum_number: int
    l_quantum_number: int
    mj_quantum_number: float
    ml_quantum_number: int
    ms_quantum_number: float
    s_quantum_number: float
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.SphericalSymmetryState",
        {"coupling_origin": Q("coupling_origin", "enum", values=('intermediate', 'pure_LS', 'pure_jj', 'relativistic'), description="How this j value was derived"),
        "j_quantum_number": Q("j_quantum_number", "float", description="Total angular momentum quantum number $j = |l-s| ... l+s$. Necessary with strong L-S coupling or non-collinear spin systems."),
        "kappa_quantum_number": Q("kappa_quantum_number", "int", description="κ = ±(j + 1/2), encodes l and j"),
        "l_quantum_number": Q("l_quantum_number", "int", description="Angular quantum number of the orbital state. Must be >= 0. Can be set independently when j or s are not known or not applicable."),
        "mj_quantum_number": Q("mj_quantum_number", "float", description="Azimuthal projection of the `j$ vector. Necessary with strong L-S coupling or non-collinear spin systems."),
        "ml_quantum_number": Q("ml_quantum_number", "int", description="Azimuthal projection number of the `l` vector."),
        "ms_quantum_number": Q("ms_quantum_number", "float", description="Azimuthal projection of the $s$ vector."),
        "s_quantum_number": Q("s_quantum_number", "float", description="Total spin quantum number $s = 0, 1/2, 1, ...$. Can be set independently when j or l are not known or not applicable.")},
        {},
        "Describes a quantum state under spherical symmetry. Supports SOC and relativistic effects. The system is only defined up to the given quantum numbers. States with a wider degeneracy are possible by keeping some quantum numbers undefined.",
    )

SphericalSymmetryState._m_definition.cls = SphericalSymmetryState


class NonCollinearSpinState(SphericalSymmetryState):
    """NOMAD section ``nomad_simulations.schema_packages.atoms_state.NonCollinearSpinState``."""

    __slots__ = ()
    axis: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.atoms_state.NonCollinearSpinState",
        {"axis": Q("axis", "float", shape=('3',), description="The projection axis for non-collinear spin systems. Expressed in the axis frame in which `ModelSystem` is defined.")},
        {},
        "",
    )

NonCollinearSpinState._m_definition.cls = NonCollinearSpinState


class APWBaseOrbital(_data.ArchiveSection):
    """Abstract base section for (S)(L)APW and local orbital component wavefunctions. It helps defining the interface with `APWLChannel`."""

    __slots__ = ()
    differential_order: list[int]
    energy_parameter: Quantity
    energy_parameter_n: list[int]
    energy_status: str
    n_terms: int
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.APWBaseOrbital",
        {"differential_order": Q("differential_order", "int", shape=('n_terms',), description="Derivative order of the radial wavefunction term."),
        "energy_parameter": Q("energy_parameter", "float", unit="joule", shape=('n_terms',), description="Reference energy parameter for the augmented plane wave (APW) basis set. Is used to set the energy parameter for each state."),
        "energy_parameter_n": Q("energy_parameter_n", "int", shape=('n_terms',), description="Reference number of radial nodes for the augmented plane wave (APW) basis set. This is used to derive the `energy_parameter`."),
        "energy_status": Q("energy_status", "enum", values=('fixed', 'post-optimization', 'pre-optimization'), description="Allow the code to optimize the initial energy parameter."),
        "n_terms": Q("n_terms", "int", description="Number of terms in the local orbital.")},
        {},
        "Abstract base section for (S)(L)APW and local orbital component wavefunctions. It helps defining the interface with `APWLChannel`.",
    )

APWBaseOrbital._m_definition.cls = APWBaseOrbital


class BasisSetComponent(_data.ArchiveSection):
    """A type section denoting a basis set component of a simulation. Should be used as a base section for more specialized sections. Allows for denoting the basis set's _scope_, i.e. to which entity it applies, e.g. atoms species, orbital…"""

    __slots__ = ()
    hamiltonian_scope: list[ArchiveReference]
    name: str
    species_scope: list[ArchiveReference]
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.BasisSetComponent",
        {"hamiltonian_scope": Q("hamiltonian_scope", "reference", shape=('*',), description="Reference to the section `BaseModelMethod` containing the information of the Hamiltonian term to which the basis set applies."),
        "name": Q("name", "str", description="Name of the basis set component."),
        "species_scope": Q("species_scope", "reference", shape=('*',), description="Reference to the section `AtomsState` specifying the localization of the basis set.")},
        {},
        "A type section denoting a basis set component of a simulation. Should be used as a base section for more specialized sections. Allows for denoting the basis set's _scope_, i.e. to which entity it applies, e.g. atoms species, orbital…",
    )

BasisSetComponent._m_definition.cls = BasisSetComponent


class APWLChannel(BasisSetComponent):
    """Collection of all (S)(L)APW and local orbital components that contribute to a single $l$-channel. $l$ here stands for the angular momentum parameter in the Laplace spherical harmonics $Y_{l, m}$."""

    __slots__ = ()
    n_orbitals: int
    name: int
    orbitals: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.APWLChannel",
        {"n_orbitals": Q("n_orbitals", "int", description="Number of wavefunctions in the l-channel, i.e. $(2l + 1) n_orbitals$."),
        "name": Q("name", "int", description="Angular momentum quantum number of the local orbital.")},
        {"orbitals": S("orbitals", "nomad_simulations.schema_packages.basis_set.APWBaseOrbital", True)},
        "Collection of all (S)(L)APW and local orbital components that contribute to a single $l$-channel. $l$ here stands for the angular momentum parameter in the Laplace spherical harmonics $Y_{l, m}$.",
    )

APWLChannel._m_definition.cls = APWLChannel


class APWLocalOrbital(APWBaseOrbital):
    """Implementation of `APWWavefunction` capturing a local orbital extending a foundational APW basis set. Local orbitals allow for flexible additions to an `APWOrbital` specification. They may be included to describe semi-core states,…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.APWLocalOrbital",
        {},
        {},
        "Implementation of `APWWavefunction` capturing a local orbital extending a foundational APW basis set. Local orbitals allow for flexible additions to an `APWOrbital` specification. They may be included to describe semi-core states,…",
    )

APWLocalOrbital._m_definition.cls = APWLocalOrbital


class APWOrbital(APWBaseOrbital):
    """Implementation of `APWWavefunction` capturing the foundational (S)(L)APW basis sets, all of the form $\\sum_{lm} \\left[ \\sum_o c_{lmo} rac{\\partial}{\\partial r}u_l(r, \\epsilon_l) ight] Y_lm$. The energy parameter $\\epsilon_l$ is always…"""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.APWOrbital",
        {"type": Q("type", "enum", values=('apw', 'lapw', 'slapw'), description="Type of augmentation contribution. Abbreviations stand for: | name | description | radial product | |------|-------------|----------------| | APW | augmented plane wave with parametrized energy levels | $A_{lm, k_n} u_l (r, E_l)$ | |…")},
        {},
        "Implementation of `APWWavefunction` capturing the foundational (S)(L)APW basis sets, all of the form $\\sum_{lm} \\left[ \\sum_o c_{lmo} rac{\\partial}{\\partial r}u_l(r, \\epsilon_l) ight] Y_lm$. The energy parameter $\\epsilon_l$ is always…",
    )

APWOrbital._m_definition.cls = APWOrbital


class Mesh(_data.ArchiveSection):
    """A base section used to specify the settings of a sampling mesh. It supports uniformly-spaced meshes and symmetry-reduced representations."""

    __slots__ = ()
    dimensionality: int
    grid: list[int]
    multiplicities: list[float]
    n_points: int
    points: list[float]
    quadrature: str
    spacing: list[str]
    weights: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.Mesh",
        {"dimensionality": Q("dimensionality", "int", description="Dimensionality of the mesh: 1, 2, or 3. Defaults to 3."),
        "grid": Q("grid", "int", shape=('dimensionality',), description="Amount of mesh point sampling along each axis. See `type` for the axes definition."),
        "multiplicities": Q("multiplicities", "float", shape=('n_points',), description="The amount of times the same point reappears. A value larger than 1, typically indicates a symmetry operation that was applied to the `Mesh`. This quantity is equivalent to `weights`:"),
        "n_points": Q("n_points", "int", description="Number of points in the mesh."),
        "points": Q("points", "float", shape=('n_points', 'dimensionality'), description="List of all the points in the mesh."),
        "quadrature": Q("quadrature", "enum", values=('Clenshaw-Curtis', 'Gauss-Hermite', 'Gauss-Laguerre', 'Gauss-Legendre', 'Newton-Cotes'), description="Quadrature rule used for integration of the Mesh. This quantity is relevant for 1D meshes:"),
        "spacing": Q("spacing", "enum", shape=('dimensionality',), values=('Equidistant', 'Logarithmic', 'Tan'), description="Identifier for the spacing of the Mesh. Defaults to 'Equidistant' if not defined. It can take the values:"),
        "weights": Q("weights", "float", shape=('n_points',), description="Weight of each point. A value smaller than 1, typically indicates a symmetry operation that was applied to the mesh. This quantity is equivalent to `multiplicities`:")},
        {},
        "A base section used to specify the settings of a sampling mesh. It supports uniformly-spaced meshes and symmetry-reduced representations.",
    )

Mesh._m_definition.cls = Mesh


class KMesh(Mesh):
    """A base section used to specify the settings of a sampling mesh in reciprocal space. The `points` and other k-space quantities are defined in units of the reciprocal lattice vectors, so that to obtain their Cartesian coordinates value,…"""

    __slots__ = ()
    all_points: list[float]
    center: str
    high_symmetry_points: dict[str, Any]
    k_line_density: Quantity
    label: str
    offset: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.KMesh",
        {"all_points": Q("all_points", "float", shape=('*', 3), description="Full list of the mesh points without any symmetry operations in units of the `reciprocal_lattice_vectors`. In the presence of symmetry operations, this quantity is a larger list than `points` (as it will contain all the points in the…"),
        "center": Q("center", "enum", values=('Gamma-centered', 'Gamma-offcenter', 'Monkhorst-Pack'), description="Identifier for the center of the Mesh:"),
        "high_symmetry_points": Q("high_symmetry_points", "json", description="Dictionary containing the high-symmetry point labels and their values in units of `reciprocal_lattice_vectors`. E.g., in a cubic lattice: high_symmetry_points = { 'Gamma': [0, 0, 0], 'X': [0.5, 0, 0], 'Y': [0, 0.5, 0], ... }"),
        "k_line_density": Q("k_line_density", "float", unit="meter", description="Amount of sampled k-points per unit reciprocal length along each axis. Contains the least precise density out of all axes. Should only be compared between calculations of similar dimensionality."),
        "label": Q("label", "enum", values=('g-mesh', 'k-mesh', 'q-mesh'), description="Label used to identify the meaning of the reciprocal grid. The actual meaning of `k` vs `g` vs `q` is context-dependent, though typically: - `g` is used for the primitive vectors (typically within the Brillouin zone). - `k` for a…"),
        "offset": Q("offset", "float", shape=(3,), description="Offset vector shifting the mesh with respect to a Gamma-centered case (where it is defined as [0, 0, 0]).")},
        {},
        "A base section used to specify the settings of a sampling mesh in reciprocal space. The `points` and other k-space quantities are defined in units of the reciprocal lattice vectors, so that to obtain their Cartesian coordinates value,…",
    )

KMesh._m_definition.cls = KMesh


class PlaneWaveBasisSet(BasisSetComponent, KMesh):
    """Basis set over a reciprocal mesh, where each point $k_n$ represents a planar-wave basis function $ rac{1}{\\sqrt{\\omega}} e^{i k_n r}$. Typically the grid itself is cartesian with only points within a designated sphere considered. The…"""

    __slots__ = ()
    cutoff_energy: Quantity
    cutoff_radius: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.PlaneWaveBasisSet",
        {"cutoff_energy": Q("cutoff_energy", "float", unit="joule", description="Cutoff energy for the plane-wave basis set. The simulation uses plane waves with energies below this cutoff."),
        "cutoff_radius": Q("cutoff_radius", "float", unit="1 / meter", description="Cutoff radius of the plane-wave basis set; the reciprocal-space dual to `cutoff_energy`. Uses the 2*pi-inclusive convention of `KSpace.reciprocal_lattice_vectors`.")},
        {},
        "Basis set over a reciprocal mesh, where each point $k_n$ represents a planar-wave basis function $ rac{1}{\\sqrt{\\omega}} e^{i k_n r}$. Typically the grid itself is cartesian with only points within a designated sphere considered. The…",
    )

PlaneWaveBasisSet._m_definition.cls = PlaneWaveBasisSet


class APWPlaneWaveBasisSet(PlaneWaveBasisSet):
    """A `PlaneWaveBasisSet` specialized to the APW use case. Its main descriptors are defined in terms of the `MuffinTin` regions."""

    __slots__ = ()
    cutoff_fractional: float
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.APWPlaneWaveBasisSet",
        {"cutoff_fractional": Q("cutoff_fractional", "float", description="The spherical cutoff parameter for the interstitial plane waves in the APW family. This cutoff has no units, referring to the product of the smallest muffin-tin radius and the length of the cutoff reciprocal vector ($r_{MT} * |K_{cut}|$).")},
        {},
        "A `PlaneWaveBasisSet` specialized to the APW use case. Its main descriptors are defined in terms of the `MuffinTin` regions.",
    )

APWPlaneWaveBasisSet._m_definition.cls = APWPlaneWaveBasisSet


class AtomCenteredBasisSet(BasisSetComponent):
    """Defines an **atom-centered basis set** for quantum chemistry calculations. These expansions are typically built around each atom's position, using either: - Slater-type orbitals (STO) - Gaussian-type orbitals (GTO) - Numerical atomic…"""

    __slots__ = ()
    ao_custom_order: dict[str, Any]
    ao_ordering_convention: str
    basis_set: str
    canonical_basis_set: str
    n_total_basis_functions: int
    role: str
    type: str
    atomic_orbitals: AtomicOrbitals
    ecps: SectionList
    functional_compositions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.AtomCenteredBasisSet",
        {"ao_custom_order": Q("ao_custom_order", "json", description="JSON-encoded mapping *ℓ → list-of-labels* that defines a user-specific AO ordering. Only used when `ao_ordering_convention == \"Custom\"`."),
        "ao_ordering_convention": Q("ao_ordering_convention", "enum", values=('CP2K', 'Custom', 'Gaussian', 'Molden', 'PySCF', 'QChem', 'TREXIO'), description="**Ordering convention for the magnetic sub-functions** (Cartesian polynomials or spherical harmonics) within each angular-momentum shell."),
        "basis_set": Q("basis_set", "str", description="**Name** or label of the basis set as recognized by the code or a standard library. Examples: \"6-31G*\", \"cc-pVTZ\", \"def2-SVP\", \"STO-3G\", \"LANL2DZ\" (ECP)."),
        "canonical_basis_set": Q("canonical_basis_set", "str", description="Canonical NOMAD display name for the basis set, filled only when the raw parsed `basis_set` label can be matched unambiguously to NOMAD's internal lightweight basis-set-name registry. This does not replace `basis_set`."),
        "n_total_basis_functions": Q("n_total_basis_functions", "int", description="The **total** number of contracted basis functions in this entire set. This is typically the sum of all `(2l+1)` or cartesian expansions across all shells on all relevant atoms (within the scope of this section)."),
        "role": Q("role", "enum", values=('auxiliary_post_hf', 'auxiliary_scf', 'cabs', 'orbital'), description="The role of this basis set in the calculation: - 'orbital': main orbital basis for the SCF - 'auxiliary_scf': used for RI-J or density fitting in SCF - 'auxiliary_post_hf': used in MP2, CC, etc. - 'cabs': complementary auxiliary basis…"),
        "type": Q("type", "enum", values=('GTO', 'NAO', 'PC', 'STO'), description="The **functional form** of the basis set: - 'STO': Slater-type orbitals - 'GTO': Gaussian-type orbitals - 'NAO': Numerical atomic orbitals - 'PC': Point charges (or ghost basis centers)")},
        {"atomic_orbitals": S("atomic_orbitals", "nomad_simulations.schema_packages.basis_set.AtomicOrbitals", False),
        "ecps": S("ecps", "nomad_simulations.schema_packages.basis_set.EffectiveCorePotential", True),
        "functional_compositions": S("functional_compositions", "nomad_simulations.schema_packages.basis_set.AtomCenteredFunction", True)},
        "Defines an **atom-centered basis set** for quantum chemistry calculations. These expansions are typically built around each atom's position, using either: - Slater-type orbitals (STO) - Gaussian-type orbitals (GTO) - Numerical atomic…",
    )

AtomCenteredBasisSet._m_definition.cls = AtomCenteredBasisSet


class AtomCenteredFunction(_data.ArchiveSection):
    """Specifies a single contracted basis function in an atom-centered basis set. In many quantum-chemistry codes, an atom-centered basis set is composed of several "shells," each shell containing one or more basis functions of a certain…"""

    __slots__ = ()
    angular_momentum: int
    angular_type: str
    contraction_coefficients: list[float]
    exponents: list[float]
    function_type: str
    n_primitive: int
    point_charge: float
    primitive_factor: list[float]
    r_power: int
    shell_normalization: float
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.AtomCenteredFunction",
        {"angular_momentum": Q("angular_momentum", "int", description="Angular momentum quantum number ℓ."),
        "angular_type": Q("angular_type", "enum", values=('cartesian', 'spherical'), description="Angular basis used when expanding this shell into AOs."),
        "contraction_coefficients": Q("contraction_coefficients", "float", shape=('n_primitive',), description="Contraction coefficients for the primitives in this single-ℓ shell."),
        "exponents": Q("exponents", "float", shape=('n_primitive',), description="Primitive exponents."),
        "function_type": Q("function_type", "enum", values=('d', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'p', 's'), description="Angular-momentum label (s, p, d, f, etc.)."),
        "n_primitive": Q("n_primitive", "int", description="Number of primitives in this shell. A primitive is a single uncontracted radial basis function such as one Gaussian or Slater-type orbital before contraction into a full atomic orbital."),
        "point_charge": Q("point_charge", "float", description="Optional embedded point charge."),
        "primitive_factor": Q("primitive_factor", "float", shape=('n_primitive',), description="Extra per-primitive multiplier (dimensionless)."),
        "r_power": Q("r_power", "int", description="Radial power n_s for this shell's analytic form (typically 0 for GTOs)."),
        "shell_normalization": Q("shell_normalization", "float", description="Unitless normalization factor applied to each contracted atomic orbital (or shell) to satisfy the chosen normalization convention. It defines how normalized primitives are scaled when forming the final AO.")},
        {},
        "Specifies a single contracted basis function in an atom-centered basis set. In many quantum-chemistry codes, an atom-centered basis set is composed of several \"shells,\" each shell containing one or more basis functions of a certain…",
    )

AtomCenteredFunction._m_definition.cls = AtomCenteredFunction


class AtomicOrbitals(_data.ArchiveSection):
    """Expanded **atomic orbital (AO) layer** associated with a specific `AtomCenteredBasisSet`."""

    __slots__ = ()
    n_atomic_orbitals: int
    normalization: list[float]
    shell_index: list[int]
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.AtomicOrbitals",
        {"n_atomic_orbitals": Q("n_atomic_orbitals", "int", description="Total number of AOs (contracted)."),
        "normalization": Q("normalization", "float", shape=('n_atomic_orbitals',), description="Unitless normalization factor for each atomic orbital after shell expansion. It may include additional scaling applied during AO orthogonalization or transformation steps reported by the code. Distinct from shell_normalization, which…"),
        "shell_index": Q("shell_index", "int", shape=('n_atomic_orbitals',), description="For each AO: index of AtomCenteredFunction (the 'shell') it belongs to."),
        "type": Q("type", "enum", values=('cartesian', 'spherical'), description="Angular representation of this atomic orbital.")},
        {},
        "Expanded **atomic orbital (AO) layer** associated with a specific `AtomCenteredBasisSet`.",
    )

AtomicOrbitals._m_definition.cls = AtomicOrbitals


class NumericalSettings(_data.ArchiveSection):
    """A base section used to define how a chosen `ModelMethod` is realized numerically in a simulation. These settings capture discretization, convergence, basis or auxiliary representations, solver controls, and related evaluation choices."""

    __slots__ = ()
    name: str
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.NumericalSettings",
        {"name": Q("name", "str", description="Name of the numerical settings section. This is typically used for easy identification of the `NumericalSettings` section within a `ModelMethod`. Possible values: \"KMesh\", \"FrequencyMesh\", \"TimeMesh\", \"SelfConsistency\", \"BasisSet\".")},
        {},
        "A base section used to define how a chosen `ModelMethod` is realized numerically in a simulation. These settings capture discretization, convergence, basis or auxiliary representations, solver controls, and related evaluation choices.",
    )

NumericalSettings._m_definition.cls = NumericalSettings


class BasisSetContainer(NumericalSettings):
    """A section defining the full basis set used for representing the electronic structure during the diagonalization of a Hamiltonian (component), as defined in `ModelMethod`. This section may contain multiple basis set specifications under…"""

    __slots__ = ()
    native_tier: str
    basis_set_components: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.BasisSetContainer",
        {"native_tier": Q("native_tier", "str", description="Code-specific tag indicating the overall precision based on the basis set parameters. The naming conventions of the same code are used. See the parser implementation for the possible values. The number of tiers varies, but a typical…")},
        {"basis_set_components": S("basis_set_components", "nomad_simulations.schema_packages.basis_set.BasisSetComponent", True)},
        "A section defining the full basis set used for representing the electronic structure during the diagonalization of a Hamiltonian (component), as defined in `ModelMethod`. This section may contain multiple basis set specifications under…",
    )

BasisSetContainer._m_definition.cls = BasisSetContainer


class EffectiveCorePotential(BasisSetComponent):
    """TREXIO-style ECP storage for quantum chemistry calculations with Gaussian basis sets. Effective Core Potentials (ECPs) replace core electrons with analytical potentials expressed as sums of Gaussian functions. This representation is…"""

    __slots__ = ()
    ang_mom: list[int]
    coefficient: list[float]
    ecp_name: str
    ecp_num: int
    exponent: list[float]
    max_ang_mom_plus_1: list[int]
    nucleus_index: list[int]
    power: list[int]
    z_core: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.EffectiveCorePotential",
        {"ang_mom": Q("ang_mom", "int", shape=('ecp_num',), description="Angular momentum ℓ of each item (TREXIO: ecp.ang_mom[item])."),
        "coefficient": Q("coefficient", "float", shape=('ecp_num',), description="Coefficient c per item (TREXIO: ecp.coefficient[item], a.u.)."),
        "ecp_name": Q("ecp_name", "str", description="ECP identifier or source label."),
        "ecp_num": Q("ecp_num", "int", description="Number of ECP projector items (TREXIO: ecp.num)."),
        "exponent": Q("exponent", "float", shape=('ecp_num',), description="Gaussian exponent α per item (TREXIO: ecp.exponent[item], a.u.; convert on I/O)."),
        "max_ang_mom_plus_1": Q("max_ang_mom_plus_1", "int", shape=('*',), description="ℓ_max + 1 per nucleus (TREXIO: ecp.max_ang_mom_plus_1[nucleus])."),
        "nucleus_index": Q("nucleus_index", "int", shape=('ecp_num',), description="For each item: nucleus index it belongs to (TREXIO: ecp.nucleus_index[item])."),
        "power": Q("power", "int", shape=('ecp_num',), description="Radial power n per item (TREXIO: ecp.power[item])."),
        "z_core": Q("z_core", "int", shape=('*',), description="Core electrons replaced per nucleus (TREXIO: ecp.z_core[nucleus]).")},
        {},
        "TREXIO-style ECP storage for quantum chemistry calculations with Gaussian basis sets. Effective Core Potentials (ECPs) replace core electrons with analytical potentials expressed as sums of Gaussian functions. This representation is…",
    )

EffectiveCorePotential._m_definition.cls = EffectiveCorePotential


class MuffinTinRegion(BasisSetComponent, Mesh):
    """Muffin-tin region around atoms, containing the augmented part of the APW basis set. The latter is structured by l-channel. Each channel contains a base (S)(L)APW definition, which may be extended via local orbitals."""

    __slots__ = ()
    l_max: int
    radius: Quantity
    l_channels: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.basis_set.MuffinTinRegion",
        {"l_max": Q("l_max", "int", description="Maximum angular momentum quantum number that is sampled. Starts at 0."),
        "radius": Q("radius", "float", unit="meter", description="The radius descriptor of the `MuffinTin` is spherical shape.")},
        {"l_channels": S("l_channels", "nomad_simulations.schema_packages.basis_set.APWLChannel", True)},
        "Muffin-tin region around atoms, containing the augmented part of the APW basis set. The latter is structured by l-channel. Each channel contains a base (S)(L)APW definition, which may be extended via local orbitals.",
    )

MuffinTinRegion._m_definition.cls = MuffinTinRegion


class SimulationTime(_data.ArchiveSection):
    """Contains time-related quantities."""

    __slots__ = ()
    cpu1_end: Quantity
    cpu1_start: Quantity
    datetime_end: datetime
    wall_end: Quantity
    wall_start: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.common.SimulationTime",
        {"cpu1_end": Q("cpu1_end", "float", unit="second", description="The end time of the computation on the (first) CPU 1."),
        "cpu1_start": Q("cpu1_start", "float", unit="second", description="The starting time of the computation on the (first) CPU 1."),
        "datetime_end": Q("datetime_end", "datetime", description="The date and time when the computation ended."),
        "wall_end": Q("wall_end", "float", unit="second", description="The internal wall-clock time from the end of the computation."),
        "wall_start": Q("wall_start", "float", unit="second", description="The internal wall-clock time from the starting of the computation.")},
        {},
        "Contains time-related quantities.",
    )

SimulationTime._m_definition.cls = SimulationTime


class ErrorEstimate(_data.ArchiveSection):
    """A generic container for uncertainty/error information associated with a PhysicalProperty. Supports: - Scalar or array errors (aligned to the property's `value` shape). - Confidence/prediction intervals. - Named metrics (std, stderr,…"""

    __slots__ = ()
    bias: list[float]
    component_axis: str
    definition_iri: str
    interval_type: str
    level: float
    lower: list[float]
    method: str
    metric: str
    n_samples: int
    notes: str
    scope: str
    upper: list[float]
    value: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.errors.ErrorEstimate",
        {"bias": Q("bias", "float", shape=('*',), description="Estimated systematic bias (scalar or array)."),
        "component_axis": Q("component_axis", "str", description="Name of the component axis this estimate aligns to (used with scope=per_component)."),
        "definition_iri": Q("definition_iri", "str", description="IRI/URL pointing to a formal metric definition."),
        "interval_type": Q("interval_type", "enum", values=('confidence', 'prediction'), description="Type of interval if an interval is provided."),
        "level": Q("level", "float", description="Interval level (e.g., 0.95 for 95% intervals)."),
        "lower": Q("lower", "float", shape=('*',), description="Lower bound of the interval (scalar or array aligned to the target)."),
        "method": Q("method", "str", description="Computation method for the estimate (e.g., bootstrap, jackknife, analytical)."),
        "metric": Q("metric", "enum", values=('ci', 'iqr', 'mad', 'mae', 'mape', 'model_uncertainty', 'other', 'pi', 'rmse', 'std', 'stderr', 'systematic_bias', 'variance'), description="The type of error or uncertainty metric being reported."),
        "n_samples": Q("n_samples", "int", description="Number of samples used to compute the estimate (if applicable)."),
        "notes": Q("notes", "str", description="Free-text provenance or remarks about the estimate."),
        "scope": Q("scope", "enum", values=('global', 'per_component', 'per_entity', 'per_value'), description="The application scope of the estimate: - global: single number applies to the whole property; - per_value: array aligned with the property's value array; - per_component: aligned with a named component axis (see `component_axis`); -…"),
        "upper": Q("upper", "float", shape=('*',), description="Upper bound of the interval (scalar or array aligned to the target)."),
        "value": Q("value", "float", shape=('*',), description="Error/uncertainty values for metrics such as std, stderr, rmse, mae, etc.")},
        {},
        "A generic container for uncertainty/error information associated with a PhysicalProperty. Supports: - Scalar or array errors (aligned to the property's `value` shape). - Confidence/prediction intervals. - Named metrics (std, stderr,…",
    )

ErrorEstimate._m_definition.cls = ErrorEstimate


class BaseModelMethod(_data.ArchiveSection):
    """A base section used to define the abstract class of a Hamiltonian section. This section is an abstraction of the `ModelMethod` section, which contains the parameters that define the mathematical model solved in a simulation. Numerical…"""

    __slots__ = ()
    external_reference: str
    name: str
    type: str
    numerical_settings: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.BaseModelMethod",
        {"external_reference": Q("external_reference", "str", description="External reference to the model e.g. DOI, URL."),
        "name": Q("name", "str", description="Name of the mathematical model. This is typically used to identify the model Hamiltonian used in the simulation. Typical standard names: 'DFT', 'TB', 'GW', 'BSE', 'DMFT', 'NMR', 'kMC'."),
        "type": Q("type", "str", description="Identifier used to further specify the kind or sub-type of model Hamiltonian. Example: a TB model can be 'Wannier', 'DFTB', 'xTB' or 'Slater-Koster'. This quantity should be rewritten to a MEnum when inheriting from this class.")},
        {"numerical_settings": S("numerical_settings", "nomad_simulations.schema_packages.numerical_settings.NumericalSettings", True)},
        "A base section used to define the abstract class of a Hamiltonian section. This section is an abstraction of the `ModelMethod` section, which contains the parameters that define the mathematical model solved in a simulation. Numerical…",
    )

BaseModelMethod._m_definition.cls = BaseModelMethod


class HamiltonianTerm(BaseModelMethod):
    """An additive term of the total model Hamiltonian, $H = H_{0} + \\sum_{i} H_{i}$: a separable, attributable contribution such as a dispersion correction, an implicit-solvation reaction field, or a Hubbard +U interaction. Full methods…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.HamiltonianTerm",
        {},
        {},
        "An additive term of the total model Hamiltonian, $H = H_{0} + \\sum_{i} H_{i}$: a separable, attributable contribution such as a dispersion correction, an implicit-solvation reaction field, or a Hubbard +U interaction. Full methods…",
    )

HamiltonianTerm._m_definition.cls = HamiltonianTerm


class Potential(HamiltonianTerm):
    """Section containing information about an interaction potential. name: str - potential name, can be as specific as needed type: str - potential type, e.g., 'bond', 'angle', 'dihedral', 'improper dihedral', 'nonbonded' functional_form: str…"""

    __slots__ = ()
    functional_form: str
    n_interactions: int
    n_particles: int
    particle_indices: list[int]
    particle_labels: list[str]
    type: str
    parameters: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.Potential",
        {"functional_form": Q("functional_form", "str", description="Specifies the functional form of the interaction potential, e.g., harmonic, Morse, Lennard-Jones, etc."),
        "n_interactions": Q("n_interactions", "int", description="Total number of interactions in the system for this potential."),
        "n_particles": Q("n_particles", "int", description="Number of particles interacting via (each instance of) this potential."),
        "particle_indices": Q("particle_indices", "int", shape=('n_interactions', 'n_particles'), description="Indices of the particles for each instance of this potential, stored as a list of tuples."),
        "particle_labels": Q("particle_labels", "str", shape=('n_interactions', 'n_particles'), description="Labels of the particles for each instance of this potential, stored as a list of tuples."),
        "type": Q("type", "enum", values=('angle', 'angle-dihedral', 'bond', 'bond-angle', 'dihedral', 'improper dihedral', 'nonbonded'), description="Denotes the classification of the interaction.")},
        {"parameters": S("parameters", "nomad_simulations.schema_packages.force_field.ParameterEntry", True)},
        "Section containing information about an interaction potential. name: str - potential name, can be as specific as needed type: str - potential type, e.g., 'bond', 'angle', 'dihedral', 'improper dihedral', 'nonbonded' functional_form: str…",
    )

Potential._m_definition.cls = Potential


class AngleDihedralCouplingPotential(Potential):
    """Section containing information about angle-dihedral potentials. Suggested types are: linear"""

    __slots__ = ()
    coupling_constant: Quantity
    equilibrium_angle: Quantity
    equilibrium_dihedral: Quantity
    force_constant_angle: Quantity
    force_constant_dihedral: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.AngleDihedralCouplingPotential",
        {"coupling_constant": Q("coupling_constant", "float", unit="joule / radian ** 2"),
        "equilibrium_angle": Q("equilibrium_angle", "float", unit="radian"),
        "equilibrium_dihedral": Q("equilibrium_dihedral", "float", unit="radian"),
        "force_constant_angle": Q("force_constant_angle", "float", unit="joule / radian ** 2"),
        "force_constant_dihedral": Q("force_constant_dihedral", "float", unit="joule / radian ** 2")},
        {},
        "Section containing information about angle-dihedral potentials. Suggested types are: linear",
    )

AngleDihedralCouplingPotential._m_definition.cls = AngleDihedralCouplingPotential


class AnglePotential(Potential):
    """Section containing information about angle potentials. Suggested types are: harmonic, cosine, restricted_cosine, fourier_series, urey_bradley, polynomial, tabulated"""

    __slots__ = ()
    equilibrium_value: Quantity
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.AnglePotential",
        {"equilibrium_value": Q("equilibrium_value", "float", unit="radian", description="Specifies the equilibrium angle."),
        "force_constant": Q("force_constant", "float", unit="joule / radian ** 2", description="Specifies the force constant of the angle potential.")},
        {},
        "Section containing information about angle potentials. Suggested types are: harmonic, cosine, restricted_cosine, fourier_series, urey_bradley, polynomial, tabulated",
    )

AnglePotential._m_definition.cls = AnglePotential


class BondAngleCouplingPotential(Potential):
    """Section containing information about bond potentials. Suggested types are: linear"""

    __slots__ = ()
    equilibrium_angle: Quantity
    equilibrium_bond_length: Quantity
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.BondAngleCouplingPotential",
        {"equilibrium_angle": Q("equilibrium_angle", "float", unit="radian", description="Equilibrium angle $ heta_0$."),
        "equilibrium_bond_length": Q("equilibrium_bond_length", "float", unit="meter", description="Equilibrium bond length $r_0$."),
        "force_constant": Q("force_constant", "float", unit="joule / meter / radian", description="Force constant coupling bond length and angle.")},
        {},
        "Section containing information about bond potentials. Suggested types are: linear",
    )

BondAngleCouplingPotential._m_definition.cls = BondAngleCouplingPotential


class BondPotential(Potential):
    """Section containing information about bond potentials. Suggested types are: harmonic, cubic, polynomial, Morse, fene, tabulated"""

    __slots__ = ()
    equilibrium_value: Quantity
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.BondPotential",
        {"equilibrium_value": Q("equilibrium_value", "float", unit="meter", description="Specifies the equilibrium bond distance."),
        "force_constant": Q("force_constant", "float", unit="joule / meter ** 2", description="Specifies the force constant of the bond potential.")},
        {},
        "Section containing information about bond potentials. Suggested types are: harmonic, cubic, polynomial, Morse, fene, tabulated",
    )

BondPotential._m_definition.cls = BondPotential


class CosineAngle(AnglePotential):
    """Section containing information about a Cosine angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta \\left[ \\cos(\\theta) - \\cos(\\theta_0) \\right]^2 + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value` of…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.CosineAngle",
        {},
        {},
        "Section containing information about a Cosine angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta \\left[ \\cos(\\theta) - \\cos(\\theta_0) \\right]^2 + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value` of…",
    )

CosineAngle._m_definition.cls = CosineAngle


class CubicBond(BondPotential):
    """Section containing information about a Cubic bond potential: $V(r) = \\frac{1}{2} k_r (r - r_0)^2 + \\frac{1}{3} k_c (r - r_0)^3 + C$, where $k_r$ is the (harmonic) `force_constant`, $k_c$ is the `force_constant_cubic`, and $r_0$ is the…"""

    __slots__ = ()
    force_constant_cubic: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.CubicBond",
        {"force_constant_cubic": Q("force_constant_cubic", "float", unit="joule / meter ** 3", description="Specifies the cubic force constant of the bond potential.")},
        {},
        "Section containing information about a Cubic bond potential: $V(r) = \\frac{1}{2} k_r (r - r_0)^2 + \\frac{1}{3} k_c (r - r_0)^3 + C$, where $k_r$ is the (harmonic) `force_constant`, $k_c$ is the `force_constant_cubic`, and $r_0$ is the…",
    )

CubicBond._m_definition.cls = CubicBond


class DihedralPotential(Potential):
    """Section containing information about dihedral potentials. Suggested types are: fourier_series, tabulated"""

    __slots__ = ()
    equilibrium_value: Quantity
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.DihedralPotential",
        {"equilibrium_value": Q("equilibrium_value", "float", unit="radian", description="Specifies the equilibrium dihedral angle."),
        "force_constant": Q("force_constant", "float", unit="joule / radian ** 2", description="Specifies the force constant of the dihedral angle potential.")},
        {},
        "Section containing information about dihedral potentials. Suggested types are: fourier_series, tabulated",
    )

DihedralPotential._m_definition.cls = DihedralPotential


class FeneBond(BondPotential):
    """Section containing information about a FENE potential: $V(r) = -\\frac{1}{2} k R_0^2 \\ln \\left[ 1 - \\left( \\frac{r - r_0}{R_0} \\right)^2 \\right] + C$, $k$ is the `force_constant`, $r_0$ is the `equilibrium_value` of $r$, and $R_0$ is the…"""

    __slots__ = ()
    maximum_extension: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.FeneBond",
        {"maximum_extension": Q("maximum_extension", "float", unit="meter", description="Specifies the maximum extension beyond the equilibrium bond distance.")},
        {},
        "Section containing information about a FENE potential: $V(r) = -\\frac{1}{2} k R_0^2 \\ln \\left[ 1 - \\left( \\frac{r - r_0}{R_0} \\right)^2 \\right] + C$, $k$ is the `force_constant`, $r_0$ is the `equilibrium_value` of $r$, and $R_0$ is the…",
    )

FeneBond._m_definition.cls = FeneBond


class ForceCalculations(NumericalSettings):
    """Section containing the parameters describing how a ForceField model is evaluated during a simulation."""

    __slots__ = ()
    coulomb_cutoff: Quantity
    coulomb_type: str
    neighbor_update_cutoff: Quantity
    neighbor_update_frequency: int
    vdw_cutoff: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ForceCalculations",
        {"coulomb_cutoff": Q("coulomb_cutoff", "float", unit="meter", description="Cutoff for calculating short-ranged Coulomb forces."),
        "coulomb_type": Q("coulomb_type", "enum", values=('cutoff', 'ewald', 'multilevel_summation', 'particle_mesh_ewald', 'particle_particle_particle_mesh', 'reaction_field'), description="Method used for calculating long-ranged Coulomb forces."),
        "neighbor_update_cutoff": Q("neighbor_update_cutoff", "float", unit="meter", description="The distance cutoff for determining the neighbor list."),
        "neighbor_update_frequency": Q("neighbor_update_frequency", "int", description="Number of timesteps between updating the neighbor list."),
        "vdw_cutoff": Q("vdw_cutoff", "float", unit="meter", description="Cutoff for calculating VDW forces.")},
        {},
        "Section containing the parameters describing how a ForceField model is evaluated during a simulation.",
    )

ForceCalculations._m_definition.cls = ForceCalculations


class ModelMethod(BaseModelMethod):
    """A base section for the method-defining choices of a simulation. Store here choices that change the target Hamiltonian, governing equations, ansatz, or physical approximation used by the simulation. Numerical controls for discretization,…"""

    __slots__ = ()
    contributions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.ModelMethod",
        {},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.model_method.HamiltonianTerm", True)},
        "A base section for the method-defining choices of a simulation. Store here choices that change the target Hamiltonian, governing equations, ansatz, or physical approximation used by the simulation. Numerical controls for discretization,…",
    )

ModelMethod._m_definition.cls = ModelMethod


class ForceField(ModelMethod):
    """Section containing the parameters of a (classical, particle-based) force field model. Typical `numerical_settings` are ForceCalculations and ParticleParametersContainer. Lists of interactions by type and, if available, corresponding…"""

    __slots__ = ()
    kimid: str
    contributions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ForceField",
        {"kimid": Q("kimid", "str", description="Reference to a model stored on the OpenKim database.")},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.force_field.Potential", True)},
        "Section containing the parameters of a (classical, particle-based) force field model. Typical `numerical_settings` are ForceCalculations and ParticleParametersContainer. Lists of interactions by type and, if available, corresponding…",
    )

ForceField._m_definition.cls = ForceField


class HarmonicAngle(AnglePotential):
    """Section containing information about a Harmonic angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta (\\theta - \\theta_0)^2 + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value` of the angle $\\theta$. $C$…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.HarmonicAngle",
        {},
        {},
        "Section containing information about a Harmonic angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta (\\theta - \\theta_0)^2 + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value` of the angle $\\theta$. $C$…",
    )

HarmonicAngle._m_definition.cls = HarmonicAngle


class HarmonicAngleDihedralCoupling(AngleDihedralCouplingPotential):
    """Harmonic form of an angle–dihedral coupling potential: $V = k_1(\\theta - \\theta_0)^2 + k_2(\\phi - \\phi_0)^2 + k_3(\\theta - \\theta_0)(\\phi - \\phi_0)$"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.HarmonicAngleDihedralCoupling",
        {},
        {},
        "Harmonic form of an angle–dihedral coupling potential: $V = k_1(\\theta - \\theta_0)^2 + k_2(\\phi - \\phi_0)^2 + k_3(\\theta - \\theta_0)(\\phi - \\phi_0)$",
    )

HarmonicAngleDihedralCoupling._m_definition.cls = HarmonicAngleDihedralCoupling


class HarmonicBond(BondPotential):
    """Section containing information about a Harmonic bond potential: $V(r) = \\frac{1}{2} k_r (r - r_0)^2 + C$, where $k_r$ is the `force_constant` and $r_0$ is the `equilibrium_value` of $r$. $C$ is an arbitrary constant (not stored)."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.HarmonicBond",
        {},
        {},
        "Section containing information about a Harmonic bond potential: $V(r) = \\frac{1}{2} k_r (r - r_0)^2 + C$, where $k_r$ is the `force_constant` and $r_0$ is the `equilibrium_value` of $r$. $C$ is an arbitrary constant (not stored).",
    )

HarmonicBond._m_definition.cls = HarmonicBond


class ImproperDihedralPotential(DihedralPotential):
    """Section containing information about improper dihedral potentials. Suggested types are: ..."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ImproperDihedralPotential",
        {},
        {},
        "Section containing information about improper dihedral potentials. Suggested types are: ...",
    )

ImproperDihedralPotential._m_definition.cls = ImproperDihedralPotential


class HarmonicImproper(ImproperDihedralPotential):
    """Section for harmonic improper dihedral potential: $V(\\omega) = \\frac{1}{2} k (\\omega - \\omega_0)^2 + C$"""

    __slots__ = ()
    equilibrium_value: Quantity
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.HarmonicImproper",
        {"equilibrium_value": Q("equilibrium_value", "float", unit="radian", description="Equilibrium improper angle $\\omega_0$."),
        "force_constant": Q("force_constant", "float", unit="joule / radian ** 2", description="Force constant $k$.")},
        {},
        "Section for harmonic improper dihedral potential: $V(\\omega) = \\frac{1}{2} k (\\omega - \\omega_0)^2 + C$",
    )

HarmonicImproper._m_definition.cls = HarmonicImproper


class LinearAngle(AnglePotential):
    """Section containing information about a linear angle potential: $V(\\theta) = k_\\theta (\\theta - \\theta_0) + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value`. $C$ is an arbitrary constant (not stored)."""

    __slots__ = ()
    force_constant: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.LinearAngle",
        {"force_constant": Q("force_constant", "float", unit="joule / radian", description="Specifies the force constant of the angle potential.")},
        {},
        "Section containing information about a linear angle potential: $V(\\theta) = k_\\theta (\\theta - \\theta_0) + C$, where $k_\\theta$ is the `force_constant` and $\\theta_0$ is the `equilibrium_value`. $C$ is an arbitrary constant (not stored).",
    )

LinearAngle._m_definition.cls = LinearAngle


class LinearBondAngleCoupling(BondAngleCouplingPotential):
    """Section containing a linear bond–angle coupling potential: $V(r, \\theta) = k (r - r_0)(\\theta - \\theta_0) + C$, where $r_0$ and $\\theta_0$ are the equilibrium values."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.LinearBondAngleCoupling",
        {},
        {},
        "Section containing a linear bond–angle coupling potential: $V(r, \\theta) = k (r - r_0)(\\theta - \\theta_0) + C$, where $r_0$ and $\\theta_0$ are the equilibrium values.",
    )

LinearBondAngleCoupling._m_definition.cls = LinearBondAngleCoupling


class MorseBond(BondPotential):
    """Section containing information about a Morse potential: $V(r) = D \\left[ 1 - e^{-a(r - r_0)} \\right]^2 + C$, where $a = sqrt(k/2D)$ is the `well_steepness`, with `force constant` k. D is the `well_depth`, and r_0 is the…"""

    __slots__ = ()
    well_depth: Quantity
    well_steepness: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.MorseBond",
        {"well_depth": Q("well_depth", "float", unit="joule", description="Specifies the depth of the potential well."),
        "well_steepness": Q("well_steepness", "float", unit="1 / meter", description="Specifies the steepness of the potential well.")},
        {},
        "Section containing information about a Morse potential: $V(r) = D \\left[ 1 - e^{-a(r - r_0)} \\right]^2 + C$, where $a = sqrt(k/2D)$ is the `well_steepness`, with `force constant` k. D is the `well_depth`, and r_0 is the…",
    )

MorseBond._m_definition.cls = MorseBond


class ParameterEntry(_data.ArchiveSection):
    """Generic section defining a parameter name and value"""

    __slots__ = ()
    name: str
    unit: str
    value: str
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ParameterEntry",
        {"name": Q("name", "str", description="Name of the parameter."),
        "unit": Q("unit", "str", description="Unit of the parameter as a string."),
        "value": Q("value", "str", description="Value of the parameter as a string.")},
        {},
        "Generic section defining a parameter name and value",
    )

ParameterEntry._m_definition.cls = ParameterEntry


class ParticleParameters(_data.ArchiveSection):
    """Force field parameters for one atom type. `species_scope` holds forward references from this entry to every `ParticleState` instance assigned this type, mirroring the pattern of `BasisSetComponent.species_scope`. `species_scope` is…"""

    __slots__ = ()
    effective_mass: Quantity
    partial_charge: Quantity
    particle_type: str
    species_scope: list[ArchiveReference]
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ParticleParameters",
        {"effective_mass": Q("effective_mass", "float", unit="kilogram", description="Effective mass assigned in this `AtomParameters` entry for the referenced `ParticleState` instance, as a force field parameter. May differ from the standard atomic mass when force-field parameterization adjusts masses for numerical…"),
        "partial_charge": Q("partial_charge", "float", unit="elementary_charge", description="Partial charge assigned in this `AtomParameters` entry for the referenced `ParticleState` instance, as a force field parameter. Adjusted from formal/ oxidation charges to model electrostatic interactions within the context of the force…"),
        "particle_type": Q("particle_type", "str", description="Force field particle type label as defined by the force field (e.g. `'CT'`, `'OW'`, `'HW'` in AMBER/CHARMM). Multiple particles in `species_scope` may share this label. This identifier is part of the force-field parameterization, not…"),
        "species_scope": Q("species_scope", "reference", shape=('*',), description="References to the `ParticleState` instances assigned this particle type. Resolved by `ParticleParametersContainer.normalize()` from `particle_type` matching against `ParticleState.label` in the representative `ModelSystem`.")},
        {},
        "Force field parameters for one atom type. `species_scope` holds forward references from this entry to every `ParticleState` instance assigned this type, mirroring the pattern of `BasisSetComponent.species_scope`. `species_scope` is…",
    )

ParticleParameters._m_definition.cls = ParticleParameters


class ParticleParametersContainer(NumericalSettings):
    """Numerical-settings container for per-particle force field parameters grouped by particle type. Each `ParticleParameters` subsection covers all particles of one FF particle type via `species_scope` (references to `ParticleState` instances)."""

    __slots__ = ()
    particle_parameters: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.ParticleParametersContainer",
        {},
        {"particle_parameters": S("particle_parameters", "nomad_simulations.schema_packages.force_field.ParticleParameters", True)},
        "Numerical-settings container for per-particle force field parameters grouped by particle type. Each `ParticleParameters` subsection covers all particles of one FF particle type via `species_scope` (references to `ParticleState` instances).",
    )

ParticleParametersContainer._m_definition.cls = ParticleParametersContainer


class PeriodicDihedral(DihedralPotential):
    """Section for periodic proper dihedral potential: $V(\\phi) = \\frac{1}{2} k [1 + \\cos(n \\phi - \\delta)] + C$"""

    __slots__ = ()
    force_constant: Quantity
    multiplicity: int
    phase_shift: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PeriodicDihedral",
        {"force_constant": Q("force_constant", "float", unit="joule", description="Amplitude $k$."),
        "multiplicity": Q("multiplicity", "int", description="Periodicity $n$."),
        "phase_shift": Q("phase_shift", "float", unit="radian", description="Phase shift $\\delta$.")},
        {},
        "Section for periodic proper dihedral potential: $V(\\phi) = \\frac{1}{2} k [1 + \\cos(n \\phi - \\delta)] + C$",
    )

PeriodicDihedral._m_definition.cls = PeriodicDihedral


class PeriodicImproper(ImproperDihedralPotential):
    """Section for periodic improper dihedral potential: $V(\\omega) = \\frac{1}{2} k [1 + \\cos(n \\omega - \\delta)] + C$"""

    __slots__ = ()
    force_constant: Quantity
    multiplicity: int
    phase_shift: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PeriodicImproper",
        {"force_constant": Q("force_constant", "float", unit="joule", description="Amplitude $k$."),
        "multiplicity": Q("multiplicity", "int", description="Periodicity $n$."),
        "phase_shift": Q("phase_shift", "float", unit="radian", description="Phase shift $\\delta$.")},
        {},
        "Section for periodic improper dihedral potential: $V(\\omega) = \\frac{1}{2} k [1 + \\cos(n \\omega - \\delta)] + C$",
    )

PeriodicImproper._m_definition.cls = PeriodicImproper


class PolynomialPotential(Potential):
    """Abstract class for potentials with polynomial form: $V(x) = [\\left k_1 (x - x_0) + k_2 (x - x_0)^2 + x_3 (x - x_0)^3 + \\dots + C$, where $\\{x_1, x_2, x_3 \\dots}$ are the `force_constants` for each term in the polynomial expression and…"""

    __slots__ = ()
    force_constants: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PolynomialPotential",
        {},
        {"force_constants": S("force_constants", "nomad_simulations.schema_packages.force_field.PolynomialForceConstant", True)},
        "Abstract class for potentials with polynomial form: $V(x) = [\\left k_1 (x - x_0) + k_2 (x - x_0)^2 + x_3 (x - x_0)^3 + \\dots + C$, where $\\{x_1, x_2, x_3 \\dots}$ are the `force_constants` for each term in the polynomial expression and…",
    )

PolynomialPotential._m_definition.cls = PolynomialPotential


class PolynomialAngle(PolynomialPotential, AnglePotential):
    """Section containing information about a polynomial angle potential:"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PolynomialAngle",
        {},
        {},
        "Section containing information about a polynomial angle potential:",
    )

PolynomialAngle._m_definition.cls = PolynomialAngle


class PolynomialBond(PolynomialPotential, BondPotential):
    """Section containing information about a polynomial bond potential:"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PolynomialBond",
        {},
        {},
        "Section containing information about a polynomial bond potential:",
    )

PolynomialBond._m_definition.cls = PolynomialBond


class PolynomialForceConstant(ParameterEntry):
    """Section defining a force constant for a potential of polynomial form."""

    __slots__ = ()
    exponent: int
    name: str
    value: float
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.PolynomialForceConstant",
        {"exponent": Q("exponent", "int", description="Exponent for this term in the polynomial."),
        "name": Q("name", "str", description="Name of the force constant."),
        "value": Q("value", "float", description="Value of the force constant.")},
        {},
        "Section defining a force constant for a potential of polynomial form.",
    )

PolynomialForceConstant._m_definition.cls = PolynomialForceConstant


class RestrictedCosineAngle(AnglePotential):
    """Section containing information about a Restricted Cosine angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta \\frac{\\left[ \\cos(\\theta) - \\cos(\\theta_0) \\right]^2}{\\sin^2(\\theta)} + C$, where $k_\\theta$ is the `force_constant` and…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.RestrictedCosineAngle",
        {},
        {},
        "Section containing information about a Restricted Cosine angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta \\frac{\\left[ \\cos(\\theta) - \\cos(\\theta_0) \\right]^2}{\\sin^2(\\theta)} + C$, where $k_\\theta$ is the `force_constant` and…",
    )

RestrictedCosineAngle._m_definition.cls = RestrictedCosineAngle


class RyckaertBellemansDihedral(DihedralPotential):
    """Ryckaert-Bellemans dihedral: $V(\\phi) = \\sum_{n=0}^{5} C_n \\cos^n(\\phi)$"""

    __slots__ = ()
    coefficients: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.RyckaertBellemansDihedral",
        {"coefficients": Q("coefficients", "float", unit="joule", shape=(6,), description="Coefficients $C_0$ through $C_5$.")},
        {},
        "Ryckaert-Bellemans dihedral: $V(\\phi) = \\sum_{n=0}^{5} C_n \\cos^n(\\phi)$",
    )

RyckaertBellemansDihedral._m_definition.cls = RyckaertBellemansDihedral


class TabulatedPotential(Potential):
    """Abstract class for tabulated potentials. The value of the potential and/or force is stored for a set of corresponding bin distances. The units for bins and forces should be set in the individual subclasses."""

    __slots__ = ()
    bins: list[float]
    energies: Quantity
    forces: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.TabulatedPotential",
        {"bins": Q("bins", "float", shape=('*',), description="List of bin angles."),
        "energies": Q("energies", "float", unit="joule", shape=('*',), description="List of energy values associated with each bin."),
        "forces": Q("forces", "float", shape=('*',), description="List of force values associated with each bin.")},
        {},
        "Abstract class for tabulated potentials. The value of the potential and/or force is stored for a set of corresponding bin distances. The units for bins and forces should be set in the individual subclasses.",
    )

TabulatedPotential._m_definition.cls = TabulatedPotential


class TabulatedAngle(AnglePotential, TabulatedPotential):
    """Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances."""

    __slots__ = ()
    bins: Quantity
    forces: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.TabulatedAngle",
        {"bins": Q("bins", "float", unit="radian", shape=('*',), description="List of bin angles."),
        "forces": Q("forces", "float", unit="joule / radian", shape=('*',), description="List of force values associated with each bin.")},
        {},
        "Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances.",
    )

TabulatedAngle._m_definition.cls = TabulatedAngle


class TabulatedBond(TabulatedPotential, BondPotential):
    """Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances."""

    __slots__ = ()
    bins: Quantity
    forces: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.TabulatedBond",
        {"bins": Q("bins", "float", unit="meter", shape=('*',), description="List of bin distances."),
        "forces": Q("forces", "float", unit="joule / meter", shape=('*',), description="List of force values associated with each bin.")},
        {},
        "Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances.",
    )

TabulatedBond._m_definition.cls = TabulatedBond


class TabulatedDihedral(DihedralPotential, TabulatedPotential):
    """Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances."""

    __slots__ = ()
    bins: Quantity
    forces: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.TabulatedDihedral",
        {"bins": Q("bins", "float", unit="radian", shape=('*',), description="List of bin dihedral angles."),
        "forces": Q("forces", "float", unit="joule / radian", shape=('*',), description="List of force values associated with each bin.")},
        {},
        "Section containing information about a tabulated bond potential. The value of the potential and/or force is stored for a set of corresponding bin distances.",
    )

TabulatedDihedral._m_definition.cls = TabulatedDihedral


class UreyBradleyAngle(AnglePotential):
    """Section containing information about a Urey-Bradley angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta (\\theta - \\theta_0)^2 + \\frac{1}{2} k_{13} (r_{13} - r_{13}^0)^2 + C$, where where $k_\\theta$ is the `force_constant` and $\\theta_0$…"""

    __slots__ = ()
    equilibrium_value_UB: Quantity
    force_constant_UB: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.force_field.UreyBradleyAngle",
        {"equilibrium_value_UB": Q("equilibrium_value_UB", "float", unit="meter", description="Specifies the equilibrium 1-3 distance."),
        "force_constant_UB": Q("force_constant_UB", "float", unit="joule / meter ** 2", description="Specifies the force constant of the potential.")},
        {},
        "Section containing information about a Urey-Bradley angle potential: $V(\\theta) = \\frac{1}{2} k_\\theta (\\theta - \\theta_0)^2 + \\frac{1}{2} k_{13} (r_{13} - r_{13}^0)^2 + C$, where where $k_\\theta$ is the `force_constant` and $\\theta_0$…",
    )

UreyBradleyAngle._m_definition.cls = UreyBradleyAngle


class BaseSimulation(_basesections.Activity, SimulationTime):
    """A computational simulation that produces output data from a given input model system and input methodological parameters."""

    __slots__ = ()
    finished_without_errors: bool
    program: Program
    _m_definition = D(
        "nomad_simulations.schema_packages.general.BaseSimulation",
        {"finished_without_errors": Q("finished_without_errors", "bool", description="Indicates whether this code run terminated without error (true), or if it exited with an error code unequal to zero (false).")},
        {"program": S("program", "nomad_simulations.schema_packages.general.Program", False)},
        "A computational simulation that produces output data from a given input model system and input methodological parameters.",
    )

BaseSimulation._m_definition.cls = BaseSimulation


class Program(_basesections.Entity):
    """A base section used to specify a well-defined program used for computation. Synonyms: - code - software"""

    __slots__ = ()
    compilation_host: str
    compiler_name: str
    compiler_version: str
    link: str
    name: str
    subroutine_name_internal: str
    version: str
    version_internal: str
    warnings: list[str]
    _m_definition = D(
        "nomad_simulations.schema_packages.general.Program",
        {"compilation_host": Q("compilation_host", "str", description="Specifies the host on which the program was compiled."),
        "compiler_name": Q("compiler_name", "str", description="Name of the compiler that was used to compile the program code."),
        "compiler_version": Q("compiler_version", "str", description="Version of the compiler that was used to compile the program code."),
        "link": Q("link", "str", description="Website link to the program in published information."),
        "name": Q("name", "str", description="The name of the program."),
        "subroutine_name_internal": Q("subroutine_name_internal", "str", description="Specifies the name of the subroutine of the program at large. This only applies when the routine produced (almost) all of the output, so the naming is representative. This naming is mostly meant for users who are familiar with the…"),
        "version": Q("version", "str", description="The version label of the program."),
        "version_internal": Q("version_internal", "str", description="Specifies a program version tag used internally for development purposes. Any kind of tagging system is supported, including git commit hashes."),
        "warnings": Q("warnings", "str", shape=('*',), description="Warnings emitted by the code.")},
        {},
        "A base section used to specify a well-defined program used for computation. Synonyms: - code - software",
    )

Program._m_definition.cls = Program


class Simulation(BaseSimulation, _data.EntryData):
    """A `Simulation` is a computational calculation that produces output data from a given input model system and input (model) methodological parameters. The output properties obtained from the simulation are stored in a list under `outputs`."""

    __slots__ = ()
    representative_system_index: int
    model_method: SectionList
    model_system: SectionList
    outputs: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.general.Simulation",
        {"representative_system_index": Q("representative_system_index", "int", description="The index of the \"representative system\" in the `model_system` list.")},
        {"model_method": S("model_method", "nomad_simulations.schema_packages.model_method.ModelMethod", True),
        "model_system": S("model_system", "nomad_simulations.schema_packages.model_system.ModelSystem", True),
        "outputs": S("outputs", "nomad_simulations.schema_packages.outputs.Outputs", True)},
        "A `Simulation` is a computational calculation that produces output data from a given input model system and input (model) methodological parameters. The output properties obtained from the simulation are stored in a list under `outputs`.",
    )

Simulation._m_definition.cls = Simulation


class ActiveSpace(_data.ArchiveSection):
    """Minimal active-space definition for multiconfigurational quantum chemistry. Captures just the counts and labeling needed to identify the orbital/electron subspace used by CASSCF/CASPT2-style calculations."""

    __slots__ = ()
    n_active_electrons: int
    n_active_orbitals: int
    orbital_space_type: str
    ras1_max_holes: int
    ras1_n_orbitals: int
    ras2_n_orbitals: int
    ras3_max_particles: int
    ras3_n_orbitals: int
    selection_method: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.ActiveSpace",
        {"n_active_electrons": Q("n_active_electrons", "int", description="Total electrons assigned to the active space."),
        "n_active_orbitals": Q("n_active_orbitals", "int", description="Number of spatial orbitals in the active space (same orbitals available to both spin channels). Mirrors the CAS/RAS definition used in the corresponding input."),
        "orbital_space_type": Q("orbital_space_type", "enum", values=('CAS', 'RAS'), description="Partitioning scheme used for the active space: - CAS: complete active space - RAS: restricted active space"),
        "ras1_max_holes": Q("ras1_max_holes", "int", description="Maximum number of holes allowed in RAS1 (electrons that may be excited out of the nominally doubly occupied subspace)."),
        "ras1_n_orbitals": Q("ras1_n_orbitals", "int", description="Number of orbitals in the RAS1 (hole-restricted) subspace."),
        "ras2_n_orbitals": Q("ras2_n_orbitals", "int", description="Number of orbitals in the RAS2 (fully flexible) subspace."),
        "ras3_max_particles": Q("ras3_max_particles", "int", description="Maximum number of electrons allowed in RAS3 (electrons that may be excited into the nominally empty subspace)."),
        "ras3_n_orbitals": Q("ras3_n_orbitals", "int", description="Number of orbitals in the RAS3 (particle-restricted) subspace."),
        "selection_method": Q("selection_method", "enum", values=('AVAS', 'UNO', 'localized', 'manual'), description="Procedure used to choose the active space. Choose 'manual' when the selection method is not known.")},
        {},
        "Minimal active-space definition for multiconfigurational quantum chemistry. Captures just the counts and labeling needed to identify the orbital/electron subspace used by CASSCF/CASPT2-style calculations.",
    )

ActiveSpace._m_definition.cls = ActiveSpace


class ModelMethodElectronic(ModelMethod):
    """A base section used to define the parameters of a model Hamiltonian used in electronic structure calculations (TB, DFT, GW, BSE, DMFT, etc). Writing the Hamiltonian as $H = H_{0} + \\sum_{i} H_{i}$, the additive terms $H_{i}$ (dispersion…"""

    __slots__ = ()
    is_spin_polarized: bool
    relativity: RelativityModel
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.ModelMethodElectronic",
        {"is_spin_polarized": Q("is_spin_polarized", "bool", description="If the simulation is done considering the spin degrees of freedom (then there are two spin channels, 'down' and 'up') or not.")},
        {"relativity": S("relativity", "nomad_simulations.schema_packages.model_method.RelativityModel", False)},
        "A base section used to define the parameters of a model Hamiltonian used in electronic structure calculations (TB, DFT, GW, BSE, DMFT, etc). Writing the Hamiltonian as $H = H_{0} + \\sum_{i} H_{i}$, the additive terms $H_{i}$ (dispersion…",
    )

ModelMethodElectronic._m_definition.cls = ModelMethodElectronic


class DFT(ModelMethodElectronic):
    """A base section used to define the parameters used in a density functional theory (DFT) calculation. DFT-specific Hamiltonian terms (e.g. `SelfInteractionCorrection`, `NonlocalCorrelation`) are stored under `contributions`."""

    __slots__ = ()
    jacobs_ladder: str
    reference_form: str
    xc: XCFunctional
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.DFT",
        {"jacobs_ladder": Q("jacobs_ladder", "enum", values=('GGA', 'LDA', 'hybrid-GGA', 'hybrid-meta-GGA', 'meta-GGA', 'unavailable'), description="Highest Jacob's ladder rung present among XC components. See: - https://doi.org/10.1063/1.1390175 (original paper) - https://doi.org/10.1103/PhysRevLett.91.146401 (meta-GGA)"),
        "reference_form": Q("reference_form", "enum", values=('RKS', 'ROKS', 'UKS'), description="Kohn-Sham reference form used for the DFT calculation.")},
        {"xc": S("xc", "nomad_simulations.schema_packages.model_method.XCFunctional", False)},
        "A base section used to define the parameters used in a density functional theory (DFT) calculation. DFT-specific Hamiltonian terms (e.g. `SelfInteractionCorrection`, `NonlocalCorrelation`) are stored under `contributions`.",
    )

DFT._m_definition.cls = DFT


class BSDFT(DFT):
    """Broken-symmetry density functional theory calculation. This class specializes a DFT calculation to represent a symmetry-broken, collinear, unrestricted Kohn-Sham reference without linking to the high-spin reference. Workflow-level…"""

    __slots__ = ()
    total_spin_projection: int
    spin_centers: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.BSDFT",
        {"total_spin_projection": Q("total_spin_projection", "int", description="Total spin projection M_S of the broken-symmetry reference, stored in doubled form to preserve half-integer values (e.g. M_S = 1/2 is stored as 1). This is not the total spin quantum number S of a spin eigenstate.")},
        {"spin_centers": S("spin_centers", "nomad_simulations.schema_packages.model_method.BrokenSymmetryCenter", True)},
        "Broken-symmetry density functional theory calculation. This class specializes a DFT calculation to represent a symmetry-broken, collinear, unrestricted Kohn-Sham reference without linking to the high-spin reference. Workflow-level…",
    )

BSDFT._m_definition.cls = BSDFT


class ExcitedStateMethodology(ModelMethodElectronic):
    """A base section used to define the parameters typical of excited-state calculations. "ExcitedStateMethodology" mainly refers to methodologies which consider many-body effects as a perturbation of the original DFT Hamiltonian. These are:…"""

    __slots__ = ()
    broadening: Quantity
    n_empty_states: int
    n_states: int
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.ExcitedStateMethodology",
        {"broadening": Q("broadening", "float", unit="joule", description="Lifetime broadening applied to the spectra in full-width at half maximum for excited-state calculations."),
        "n_empty_states": Q("n_empty_states", "int", description="Number of empty states used to calculate the excitations. This quantity is complementary to `n_states`."),
        "n_states": Q("n_states", "int", description="Number of states used to calculate the excitations.")},
        {},
        "A base section used to define the parameters typical of excited-state calculations. \"ExcitedStateMethodology\" mainly refers to methodologies which consider many-body effects as a perturbation of the original DFT Hamiltonian. These are:…",
    )

ExcitedStateMethodology._m_definition.cls = ExcitedStateMethodology


class BSE(ExcitedStateMethodology):
    """A base section used to define the parameters of a BSE calculation."""

    __slots__ = ()
    screening_ref: ArchiveReference
    solver: str
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.BSE",
        {"screening_ref": Q("screening_ref", "reference", description="Reference to the `Screening` section that the BSE calculation used to obtain the screened Coulomb interactions."),
        "solver": Q("solver", "enum", values=('Full-diagonalization', 'GMRES', 'Lanczos-Haydock', 'SLEPc', 'TDA'), description="Solver algotithm used to diagonalize the BSE Hamiltonian."),
        "type": Q("type", "enum", values=('IP', 'RPA', 'Singlet', 'Triplet'), description="Type of the BSE Hamiltonian solved:")},
        {},
        "A base section used to define the parameters of a BSE calculation.",
    )

BSE._m_definition.cls = BSE


class BaseMultireferenceMethod(ModelMethodElectronic):
    """Shared multireference parameters (active space, state-averaging, symmetry)."""

    __slots__ = ()
    n_roots_per_multiplicity: list[int]
    n_state_groups: int
    state_multiplicities: list[int]
    state_treatment: str
    state_weights: list[float]
    symmetry_label: str
    active_space: ActiveSpace
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.BaseMultireferenceMethod",
        {"n_roots_per_multiplicity": Q("n_roots_per_multiplicity", "int", shape=('n_state_groups',), description="Number of roots requested for each entry in `state_multiplicities` (e.g., [10,15] to represent 10 triplet and 15 singlet roots in a shared active space)."),
        "n_state_groups": Q("n_state_groups", "int", description="Number of state groups specified (typically one per spin multiplicity). Mirrors the length of `state_multiplicities` and `n_roots_per_multiplicity` inputs such as `mult 3,1` / `nroots 10,15`."),
        "state_multiplicities": Q("state_multiplicities", "int", shape=('n_state_groups',), description="Spin multiplicity (2S+1) for each state group (e.g., [3,1] for triplet/singlet). Use together with `n_roots_per_multiplicity` to map how many roots are taken for each multiplicity in the active space."),
        "state_treatment": Q("state_treatment", "enum", values=('state_averaged', 'state_specific'), description="Whether the reference wavefunction is optimized for a single state or averaged over multiple states."),
        "state_weights": Q("state_weights", "float", shape=('*',), description="Optional weights applied to individual states for state-averaged references. When provided, the flattened order should follow the multiplicity groups implied by `state_multiplicities` and `n_roots_per_multiplicity`."),
        "symmetry_label": Q("symmetry_label", "str", description="Symmetry irrep label used for this calculation, if symmetry constraints or labels were applied.")},
        {"active_space": S("active_space", "nomad_simulations.schema_packages.model_method.ActiveSpace", False)},
        "Shared multireference parameters (active space, state-averaging, symmetry).",
    )

BaseMultireferenceMethod._m_definition.cls = BaseMultireferenceMethod


class BrokenSymmetryCenter(_data.ArchiveSection):
    """Atom-centered local spin assignment used to describe a broken-symmetry DFT reference."""

    __slots__ = ()
    atom_ref: ArchiveReference
    label: str
    spin_state: BaseSpinOrbitalState
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.BrokenSymmetryCenter",
        {"atom_ref": Q("atom_ref", "reference", description="Reference to the atom/site participating in the broken-symmetry assignment."),
        "label": Q("label", "str", description="Optional code- or parser-specific identifier for the spin center.")},
        {"spin_state": S("spin_state", "nomad_simulations.schema_packages.atoms_state.BaseSpinOrbitalState", False)},
        "Atom-centered local spin assignment used to describe a broken-symmetry DFT reference.",
    )

BrokenSymmetryCenter._m_definition.cls = BrokenSymmetryCenter


class CC(ModelMethodElectronic):
    """A base section used to define the parameters of a Coupled Cluster calculation. A standard schema is defined, though the most common cases can be summarized in the `type` quantity."""

    __slots__ = ()
    excitation_order: list[int]
    explicit_correlation: str
    perturbative_correction: str
    perturbative_correction_order: list[int]
    type: str
    local_correlation: LocalCorrelation
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.CC",
        {"excitation_order": Q("excitation_order", "int", shape=('*',), description="The excitation orders explicitly included in the cluster operator, e.g. [1,2] for CCSD. - 1 = singles - 2 = doubles - 3 = triples - 4 = quadruples, etc. Example: CCSDT => [1, 2, 3]."),
        "explicit_correlation": Q("explicit_correlation", "enum", values=('F12', 'F12a', 'F12b', 'F12c', 'R12'), description="Explicit correlation treatment. These methods introduce the interelectronic distance coordinate directly into the wavefunction to treat dynamical electron correlation. It can be added linearly (R12) or exponentially (F12)."),
        "perturbative_correction": Q("perturbative_correction", "enum", values=('(Q)', '(T)', '(T0)', '[T0]', '[T]'), description="Label for the perturbative corrections: - '(T)' : standard perturbative triples - '[T]' : Brueckner-based or other variant - '(T0)' : approximate version of (T) - '[T0]' : approximate, typically for Brueckner references - '(Q)' :…"),
        "perturbative_correction_order": Q("perturbative_correction_order", "int", shape=('*',), description="The excitation orders included only in a perturbative manner. For instance, in CCSD(T), singles and doubles are solved iteratively, while triples appear as a perturbative correction => [3]."),
        "type": Q("type", "str", description="String labeling the Coupled Cluster flavor (e.g., CC2, CC3, CCD, CCSD, CCSDT, etc.). If a known standard approach, it might match these examples: - CC2, CC3 : approximate CC models (commonly used for excited-state calculations) - CCD :…")},
        {"local_correlation": S("local_correlation", "nomad_simulations.schema_packages.model_method.LocalCorrelation", False)},
        "A base section used to define the parameters of a Coupled Cluster calculation. A standard schema is defined, though the most common cases can be summarized in the `type` quantity.",
    )

CC._m_definition.cls = CC


class CI(ModelMethodElectronic):
    """Single-reference Configuration Interaction (CI) methods using atom-centered basis sets. This captures CI expansions built on top of a single-determinant reference (e.g., RHF/UHF/ROHF), not multireference active-space CI variants. For…"""

    __slots__ = ()
    excitation_order: list[int]
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.CI",
        {"excitation_order": Q("excitation_order", "int", shape=('*',), description="List of excitation orders included in the CI expansion (1=singles, 2=doubles, 3=triples, 4=quadruples, …)."),
        "type": Q("type", "enum", values=('CID', 'CIS', 'CISD', 'CISDT', 'CISDTQ', 'FCI', 'QCISD', 'QCISD(T)'), description="CI variant to employ")},
        {},
        "Single-reference Configuration Interaction (CI) methods using atom-centered basis sets. This captures CI expansions built on top of a single-determinant reference (e.g., RHF/UHF/ROHF), not multireference active-space CI variants. For…",
    )

CI._m_definition.cls = CI


class CoreHoleSpectra(ModelMethodElectronic):
    """A base section used to define the parameters used in a core-hole spectra calculation. This also contains reference to the specific methodological section (DFT, BSE) used to obtain the core-hole spectra."""

    __slots__ = ()
    core_hole_ref: ArchiveReference
    edge: str
    excited_state_method_ref: ArchiveReference
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.CoreHoleSpectra",
        {"core_hole_ref": Q("core_hole_ref", "reference", description="Reference to the `CoreHole` section that contains the information of the edge of the excited core-hole."),
        "edge": Q("edge", "enum", values=('K', 'L1', 'L2', 'L23', 'L3', 'M1', 'M2', 'M23', 'M3', 'M4', 'M45', 'M5', 'N1', 'N2', 'N23', 'N3', 'N4', 'N45', 'N5'), description="Edge label of the excited core-hole. This is obtained by normalization by using `core_hole_ref`."),
        "excited_state_method_ref": Q("excited_state_method_ref", "reference", description="Reference to the `ModelMethodElectronic` section (e.g., `DFT` or `BSE`) that was used to obtain the core-hole spectra."),
        "type": Q("type", "enum", values=('absorption', 'emission'), description="Type of the CoreHole excitation spectra calculated, either \"absorption\" or \"emission\".")},
        {},
        "A base section used to define the parameters used in a core-hole spectra calculation. This also contains reference to the specific methodological section (DFT, BSE) used to obtain the core-hole spectra.",
    )

CoreHoleSpectra._m_definition.cls = CoreHoleSpectra


class DMFT(ModelMethodElectronic):
    """A base section used to define the parameters of a DMFT calculation."""

    __slots__ = ()
    impurity_solver: str
    inverse_temperature: Quantity
    magnetic_state: str
    n_electrons: list[float]
    n_impurities: int
    n_orbitals: list[int]
    orbitals_ref: list[ArchiveReference]
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.DMFT",
        {"impurity_solver": Q("impurity_solver", "enum", values=('CT-AUX', 'CT-HYB', 'CT-INT', 'ED', 'IPT', 'MPS', 'NCA', 'NRG', 'OCA', 'hubbard_I', 'slave_bosons'), description="Impurity solver method used in the DMFT loop:"),
        "inverse_temperature": Q("inverse_temperature", "float", unit="1 / joule", description="Inverse temperature = 1/(kB*T)."),
        "magnetic_state": Q("magnetic_state", "enum", values=('antiferromagnetic', 'ferromagnetic', 'paramagnetic'), description="Magnetic state in which the DMFT calculation is done. This quantity can be obtained from `orbitals_ref` and their spin state."),
        "n_electrons": Q("n_electrons", "float", shape=('n_impurities',), description="Initial number of valence electrons per impurity."),
        "n_impurities": Q("n_impurities", "int", description="Number of impurities mapped from the correlated atoms in the unit cell. This defines whether the DMFT calculation is done in a single-impurity or multi-impurity run."),
        "n_orbitals": Q("n_orbitals", "int", shape=('n_impurities',), description="Number of correlated orbitals per impurity."),
        "orbitals_ref": Q("orbitals_ref", "reference", shape=('n_orbitals',), description="References to the `ElectronicState` sections that contain the orbitals information which are relevant for the `DMFT` calculation.")},
        {},
        "A base section used to define the parameters of a DMFT calculation.",
    )

DMFT._m_definition.cls = DMFT


class EmpiricalDispersionModel(HamiltonianTerm):
    """Empirical dispersion correction used together with an ab-initio method. Covers pairwise-additive (D2/D3/D3(BJ)/D4), density-dependent (TS/TS-SCS), many-body dispersion (MBD, e.g. MBD@rsSCS), and exchange-hole based XDM. In literature,…"""

    __slots__ = ()
    damping_function: str
    model: str
    xc_partner_ref: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.EmpiricalDispersionModel",
        {"damping_function": Q("damping_function", "enum", values=('BJ', 'fermi', 'rational', 'zero'), description="Short-range damping: D3{zero,BJ}, TS{fermi}, XDM{rational}."),
        "model": Q("model", "enum", values=('D2', 'D3', 'D3BJ', 'D4', 'JCHS', 'MBD', 'MBD@rsSCS', 'OBS', 'TS', 'TS-SCS', 'XDM'), description="Identifier of the empirical dispersion correction model."),
        "xc_partner_ref": Q("xc_partner_ref", "reference", description="Base XC functional used/tuned for (e.g. 'PBE', 'SCAN', 'B3LYP').")},
        {},
        "Empirical dispersion correction used together with an ab-initio method. Covers pairwise-additive (D2/D3/D3(BJ)/D4), density-dependent (TS/TS-SCS), many-body dispersion (MBD, e.g. MBD@rsSCS), and exchange-hole based XDM. In literature,…",
    )

EmpiricalDispersionModel._m_definition.cls = EmpiricalDispersionModel


class GW(ExcitedStateMethodology):
    """A base section used to define the parameters of a GW calculation."""

    __slots__ = ()
    analytical_continuation: str
    interval_qp_corrections: list[int]
    screening_ref: ArchiveReference
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.GW",
        {"analytical_continuation": Q("analytical_continuation", "enum", values=('contour_deformation', 'multi_pole', 'pade', 'ppm_FaridEngel', 'ppm_GodbyNeeds', 'ppm_HybertsenLouie', 'ppm_vonderLindenHorsh'), description="Analytical continuation approximations of the GW self-energy:"),
        "interval_qp_corrections": Q("interval_qp_corrections", "int", shape=(2,), description="Band indices (in an interval) for which the GW quasiparticle corrections are calculated."),
        "screening_ref": Q("screening_ref", "reference", description="Reference to the `Screening` section that the GW calculation used to obtain the screened Coulomb interactions."),
        "type": Q("type", "enum", values=('G0W0', 'ev-scGW', 'ev-scGW0', 'qp-scGW', 'qp-scGW0', 'scG0W', 'scGW', 'scGW0'), description="GW Hedin's self-consistency cycle:")},
        {},
        "A base section used to define the parameters of a GW calculation.",
    )

GW._m_definition.cls = GW


class HF(ModelMethodElectronic):
    """Defines a Hartree-Fock (HF) calculation. In HF theory: - RHF = Restricted Hartree-Fock, for closed-shell systems. - UHF = Unrestricted Hartree-Fock, allows different orbitals for alpha/beta spin. - ROHF = Restricted Open-Shell…"""

    __slots__ = ()
    reference_form: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.HF",
        {"reference_form": Q("reference_form", "enum", values=('RHF', 'ROHF', 'UHF'), description="Hartree-Fock reference form used for the HF calculation.")},
        {},
        "Defines a Hartree-Fock (HF) calculation. In HF theory: - RHF = Restricted Hartree-Fock, for closed-shell systems. - UHF = Unrestricted Hartree-Fock, allows different orbitals for alpha/beta spin. - ROHF = Restricted Open-Shell…",
    )

HF._m_definition.cls = HF


class HubbardInteractions(HamiltonianTerm):
    """Hubbard interaction correction to the total Hamiltonian (e.g. the +U term of DFT+U), defined by on-site interaction parameters acting on the orbitals referenced in `orbitals_ref`. As a Hamiltonian correction term, this section is stored…"""

    __slots__ = ()
    double_counting_correction: str
    j_hunds_coupling: Quantity
    j_local_exchange_interaction: Quantity
    n_orbitals: int
    name: str
    orbitals_ref: list[ArchiveReference]
    slater_integrals: Quantity
    u_effective: Quantity
    u_interaction: Quantity
    u_interorbital_interaction: Quantity
    u_matrix: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.HubbardInteractions",
        {"double_counting_correction": Q("double_counting_correction", "str", description="Name of the double counting correction algorithm applied."),
        "j_hunds_coupling": Q("j_hunds_coupling", "float", unit="joule", description="Value of the (interorbital) Hund's coupling."),
        "j_local_exchange_interaction": Q("j_local_exchange_interaction", "float", unit="joule", description="Value of the exchange interaction. In rotational invariant systems, j_local_exchange_interaction = j_hunds_coupling."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of orbitals used to define the Hubbard interactions."),
        "name": Q("name", "str", description="Name of the mathematical model. This is typically used to identify the model Hamiltonian used in the simulation. Typical standard names: 'DFT', 'TB', 'GW', 'BSE', 'DMFT', 'NMR', 'kMC'."),
        "orbitals_ref": Q("orbitals_ref", "reference", shape=('n_orbitals',), description="References to the `ElectronicState` sections that define the orbitals involved in Hubbard interactions. The ordering matches the rows/columns of `u_matrix`. Each reference can be a simple orbital (SphericalSymmetryState) or a more…"),
        "slater_integrals": Q("slater_integrals", "float", unit="joule", shape=(3,), description="Value of the Slater integrals [F0, F2, F4] in spherical harmonics used to derive the local Hubbard interactions:"),
        "u_effective": Q("u_effective", "float", unit="joule", description="Value of the effective U parameter (u_interaction - j_local_exchange_interaction)."),
        "u_interaction": Q("u_interaction", "float", unit="joule", description="Value of the (intra-orbital) Hubbard interaction"),
        "u_interorbital_interaction": Q("u_interorbital_interaction", "float", unit="joule", description="Value of the (interorbital) Coulomb interaction. In rotational invariant systems, u_interorbital_interaction = u_interaction - 2 * j_hunds_coupling."),
        "u_matrix": Q("u_matrix", "float", unit="joule", shape=('n_orbitals', 'n_orbitals'), description="Value of the local Hubbard interaction matrix. The order of the rows and columns coincide with the elements in `orbitals_ref`.")},
        {},
        "Hubbard interaction correction to the total Hamiltonian (e.g. the +U term of DFT+U), defined by on-site interaction parameters acting on the orbitals referenced in `orbitals_ref`. As a Hamiltonian correction term, this section is stored…",
    )

HubbardInteractions._m_definition.cls = HubbardInteractions


class ImplicitSolvationModel(HamiltonianTerm):
    """Implicit-solvent or polarizable continuum treatments. Examples include PCM and its variants (IEF-PCM, CPCM), COSMO, COSMO-RS, SMD, GBSA, and Poisson-Boltzmann (PB) models. The essential parameters are the dielectric constant **ε** of…"""

    __slots__ = ()
    cavity_construction: str
    dielectric_constant: float
    dielectric_constant_optical: float
    is_mixture: bool
    model: str
    refractive_index: float
    solvent: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.ImplicitSolvationModel",
        {"cavity_construction": Q("cavity_construction", "enum", values=('FIXED_RADIUS', 'ISOSURFACE', 'SAS', 'UFF', 'VdW', 'other'), description="How the solute cavity surface is defined. • *UFF* / *VdW* : scaled van-der-Waals radii (default for PCM) • *ISOSURFACE* : electron-density isosurface (IEFPCM/SMD) • *SAS* : solvent-accessible surface • *FIXED_RADIUS*: single-sphere (GBSA)"),
        "dielectric_constant": Q("dielectric_constant", "float", description="Static relative permittivity (ε) of the bulk solvent. (ε at ω=0) Required for PCM/COSMO/GBSA; may be implicit in SMD parameter sets."),
        "dielectric_constant_optical": Q("dielectric_constant_optical", "float", description="Optical-frequency (high-frequency) dielectric ε_∞ of the solvent. Used in TDDFT/non-equilibrium PCM. Often derived from n via ε_∞ ≈ n²."),
        "is_mixture": Q("is_mixture", "bool", description="True if a solvent mixture was modeled (COSMO-RS/JDFT contexts)."),
        "model": Q("model", "enum", values=('COSMO', 'COSMO-RS', 'CPCM', 'DCOSMO', 'GB', 'GBSA', 'IEF-PCM', 'PB', 'PCM', 'SCCS', 'SMD'), description="The implicit-solvent flavour employed."),
        "refractive_index": Q("refractive_index", "float", description="Optical-frequency refractive index *n* of the solvent. Needed when a frequency-dependent dielectric is used (e.g. in TDDFT PCM). If provided and `dielectric_constant_optical` is missing, normalization sets dielectric_constant_optical =…"),
        "solvent": Q("solvent", "str", description="Common name or formula of the solvent (e.g. water, acetonitrile).")},
        {},
        "Implicit-solvent or polarizable continuum treatments. Examples include PCM and its variants (IEF-PCM, CPCM), COSMO, COSMO-RS, SMD, GBSA, and Poisson-Boltzmann (PB) models. The essential parameters are the dielectric constant **ε** of…",
    )

ImplicitSolvationModel._m_definition.cls = ImplicitSolvationModel


class LocalCorrelation(_data.ArchiveSection):
    """Local-correlation approximation layered on top of a correlated wavefunction method. Covers domain-based and local-virtual-space approximations used to reduce the cost of correlated calculations, including local MP2 and local…"""

    __slots__ = ()
    type: str
    spaces: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.LocalCorrelation",
        {"type": Q("type", "enum", values=('DLPNO', 'LNO', 'LPNO', 'PNO', 'other'), description="Identifier of the local-correlation approximation used together with a correlated wavefunction method. `LPNO` and `DLPNO` denote method families that typically employ `PNO` spaces stored separately under `spaces`. `PNO` denotes a…")},
        {"spaces": S("spaces", "nomad_simulations.schema_packages.model_method.LocalCorrelationSpace", True)},
        "Local-correlation approximation layered on top of a correlated wavefunction method. Covers domain-based and local-virtual-space approximations used to reduce the cost of correlated calculations, including local MP2 and local…",
    )

LocalCorrelation._m_definition.cls = LocalCorrelation


class LocalCorrelationSpace(_data.ArchiveSection):
    """One local space used within a local wavefunction-correlation treatment. For `space_kind='occupied_domain'`, the space represents a domain associated with one or more localized occupied orbitals or occupied-orbital tuples. The actual…"""

    __slots__ = ()
    excitation_order: int
    n_defining_orbitals: int
    n_orbitals: int
    occupied_tuple_kind: str
    space_kind: str
    virtual_space_type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.LocalCorrelationSpace",
        {"excitation_order": Q("excitation_order", "int", description="Excitation order in the correlated treatment for which this local space is used: - 1: singles-related local space - 2: doubles/pair-amplitude local space - 3: triples correction or triples-amplitude local treatment - 4:…"),
        "n_defining_orbitals": Q("n_defining_orbitals", "int", description="Number of occupied orbitals that define this local space. For example, 1 for an orbital-associated domain, 2 for a pair-associated local virtual space, and 3 for a triple-associated local treatment."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of orbitals spanning the local space. For `space_kind='local_virtual_space'`, this is typically the size of the truncated local virtual space. For `space_kind='occupied_domain'`, it may be used when the code reports the number of…"),
        "occupied_tuple_kind": Q("occupied_tuple_kind", "enum", values=('orbital', 'pair', 'triple'), description="Occupied-orbital object defining this local domain or local virtual space: - `orbital`: one localized occupied orbital - `pair`: pair of localized occupied orbitals - `triple`: triple of localized occupied orbitals, if explicitly used…"),
        "space_kind": Q("space_kind", "enum", values=('local_virtual_space', 'occupied_domain'), description="Category of the local object: - `occupied_domain`: a local domain associated with one or more localized occupied orbitals or occupied-orbital tuples - `local_virtual_space`: a truncated virtual-orbital subspace used in the correlation…"),
        "virtual_space_type": Q("virtual_space_type", "enum", values=('LNO', 'OSV', 'PAO', 'PNO'), description="Identifier of the local virtual-orbital space: - `PNO`: pair natural orbitals - `LNO`: local natural orbitals - `PAO`: projected atomic orbitals - `OSV`: orbital-specific virtuals Method family labels such as `LPNO` or `DLPNO` belong in…")},
        {},
        "One local space used within a local wavefunction-correlation treatment. For `space_kind='occupied_domain'`, the space represents a domain associated with one or more localized occupied orbitals or occupied-orbital tuples. The actual…",
    )

LocalCorrelationSpace._m_definition.cls = LocalCorrelationSpace


class MultireferenceCI(BaseMultireferenceMethod):
    """Multireference configuration interaction methods (e.g., MRCI)."""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.MultireferenceCI",
        {"type": Q("type", "enum", values=('CASCI', 'DMRGCI', 'MR-ACPF', 'MR-AQCC', 'MRCI', 'RASCI'), description="CI flavour applied on top of a multireference space.")},
        {},
        "Multireference configuration interaction methods (e.g., MRCI).",
    )

MultireferenceCI._m_definition.cls = MultireferenceCI


class MultireferencePT(BaseMultireferenceMethod):
    """Multireference perturbation theory methods (CASPTn/NEVPTn/RASPTn). Defaults are PT2-style, but `order` can capture higher-order variants."""

    __slots__ = ()
    order: int
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.MultireferencePT",
        {"order": Q("order", "int", description="Perturbation order (2 for CASPT2/NEVPT2; higher for CASPT3, etc.)."),
        "type": Q("type", "enum", values=('CASPT', 'MRMP', 'NEVPT', 'RASPT', 'XMCQDPT'), description="Multireference perturbation flavour applied to the reference state. Examples: CASPT with order=2 → CASPT2; NEVPT with order=2 → NEVPT2; MRMP with order=2 → MRMP2.")},
        {},
        "Multireference perturbation theory methods (CASPTn/NEVPTn/RASPTn). Defaults are PT2-style, but `order` can capture higher-order variants.",
    )

MultireferencePT._m_definition.cls = MultireferencePT


class MultireferenceSCF(BaseMultireferenceMethod):
    """Multiconfigurational SCF calculations (e.g., CASSCF, RASSCF, DMRG-SCF)."""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.MultireferenceSCF",
        {"type": Q("type", "enum", values=('CASSCF', 'DMRGSCF', 'RASSCF'), description="Multiconfigurational SCF flavour for the active-space calculation. Use `MultireferenceCI` with `type='CASCI'` when orbitals are not reoptimized.")},
        {},
        "Multiconfigurational SCF calculations (e.g., CASSCF, RASSCF, DMRG-SCF).",
    )

MultireferenceSCF._m_definition.cls = MultireferenceSCF


class NDDO(ModelMethodElectronic):
    """A base section used to define Neglect of Diatomic Differential Overlap (NDDO)-type semi-empirical quantum chemistry methods such as MNDO, AM1, PM3, PM6, PM7, and SAM1."""

    __slots__ = ()
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.NDDO",
        {"type": Q("type", "enum", values=('AM1', 'MNDO', 'PM3', 'PM6', 'PM7', 'SAM1'), description="Neglect of Diatomic Differential Overlap (NDDO)-type semi-empirical quantum chemistry method. These can be:")},
        {},
        "A base section used to define Neglect of Diatomic Differential Overlap (NDDO)-type semi-empirical quantum chemistry methods such as MNDO, AM1, PM3, PM6, PM7, and SAM1.",
    )

NDDO._m_definition.cls = NDDO


class NonlocalCorrelation(HamiltonianTerm):
    """Nonlocal correlation term used in DFT to capture dispersion-like interactions. This section represents kernel-based nonlocal correlation models that are added to (or embedded in) a baseline XC functional, e.g. vdW-DF family and VV10/rVV10."""

    __slots__ = ()
    type: str
    xc_partner_ref: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.NonlocalCorrelation",
        {"type": Q("type", "enum", values=('VV10', 'optB86b-vdW', 'optB88-vdW', 'rVV10', 'vdW-DF', 'vdW-DF-cx', 'vdW-DF2'), description="Identifier of the nonlocal correlation functional / variant."),
        "xc_partner_ref": Q("xc_partner_ref", "reference", description="Reference to the baseline `XCFunctional` section this nonlocal term is paired with.")},
        {},
        "Nonlocal correlation term used in DFT to capture dispersion-like interactions. This section represents kernel-based nonlocal correlation models that are added to (or embedded in) a baseline XC functional, e.g. vdW-DF family and VV10/rVV10.",
    )

NonlocalCorrelation._m_definition.cls = NonlocalCorrelation


class OrbitalLocalization(ModelMethod):
    """Transforming canonical MOs into a localized representation. Localized orbitals are used by local correlation methods such as LMP2, DLPNO-CCSD(T), fragment charge analyses, and qualitative bonding pictures. The transformation is (near)…"""

    __slots__ = ()
    method: str
    n_localized_orbitals: int
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.OrbitalLocalization",
        {"method": Q("method", "enum", values=('AIOPM-NBO', 'Edmiston-Ruedenberg', 'Foster-Boys', 'IBO', 'NBO', 'Pipek-Mezey'), description="Localization criterion / algorithm."),
        "n_localized_orbitals": Q("n_localized_orbitals", "int", description="Number of orbitals actually subjected to the localization (can differ from the full occupied space).")},
        {},
        "Transforming canonical MOs into a localized representation. Localized orbitals are used by local correlation methods such as LMP2, DLPNO-CCSD(T), fragment charge analyses, and qualitative bonding pictures. The transformation is (near)…",
    )

OrbitalLocalization._m_definition.cls = OrbitalLocalization


class PerturbationMethod(ModelMethodElectronic):
    """NOMAD section ``nomad_simulations.schema_packages.model_method.PerturbationMethod``."""

    __slots__ = ()
    density: str
    order: int
    spin_component_scaling: str
    type: str
    local_correlation: LocalCorrelation
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.PerturbationMethod",
        {"density": Q("density", "enum", values=('relaxed', 'unrelaxed'), description="unrelaxed density: no orbital-response terms. relaxed density : incorporates orbital relaxation."),
        "order": Q("order", "int", description="Order up to which the perturbation is expanded."),
        "spin_component_scaling": Q("spin_component_scaling", "enum", values=('SCS', 'SOS', 'custom'), description="Spin-component scaling approach for perturbation methods: - SCS : spin-component scaled (Grimme's approach, https://doi.org/10.1002/wcms.1110) - SOS : spin-opposite scaled - custom: user-defined scaling factors Typically used for MP2;…"),
        "type": Q("type", "enum", values=('BW', 'MP', 'RS'), description="Perturbation approach. The abbreviations stand for: | Abbreviation | Description | | ------------ | ----------- | | `'MP'` | Møller-Plesset | | `'RS'` | Rayleigh-Schrödinger | | `'BW'` | Brillouin-Wigner |")},
        {"local_correlation": S("local_correlation", "nomad_simulations.schema_packages.model_method.LocalCorrelation", False)},
        "",
    )

PerturbationMethod._m_definition.cls = PerturbationMethod


class Photon(_data.ArchiveSection):
    """A base section used to define parameters of a photon, typically used for optical responses."""

    __slots__ = ()
    energy: Quantity
    momentum_transfer: list[float]
    multipole_type: str
    polarization: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.Photon",
        {"energy": Q("energy", "float", unit="joule", description="Photon energy."),
        "momentum_transfer": Q("momentum_transfer", "float", shape=(3,), description="Momentum transfer to the lattice. This quanitity is important for inelastic scatterings, like the ones happening in quadrupolar, Raman, or NRIXS processes."),
        "multipole_type": Q("multipole_type", "enum", values=('NRIXS', 'Raman', 'dipolar', 'quadrupolar'), description="Type used for the multipolar expansion: dipole, quadrupole, NRIXS, Raman, etc."),
        "polarization": Q("polarization", "float", shape=(3,), description="Direction of the photon polarization in cartesian coordinates.")},
        {},
        "A base section used to define parameters of a photon, typically used for optical responses.",
    )

Photon._m_definition.cls = Photon


class RelativityModel(BaseModelMethod):
    """Relativistic treatment of the valence Hamiltonian. This does not describe core-electron approximations (PP/ECP)."""

    __slots__ = ()
    approximation: str
    dkh_order: int
    level: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.RelativityModel",
        {"approximation": Q("approximation", "enum", values=('BSS', 'DKH', 'FORA', 'IORA', 'NESC', 'Pauli', 'SOMF', 'X2C', 'ZORA'), description="Specific approximation or decoupling scheme. • DKH : Douglas-Kroll-Hess (all orders) • ZORA : Zeroth-order regular approximation • FORA : First-order regular approximation • IORA : Improved regular approximation • X2C : Exact…"),
        "dkh_order": Q("dkh_order", "int", description="Order used for DKH (e.g., 2, 4, ...)."),
        "level": Q("level", "enum", values=('four-component', 'non-relativistic', 'scalar', 'two-component'), description="Non-relativistic (Schrödinger), scalar (spin-free, spin-orbit coupling omitted), two-component (spin-orbit coupling included variationally, e.g. X2C), or four-component Dirac treatment.")},
        {},
        "Relativistic treatment of the valence Hamiltonian. This does not describe core-electron approximations (PP/ECP).",
    )

RelativityModel._m_definition.cls = RelativityModel


class Screening(ExcitedStateMethodology):
    """A base section used to define the parameters that define the calculation of screening. This is usually done in RPA and linear response."""

    __slots__ = ()
    dielectric_infinity: float
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.Screening",
        {"dielectric_infinity": Q("dielectric_infinity", "float", description="Scalar macroscopic electronic dielectric constant in the static, long-wavelength limit (ω → 0, q → 0), commonly denoted ε_∞. Finite for insulators and semiconductors; for metals, the static long-wavelength response diverges and may be…")},
        {},
        "A base section used to define the parameters that define the calculation of screening. This is usually done in RPA and linear response.",
    )

Screening._m_definition.cls = Screening


class SelfInteractionCorrection(HamiltonianTerm):
    """Self-interaction correction (SIC) add-on used together with DFT. This section replaces the legacy flat `DFT.self_interaction_correction_method` string with a structured record that can also store approximation-specific parameters, such…"""

    __slots__ = ()
    correction_target: str
    method: str
    n_corrected_orbitals: int
    scaling_factor: float
    corrected_orbitals_ref: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.SelfInteractionCorrection",
        {"correction_target": Q("correction_target", "enum", values=('average_density', 'doublet_unpaired_orbital', 'screened_exchange', 'selected_orbitals', 'spin_density'), description="Object to which the SIC approximation is applied."),
        "method": Q("method", "enum", values=('AD', 'EXPLICIT_ORBITALS', 'MAURI_SPZ', 'MAURI_US', 'SOSEX'), description="Identifier of the self-interaction correction approximation."),
        "n_corrected_orbitals": Q("n_corrected_orbitals", "int", description="Number of explicitly corrected orbitals. Relevant for orbital-resolved SIC variants such as `EXPLICIT_ORBITALS`."),
        "scaling_factor": Q("scaling_factor", "float", description="Optional multiplicative prefactor for scaled SIC variants. A value of `1.0` corresponds to the unscaled form.")},
        {"corrected_orbitals_ref": S("corrected_orbitals_ref", "nomad_simulations.schema_packages.atoms_state.ElectronicState", True)},
        "Self-interaction correction (SIC) add-on used together with DFT. This section replaces the legacy flat `DFT.self_interaction_correction_method` string with a structured record that can also store approximation-specific parameters, such…",
    )

SelfInteractionCorrection._m_definition.cls = SelfInteractionCorrection


class TB(ModelMethodElectronic):
    """A base section containing the parameters pertaining to a tight-binding (TB) model calculation. The type of tight-binding model is specified in the `type` quantity."""

    __slots__ = ()
    n_atoms_per_unit_cell: int
    n_orbitals_per_atom: int
    n_total_orbitals: int
    orbitals_ref: list[ArchiveReference]
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.TB",
        {"n_atoms_per_unit_cell": Q("n_atoms_per_unit_cell", "int", description="Number of atoms per unit cell relevant for the `TB` model. This quantity is resolved from `n_total_orbitals` and `n_orbitals_per_atom` via normalization."),
        "n_orbitals_per_atom": Q("n_orbitals_per_atom", "int", description="Number of orbitals per atom in the unit cell used as a basis to obtain the `TB` model. This quantity is resolved from `orbitals_ref` via normalization."),
        "n_total_orbitals": Q("n_total_orbitals", "int", description="Total number of orbitals used as a basis to obtain the `TB` model. This quantity is parsed by the specific parsing code. This is related with `n_orbitals_per_atom` and `n_atoms_per_unit_cell` as: `n_total_orbitals` =…"),
        "orbitals_ref": Q("orbitals_ref", "reference", shape=('n_orbitals_per_atom',), description="References to the `ElectronicState` that contain system's the orbitals (with a mapping to each atom) relevant for the `TB` model. This quantity is resolved from normalization when the active atoms sub-systems…"),
        "type": Q("type", "enum", values=('DFTB', 'SlaterKoster', 'Wannier', 'unavailable', 'xTB'), description="Tight-binding model Hamiltonian type. The default is set to `'unavailable'` in case none of the standard types can be recognized. These can be:")},
        {},
        "A base section containing the parameters pertaining to a tight-binding (TB) model calculation. The type of tight-binding model is specified in the `type` quantity.",
    )

TB._m_definition.cls = TB


class SlaterKoster(TB):
    """A base section used to define the parameters used in a Slater-Koster tight-binding fitting."""

    __slots__ = ()
    bonds: SectionList
    overlaps: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.SlaterKoster",
        {},
        {"bonds": S("bonds", "nomad_simulations.schema_packages.model_method.SlaterKosterBond", True),
        "overlaps": S("overlaps", "nomad_simulations.schema_packages.model_method.SlaterKosterBond", True)},
        "A base section used to define the parameters used in a Slater-Koster tight-binding fitting.",
    )

SlaterKoster._m_definition.cls = SlaterKoster


class SlaterKosterBond(_data.ArchiveSection):
    """A base section used to define the Slater-Koster bond information betwee two orbitals."""

    __slots__ = ()
    bravais_vector: list[int]
    integral_value: float
    name: str
    orbital_1: ArchiveReference
    orbital_2: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.SlaterKosterBond",
        {"bravais_vector": Q("bravais_vector", "int", shape=(3,), description="The Bravais vector of the cell in 3 dimensional. This is defined as the vector that connects the two atoms that define the Slater-Koster bond. A bond can be defined between orbitals in the same unit cell (bravais_vector = [0, 0, 0]) or…"),
        "integral_value": Q("integral_value", "float", description="The Slater-Koster bond integral value."),
        "name": Q("name", "enum", values=('sds', 'sps', 'sss'), description="The name of the Slater-Koster bond. The name is composed by the `l_quantum_symbol` of the orbitals and the cell index. Table of possible values:"),
        "orbital_1": Q("orbital_1", "reference", description="Reference to the first `ElectronicState` section."),
        "orbital_2": Q("orbital_2", "reference", description="Reference to the second `ElectronicState` section.")},
        {},
        "A base section used to define the Slater-Koster bond information betwee two orbitals.",
    )

SlaterKosterBond._m_definition.cls = SlaterKosterBond


class TDDFT(ExcitedStateMethodology):
    """Time-dependent density functional theory settings. Captures both linear-response and real-time propagation flavours. Links to underlying ground-state calculations should be represented at workflow level."""

    __slots__ = ()
    approximation: str
    field_polarization_ref: ArchiveReference
    solver: str
    target_property: str
    type: str
    xc: XCFunctional
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.TDDFT",
        {"approximation": Q("approximation", "enum", values=('TDA', 'full'), description="Approximation level of the TDDFT equations."),
        "field_polarization_ref": Q("field_polarization_ref", "reference", description="External field / polarization used to drive the response or propagation."),
        "solver": Q("solver", "enum", values=('Casida', 'Liouville-Lanczos', 'Sternheimer', 'propagation'), description="Numerical formulation / driver: - Casida, Sternheimer, Liouville-Lanczos: linear-response formulations - propagation: real-time propagation formulation"),
        "target_property": Q("target_property", "enum", values=('EELS', 'Raman', 'absorption', 'emission', 'nonlinear'), description="Intended spectral/response target of the TDDFT input."),
        "type": Q("type", "enum", values=('linear_response', 'real_time'), description="TDDFT flavour: - linear_response: frequency-domain response (Casida/Sternheimer/Liouv.-Lanczos) - real_time: explicit time propagation under a perturbation")},
        {"xc": S("xc", "nomad_simulations.schema_packages.model_method.XCFunctional", False)},
        "Time-dependent density functional theory settings. Captures both linear-response and real-time propagation flavours. Links to underlying ground-state calculations should be represented at workflow level.",
    )

TDDFT._m_definition.cls = TDDFT


class Wannier(TB):
    """A base section used to define the parameters used in a Wannier tight-binding fitting."""

    __slots__ = ()
    energy_window_inner: Quantity
    energy_window_outer: Quantity
    is_maximally_localized: bool
    localization_type: str
    n_bloch_bands: int
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.Wannier",
        {"energy_window_inner": Q("energy_window_inner", "float", unit="electron_volt", shape=(2,), description="Bottom and top of the inner energy window used for the projection."),
        "energy_window_outer": Q("energy_window_outer", "float", unit="electron_volt", shape=(2,), description="Bottom and top of the outer energy window used for the projection."),
        "is_maximally_localized": Q("is_maximally_localized", "bool", description="If the projected orbitals are maximally localized or just a single-shot projection."),
        "localization_type": Q("localization_type", "enum", values=('maximally_localized', 'single_shot'), description="Localization type of the Wannier orbitals."),
        "n_bloch_bands": Q("n_bloch_bands", "int", description="Number of input Bloch bands to calculate the projection matrix.")},
        {},
        "A base section used to define the parameters used in a Wannier tight-binding fitting.",
    )

Wannier._m_definition.cls = Wannier


class XCComponent(_data.ArchiveSection):
    """One exchange-correlation functional component using LibXC nomenclature for standardization. Note: LibXC IDs and labels are used to provide a unified taxonomy across different codes, but do not necessarily indicate that the LibXC library…"""

    __slots__ = ()
    canonical_label: str
    display_name: str
    family: str
    fraction_exact_exchange: float
    kind: str
    libxc_id: int
    range_part: str
    range_separation_function: str
    range_separation_parameter: Quantity
    unidentified: bool
    weight: float
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.XCComponent",
        {"canonical_label": Q("canonical_label", "str", description="LibXC label, e.g. 'XC_GGA_X_PBE'."),
        "display_name": Q("display_name", "str", description="Human-readable LibXC name. Note: this can be identical for exchange/correlation partner entries (for example TPSS), so use `canonical_label` + `kind` for disambiguation."),
        "family": Q("family", "enum", values=('GGA', 'LDA', 'hybrid-GGA', 'hybrid-meta-GGA', 'meta-GGA'), description="Jacob's ladder family."),
        "fraction_exact_exchange": Q("fraction_exact_exchange", "float", description="HF mixing α."),
        "kind": Q("kind", "enum", values=('correlation', 'exchange', 'k', 'xc'), description="Component kind."),
        "libxc_id": Q("libxc_id", "int", description="LibXC ID (e.g., 101)."),
        "range_part": Q("range_part", "enum", values=('global', 'long-range', 'short-range'), description="Range domain this component applies to: 'global' (no split), 'short-range', or 'long-range'."),
        "range_separation_function": Q("range_separation_function", "enum", values=('Gaussian', 'Slater', 'Yukawa', 'erf', 'erfc', 'exp'), description="Functional form of the range-separation kernel used to partition the Coulomb operator."),
        "range_separation_parameter": Q("range_separation_parameter", "float", unit="1 / meter", description="Range separation ω."),
        "unidentified": Q("unidentified", "bool", description="`True` when the code reports an XC component at this position that cannot be resolved to a LibXC label (family/kind therefore stay unset). The component is retained as a placeholder so the functional's composition (the number of parts)…"),
        "weight": Q("weight", "float", description="Fractional contribution in the density functional result. Only applies when the functional is part of a larger, composed functional, that is not included in the LibXC. All components' fractions should sum up to one.")},
        {},
        "One exchange-correlation functional component using LibXC nomenclature for standardization. Note: LibXC IDs and labels are used to provide a unified taxonomy across different codes, but do not necessarily indicate that the LibXC library…",
    )

XCComponent._m_definition.cls = XCComponent


class XCFunctional(_data.ArchiveSection):
    """Normalized XC information for a calculation (possibly multi-component). The `components` subsection uses LibXC nomenclature to provide standardized taxonomy and metadata across different simulation codes. This standardization does not…"""

    __slots__ = ()
    functional_key: str
    global_exact_exchange: float
    uses_libxc: bool
    components: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.XCFunctional",
        {"functional_key": Q("functional_key", "str", description="Canonical functional alias representing one XC functional as a whole. Used for filtering and display (e.g. 'PBE', 'PBE0', 'B3LYP', 'SCAN+rVV10'). Typically corresponds to the original name reported in the code,"),
        "global_exact_exchange": Q("global_exact_exchange", "float", description="Global HF mixing α (if any); derived from XC components."),
        "uses_libxc": Q("uses_libxc", "bool", description="`True` if the calculation explicitly used the LibXC library for XC functional evaluation. Has to be set by the parser. `False` indicates the code used its own internal implementation.")},
        {"components": S("components", "nomad_simulations.schema_packages.model_method.XCComponent", True)},
        "Normalized XC information for a calculation (possibly multi-component). The `components` subsection uses LibXC nomenclature to provide standardized taxonomy and metadata across different simulation codes. This standardization does not…",
    )

XCFunctional._m_definition.cls = XCFunctional


class xTB(TB):
    """A base section used to define the parameters used in an extended tight-binding (xTB) calculation."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.model_method.xTB",
        {},
        {},
        "A base section used to define the parameters used in an extended tight-binding (xTB) calculation.",
    )

xTB._m_definition.cls = xTB


class Representation(_data.ArchiveSection):
    """A comprehensive section containing all representation information of a system, including lattice vectors, periodic boundary conditions, positions, and symmetry-related data."""

    __slots__ = ()
    area: Quantity
    boundary_area: Quantity
    boundary_length: Quantity
    coordinates_system: str
    fractional_coordinates: list[float]
    lattice_vectors: Quantity
    length: Quantity
    name: str
    periodic_boundary_conditions: list[bool]
    volume: Quantity
    local_symmetry: LocalSymmetry
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.Representation",
        {"area": Q("area", "float", unit="meter ** 2", description="Area of a 2D real space entity."),
        "boundary_area": Q("boundary_area", "float", unit="meter ** 2", description="Surface area of a 3D real space entity."),
        "boundary_length": Q("boundary_length", "float", unit="meter", description="Length of the boundary of a 2D real space entity."),
        "coordinates_system": Q("coordinates_system", "enum", values=('cartesian', 'cylindrical', 'ellipsoidal', 'polar', 'spherical'), description="Coordinate system convention used to interpret the positions quantity. Defaults to 'cartesian', which is used in practice for almost all simulation data."),
        "fractional_coordinates": Q("fractional_coordinates", "float", shape=('*', 3), description="Fractional coordinates of all atoms in the system with respect to the lattice vectors. Values typically range from 0 to 1 within the unit cell, though atoms may lie outside this range in non-periodic directions or due to wrapping…"),
        "lattice_vectors": Q("lattice_vectors", "float", unit="meter", shape=(3, 3), description="Lattice vectors of the simulated cell, stored as a 3x3 matrix where each row is a lattice vector. The first index runs over each lattice vector (a, b, c). The second index runs over the implicit Cartesian coordinate system (x, y, z),…"),
        "length": Q("length", "float", unit="meter", description="Total length of a 1D real space entity."),
        "name": Q("name", "str", description="Name of the specific representation. This can be used for easy identification."),
        "periodic_boundary_conditions": Q("periodic_boundary_conditions", "bool", shape=(3,), description="Denotes whether periodic boundary conditions are applied. Runs over each axis. Requires `lattice_vectors` to be defined, else it is left empty."),
        "volume": Q("volume", "float", unit="meter ** 3", description="Volume of a 3D real space entity.")},
        {"local_symmetry": S("local_symmetry", "nomad_simulations.schema_packages.model_system.LocalSymmetry", False)},
        "A comprehensive section containing all representation information of a system, including lattice vectors, periodic boundary conditions, positions, and symmetry-related data.",
    )

Representation._m_definition.cls = Representation


class AlternativeRepresentation(Representation):
    """A representation relative to another, reference representation, typically the original computed system."""

    __slots__ = ()
    crystal_cell_type: str
    origin_shift: list[float]
    supercell_matrix: list[int]
    transformation_matrix: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.AlternativeRepresentation",
        {"crystal_cell_type": Q("crystal_cell_type", "enum", values=('conventional', 'primitive'), description="Representation type of the cell structure. It might be: - 'primitive' as the primitive unit cell, - 'conventional' as the conventional cell used for referencing."),
        "origin_shift": Q("origin_shift", "float", shape=(3,), description="Translation vector relating the origin of this representation to the reference representation, expressed in fractional coordinates. Together with transformation_matrix, defines how fractional coordinates transform between…"),
        "supercell_matrix": Q("supercell_matrix", "int", shape=(3, 3), description="Specifies the matrix that transforms the primitive unit cell into the supercell in which the actual calculation is performed. In the easiest example, it is a diagonal matrix whose elements multiply the lattice_vectors, e.g., [[3, 0, 0],…"),
        "transformation_matrix": Q("transformation_matrix", "float", shape=(3, 3), description="Transformation matrix P relating lattice vectors between this representation and the reference representation. Lattice vectors transform as: (a_alt, b_alt, c_alt) = (a_ref, b_ref, c_ref) @ P^-1. Together with origin_shift, defines how…")},
        {},
        "A representation relative to another, reference representation, typically the original computed system.",
    )

AlternativeRepresentation._m_definition.cls = AlternativeRepresentation


class ChemicalFormula(_data.ArchiveSection):
    """A base section used to store the chemical formulas of a `ModelSystem` in different formats."""

    __slots__ = ()
    anonymous: str
    descriptive: str
    hill: str
    iupac: str
    reduced: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.ChemicalFormula",
        {"anonymous": Q("anonymous", "str", description="Formula with the elements ordered by their reduced integer chemical proportion number, and the chemical species replaced by alphabetically ordered letters. The proportion number is omitted if it is 1."),
        "descriptive": Q("descriptive", "str", description="The chemical formula of the system as a string to be descriptive of the computation. It is derived from `elemental_composition` if not specified, with non-reduced integer numbers for the proportions of the elements."),
        "hill": Q("hill", "str", description="Chemical formula where Carbon is placed first, then Hydrogen, and then all the other elements in alphabetical order. If Carbon is not present, the order is alphabetical."),
        "iupac": Q("iupac", "str", description="Chemical formula where the elements are ordered using a formal list based on electronegativity as defined in the IUPAC nomenclature of inorganic chemistry (2005):"),
        "reduced": Q("reduced", "str", description="Alphabetically sorted chemical formula with reduced integer chemical proportion numbers. The proportion number is omitted if it is 1.")},
        {},
        "A base section used to store the chemical formulas of a `ModelSystem` in different formats.",
    )

ChemicalFormula._m_definition.cls = ChemicalFormula


class GlobalSymmetry(_data.ArchiveSection):
    """A base section specifying the global symmetry of the corresponding `ModelSystem` at large, which can be used for categorization and lookup. It does not define local, site-specific symmetry."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.GlobalSymmetry",
        {},
        {},
        "A base section specifying the global symmetry of the corresponding `ModelSystem` at large, which can be used for categorization and lookup. It does not define local, site-specific symmetry.",
    )

GlobalSymmetry._m_definition.cls = GlobalSymmetry


class GlobalCrystalSymmetry(GlobalSymmetry):
    """A symmetry section specialized for identifying bulk crystal space groups. This section stores crystallographic symmetry information extracted from the atomic structure, including space group identifiers, Bravais lattice type, and…"""

    __slots__ = ()
    analysis_origin_shift: list[float]
    analysis_transformation_matrix: list[float]
    hall_number: int
    hall_symbol: str
    lattice_centering: str
    lattice_type: str
    point_group_symbol: str
    prototype_aflow_id: str
    prototype_formula: str
    space_group_number: int
    space_group_symbol: str
    strukturbericht_designation: str
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.GlobalCrystalSymmetry",
        {"analysis_origin_shift": Q("analysis_origin_shift", "float", shape=(3,), description="Origin shift vector (3-element) applied by spglib during symmetry standardization."),
        "analysis_transformation_matrix": Q("analysis_transformation_matrix", "float", shape=(3, 3), description="Transformation matrix (3×3) from input lattice vectors to standardized lattice vectors."),
        "hall_number": Q("hall_number", "int", description="Hall number uniquely identifying the Hall symbol. This is an integer from 1 to 530 for 3D space groups, providing a numerical index into the Hall symbol table. Different settings or origin choices of the same space group have different…"),
        "hall_symbol": Q("hall_symbol", "str", description="Hall symbol for this system describing the minimum number of symmetry operations needed to uniquely define a space group. See https://cci.lbl.gov/sginfo/hall_symbols.html. Examples: - `F -4 2 3`, - `-P 4 2`, - `-F 4 2 3`."),
        "lattice_centering": Q("lattice_centering", "enum", values=('F - all faces centred', 'I - body centred', 'P - primitive', 'R - rhombohedral', 'S - face centred', 'c - centered 2D', 'p - primitive 2D/1D'), description="Lattice centering type."),
        "lattice_type": Q("lattice_type", "enum", values=('a - triclinic', 'ap - linear', 'c - cubic', 'h - hexagonal', 'hp - hexagonal 2D', 'm - monoclinic', 'mp - oblique', 'o - orthorhombic', 'oc - centered rectangular', 'op - rectangular', 'r - trigonal', 't - tetragonal', 'tp - square'), description="Bravais lattice type (crystal family classification)."),
        "point_group_symbol": Q("point_group_symbol", "str", description="Symbol of the crystallographic point group in the Hermann-Mauguin notation. See https://en.wikipedia.org/wiki/Crystallographic_point_group. Examples: - `-43m`, - `4/mmm`, - `m-3m`."),
        "prototype_aflow_id": Q("prototype_aflow_id", "str", description="The identifier of this structure in the AFLOW encyclopedia of crystallographic prototypes: http://www.aflowlib.org/prototype-encyclopedia/index.html"),
        "prototype_formula": Q("prototype_formula", "str", description="The formula of the prototypical material for this structure as extracted from the AFLOW encyclopedia of crystallographic prototypes. It is a string with the chemical symbols: -…"),
        "space_group_number": Q("space_group_number", "int", description="Specifies the International Union of Crystallography (IUC) space group number of the 3D space group of this system. See https://en.wikipedia.org/wiki/List_of_space_groups. Examples: - `216`, - `123`, - `225`."),
        "space_group_symbol": Q("space_group_symbol", "str", description="Specifies the International Union of Crystallography (IUC) space group symbol of the 3D space group of this system. See https://en.wikipedia.org/wiki/List_of_space_groups. Examples: - `F-43m`, - `P4/mmm`, - `Fm-3m`."),
        "strukturbericht_designation": Q("strukturbericht_designation", "str", description="Classification of the material according to the historically grown and similar crystal structures ('strukturbericht'). Useful when using altogether with `space_group_symbol`. Examples: - `C1B`, `B3`, `C15b`, - `L10`, `L60`, - `L21`.")},
        {},
        "A symmetry section specialized for identifying bulk crystal space groups. This section stores crystallographic symmetry information extracted from the atomic structure, including space group identifiers, Bravais lattice type, and…",
    )

GlobalCrystalSymmetry._m_definition.cls = GlobalCrystalSymmetry


class LocalSymmetry(_data.ArchiveSection):
    """Base class for per-particle local symmetry information. Provides polymorphic interface for different types of local symmetry data. Each representation can have its own LocalSymmetry since particle counts differ. Some quantities in this…"""

    __slots__ = ()
    equivalent_atoms: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.LocalSymmetry",
        {"equivalent_atoms": Q("equivalent_atoms", "int", shape=('*',), description="Equivalence grouping of atomic sites by symmetry operations. Atomic sites with the same index value are symmetrically equivalent.")},
        {},
        "Base class for per-particle local symmetry information. Provides polymorphic interface for different types of local symmetry data. Each representation can have its own LocalSymmetry since particle counts differ. Some quantities in this…",
    )

LocalSymmetry._m_definition.cls = LocalSymmetry


class LocalCrystalSymmetry(LocalSymmetry):
    """Crystallographic local symmetry for particles in a crystal structure. Stores Wyckoff positions, site symmetries, and multiplicities for each particle in the representation."""

    __slots__ = ()
    site_multiplicities: list[int]
    site_symmetries: list[str]
    wyckoff_letters: list[str]
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.LocalCrystalSymmetry",
        {"site_multiplicities": Q("site_multiplicities", "int", shape=('*',), description="Multiplicity of the Wyckoff site for each particle."),
        "site_symmetries": Q("site_symmetries", "str", shape=('*',), description="Crystallographic point group symbol for each particle site in Hermann-Mauguin notation."),
        "wyckoff_letters": Q("wyckoff_letters", "str", shape=('*',), description="Wyckoff letter designation for each atomic position in this representation.")},
        {},
        "Crystallographic local symmetry for particles in a crystal structure. Stores Wyckoff positions, site symmetries, and multiplicities for each particle in the representation.",
    )

LocalCrystalSymmetry._m_definition.cls = LocalCrystalSymmetry


class ModelSystem(_basesections_v2.System, Representation):
    """Model system used as an input for simulating the material. Particle positions are held at the top level in the quantity "positions" and more detailed per‐particle information, e.g., electronic state information, are stored in the…"""

    __slots__ = ()
    bond_list: list[int]
    branch_depth: int
    branch_label: str
    composition_formula: str
    dimensionality: int
    is_representative: bool
    n_particles: int
    name: str
    particle_indices: list[int]
    positions: Quantity
    time_step: int
    total_charge: int
    total_spin_multiplicity: int
    type: str
    velocities: Quantity
    chemical_formula: ChemicalFormula
    electronic_state: ElectronicState
    particle_states: SectionList
    representations: SectionList
    sub_systems: SectionList
    symmetry: GlobalSymmetry
    _m_definition = D(
        "nomad_simulations.schema_packages.model_system.ModelSystem",
        {"bond_list": Q("bond_list", "int", shape=('*', 2), description="List of pairs of particle indices corresponding to bonded or connected sites (for example as defined by a force field) within this subsystem."),
        "branch_depth": Q("branch_depth", "int", description="Index refering to the depth of a branch in the hierarchical `ModelSystem` tree."),
        "branch_label": Q("branch_label", "str", description="Label of the specific branch in the hierarchical `ModelSystem` tree."),
        "composition_formula": Q("composition_formula", "str", description="The overall composition of the system with respect to its subsystems. The syntax for a system composed of X and Y with x and y components of each, respectively, is X(x)Y(y). At the deepest branch in the hierarchy, the…"),
        "dimensionality": Q("dimensionality", "int", description="Dimensionality of the system: 0, 1, 2, or 3 dimensions. For atomistic systems this is automatically evaluated by using the topology-scaling algorithm:"),
        "is_representative": Q("is_representative", "bool", description="If the model system section is the one representative of the computational simulation. Defaults to False and set to True by the `Computation.normalize()`. If set to True, the `ModelSystem.normalize()` function is ran (otherwise, it is not)."),
        "n_particles": Q("n_particles", "int", description="Number of particles in the simulation."),
        "name": Q("name", "str", description="Any verbose naming refering to the ModelSystem. Can be left empty if it is a simple crystal or it can be filled up. For example, an heterostructure of graphene (G) sandwiched in between hexagonal boron nitrides (hBN) slabs could be…"),
        "particle_indices": Q("particle_indices", "int", shape=('*',), description="Global indices of the particles that belong to this subsystem, counted from the representative (top-level) ModelSystem."),
        "positions": Q("positions", "float", unit="meter", shape=('*', 3), description="Cartesian coordinates of all particles in the system. Values are expressed in an implicit Cartesian coordinate system with axes ordered as (x, y, z). The orientation of this frame is determined by the simulation code or parser that…"),
        "time_step": Q("time_step", "int", description="Specific time snapshot of the ModelSystem. The time evolution is then encoded in a list of ModelSystems under Computation where for each element this quantity defines the time step."),
        "total_charge": Q("total_charge", "int", description="Total charge of the system."),
        "total_spin_multiplicity": Q("total_spin_multiplicity", "int", description="Spin multiplicity **2S+1** of the total system."),
        "type": Q("type", "enum", values=('1D', '2D', 'active_atom', 'atom', 'bulk', 'cluster', 'molecule', 'molecule / cluster', 'monomer', 'surface', 'unavailable'), description="Type of the system (atom, bulk, surface, etc.) which is determined by the normalizer."),
        "velocities": Q("velocities", "float", unit="meter / second", shape=('*', 3), description="Velocities of the particles: I.e., the change in cartesian coordinates of the particle position with time.")},
        {"chemical_formula": S("chemical_formula", "nomad_simulations.schema_packages.model_system.ChemicalFormula", False),
        "electronic_state": S("electronic_state", "nomad_simulations.schema_packages.atoms_state.ElectronicState", False),
        "particle_states": S("particle_states", "nomad_simulations.schema_packages.atoms_state.ParticleState", True),
        "representations": S("representations", "nomad_simulations.schema_packages.model_system.AlternativeRepresentation", True),
        "sub_systems": S("sub_systems", "nomad_simulations.schema_packages.model_system.ModelSystem", True),
        "symmetry": S("symmetry", "nomad_simulations.schema_packages.model_system.GlobalSymmetry", False)},
        "Model system used as an input for simulating the material. Particle positions are held at the top level in the quantity \"positions\" and more detailed per‐particle information, e.g., electronic state information, are stored in the…",
    )

ModelSystem._m_definition.cls = ModelSystem


class DMRGSettings(NumericalSettings):
    """Matrix-product-state solver controls for DMRG-SCF/DMRG-CI/DMRG-PT workflows. Use alongside `MultireferenceSCFSettings` when orbital-shift knobs are also needed."""

    __slots__ = ()
    discarded_weight_threshold: float
    max_bond_dimension: int
    n_sweeps: int
    noise: float
    sweep_schedule: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.DMRGSettings",
        {"discarded_weight_threshold": Q("discarded_weight_threshold", "float", description="Target (or maximum) discarded weight per sweep. Used to adapt the bond dimension or assess convergence quality."),
        "max_bond_dimension": Q("max_bond_dimension", "int", description="Maximum MPS bond dimension (M). Primary accuracy knob; larger values increase cost but reduce truncation error."),
        "n_sweeps": Q("n_sweeps", "int", description="Number of sweeps when no explicit `sweep_schedule` is supplied."),
        "noise": Q("noise", "float", description="Stochastic noise amplitude (if used) to escape local minima during early sweeps."),
        "sweep_schedule": Q("sweep_schedule", "int", shape=('*',), description="Optional per-sweep bond-dimension schedule. If provided, its length gives the number of sweeps; otherwise `n_sweeps` is used.")},
        {},
        "Matrix-product-state solver controls for DMRG-SCF/DMRG-CI/DMRG-PT workflows. Use alongside `MultireferenceSCFSettings` when orbital-shift knobs are also needed.",
    )

DMRGSettings._m_definition.cls = DMRGSettings


class EmpiricalDispersionKnob(_data.ArchiveSection):
    """A single typed numerical knob for an empirical dispersion correction. This is a "typed physical constraint" record: it stores one scalar value together with semantics that disambiguate what the value controls."""

    __slots__ = ()
    applies_to: str
    kind: str
    value: float
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.EmpiricalDispersionKnob",
        {"applies_to": Q("applies_to", "enum", values=('density_partitioning', 'many_body', 'pairwise', 'three_body_atm'), description="Identifies which dispersion contribution this knob controls."),
        "kind": Q("kind", "enum", values=('a1', 'a2', 'beta', 's6', 's8', 's9', 'sR'), description="Identifies the dispersion parameter using standard notation. (e.g. s6, a1, beta)."),
        "value": Q("value", "float", description="Numerical value of the parameter (dimensionless).")},
        {},
        "A single typed numerical knob for an empirical dispersion correction. This is a \"typed physical constraint\" record: it stores one scalar value together with semantics that disambiguate what the value controls.",
    )

EmpiricalDispersionKnob._m_definition.cls = EmpiricalDispersionKnob


class EmpiricalDispersionSettings(NumericalSettings):
    """Numerical and evaluation settings for an empirical dispersion correction. This section contains discrete switches and environment choices (e.g. whether to include higher-order dispersion terms, which density partitioning is used), as…"""

    __slots__ = ()
    charge_model: str
    density_source: str
    include_c10: bool
    include_c8: bool
    include_three_body_atm: bool
    max_dispersion_order: int
    partition_scheme: str
    knobs: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.EmpiricalDispersionSettings",
        {"charge_model": Q("charge_model", "enum", values=('CM5', 'EEQ', 'NPA'), description="Atomic charge model used by charge-dependent dispersion schemes (e.g. D4)."),
        "density_source": Q("density_source", "enum", values=('PAW-reconstructed', 'all-electron', 'valence-only'), description="Source of the electron density used for partitioning (e.g. Hirshfeld/MBIS)."),
        "include_c10": Q("include_c10", "bool", description="Whether the C10/R^10 term is included. Relevant for models such as XDM that may include higher-order terms."),
        "include_c8": Q("include_c8", "bool", description="Whether the C8/R^8 term is included in the pairwise dispersion sum. Relevant for D3/D4 style models."),
        "include_three_body_atm": Q("include_three_body_atm", "bool", description="Whether a 3-body Axilrod-Teller-Muto (ATM) contribution is included. Relevant for D3/D4 when the 3-body term is enabled."),
        "max_dispersion_order": Q("max_dispersion_order", "int", description="Highest n in Cn/R^n included by the dispersion model (e.g. 6, 8, 10)."),
        "partition_scheme": Q("partition_scheme", "enum", values=('Hirshfeld', 'Hirshfeld-I', 'MBIS'), description="Density partitioning scheme used to obtain atom-in-molecule quantities (e.g. TS/MBD polarizabilities).")},
        {"knobs": S("knobs", "nomad_simulations.schema_packages.numerical_settings.EmpiricalDispersionKnob", True)},
        "Numerical and evaluation settings for an empirical dispersion correction. This section contains discrete switches and environment choices (e.g. whether to include higher-order dispersion terms, which density partitioning is used), as…",
    )

EmpiricalDispersionSettings._m_definition.cls = EmpiricalDispersionSettings


class FrozenCore(NumericalSettings):
    """Section defining the frozen-core approximation settings for molecular electronic-structure methods. In the frozen-core approximation, selected inner-shell (core) orbitals are excluded from the orbital optimization or post-SCF…"""

    __slots__ = ()
    per_atom_n_threshold: list[int]
    per_atom_z_threshold: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.FrozenCore",
        {"per_atom_n_threshold": Q("per_atom_n_threshold", "int", shape=('*',), description="For each atom (in input order), maximum principal quantum number *n* that will be **frozen**. -1 means “no freezing for that atom”."),
        "per_atom_z_threshold": Q("per_atom_z_threshold", "int", shape=('*',), description="Alternative per-atom rule: freeze all core shells with atomic number Z ≤ value. Entries of 0 disable the rule for that atom.")},
        {},
        "Section defining the frozen-core approximation settings for molecular electronic-structure methods. In the frozen-core approximation, selected inner-shell (core) orbitals are excluded from the orbital optimization or post-SCF…",
    )

FrozenCore._m_definition.cls = FrozenCore


class IntegralDecomposition(_data.ArchiveSection):
    """A general class for integral decomposition techniques that approximate Coulomb and/or exchange integrals to reduce computational cost in quantum chemistry."""

    __slots__ = ()
    approximated_term: str
    approximation_type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.IntegralDecomposition",
        {"approximated_term": Q("approximated_term", "enum", values=('cc', 'coulomb', 'exchange', 'explicit_correlation', 'jk', 'mp2', 'two_electron'), description="The targeted term(s) being approximated. If not provided, it will be inferred from `approximation_type`. For backward compatibility, narrow values are safely widened (e.g., RIJK + 'exchange' → 'jk')."),
        "approximation_type": Q("approximation_type", "enum", values=('CD', 'CD_F12', 'RIJ', 'RIJCOSX', 'RIJK', 'SENEX'), description="RIJ : also known as RIJONX, where only Coulomb integrals are approximated. RIJK : both Coulomb and exchange integrals. RIJCOSX : RIJ for Coulomb and COSX for HF exchange. SENEX : Similar to COSX, relevant for Turbomole. CD : Cholesky…")},
        {},
        "A general class for integral decomposition techniques that approximate Coulomb and/or exchange integrals to reduce computational cost in quantum chemistry.",
    )

IntegralDecomposition._m_definition.cls = IntegralDecomposition


class KLinePath(_data.ArchiveSection):
    """A base section used to define the settings of a k-line path within a multidimensional mesh. The `points` and other k-space quantities are defined in units of the reciprocal lattice vectors, so that to obtain their Cartesian coordinates…"""

    __slots__ = ()
    high_symmetry_path_names: list[str]
    high_symmetry_path_values: list[float]
    n_line_points: int
    points: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.KLinePath",
        {"high_symmetry_path_names": Q("high_symmetry_path_names", "str", shape=('*',), description="List of the high-symmetry path names followed in the k-line path. This quantity is directly coupled with `high_symmetry_path_value`. E.g., in a cubic lattice: `high_symmetry_path_names = ['Gamma', 'X', 'Y', 'Gamma']`."),
        "high_symmetry_path_values": Q("high_symmetry_path_values", "float", shape=('*', 3), description="List of the high-symmetry path values in units of the `reciprocal_lattice_vectors` in the k-line path. This quantity is directly coupled with `high_symmetry_path_names`. E.g., in a cubic lattice: `high_symmetry_path_value = [[0, 0, 0],…"),
        "n_line_points": Q("n_line_points", "int", description="Number of points in the k-line path."),
        "points": Q("points", "float", shape=('n_line_points', 3), description="List of all the points in the k-line path in units of the `reciprocal_lattice_vectors`.")},
        {},
        "A base section used to define the settings of a k-line path within a multidimensional mesh. The `points` and other k-space quantities are defined in units of the reciprocal lattice vectors, so that to obtain their Cartesian coordinates…",
    )

KLinePath._m_definition.cls = KLinePath


class KSpace(NumericalSettings):
    """A base section used to specify the settings of the k-space. This section contains two main sub-sections, depending on the k-space sampling: `k_mesh` or `k_line_path`."""

    __slots__ = ()
    reciprocal_lattice_vectors: Quantity
    k_line_path: KLinePath
    k_mesh: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.KSpace",
        {"reciprocal_lattice_vectors": Q("reciprocal_lattice_vectors", "float", unit="1 / meter", shape=(3, 3), description="Reciprocal lattice vectors of the simulated cell, in Cartesian coordinates and including the $2 pi$ pre-factor. The first index runs over each lattice vector. The second index runs over the $x, y, z$ Cartesian coordinates.")},
        {"k_line_path": S("k_line_path", "nomad_simulations.schema_packages.numerical_settings.KLinePath", False),
        "k_mesh": S("k_mesh", "nomad_simulations.schema_packages.numerical_settings.KMesh", True)},
        "A base section used to specify the settings of the k-space. This section contains two main sub-sections, depending on the k-space sampling: `k_mesh` or `k_line_path`.",
    )

KSpace._m_definition.cls = KSpace


class LocalCorrelationSettings(NumericalSettings):
    """Numerical controls for local-correlation approximations used in correlated wavefunction calculations such as local MP2 or local coupled cluster."""

    __slots__ = ()
    screening_thresholds: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.LocalCorrelationSettings",
        {},
        {"screening_thresholds": S("screening_thresholds", "nomad_simulations.schema_packages.numerical_settings.LocalCorrelationThreshold", True)},
        "Numerical controls for local-correlation approximations used in correlated wavefunction calculations such as local MP2 or local coupled cluster.",
    )

LocalCorrelationSettings._m_definition.cls = LocalCorrelationSettings


class LocalCorrelationThreshold(_data.ArchiveSection):
    """Numerical cutoff controlling screening in a local-correlation workflow."""

    __slots__ = ()
    applies_to: str
    name: str
    value: float
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.LocalCorrelationThreshold",
        {"applies_to": Q("applies_to", "enum", values=('amplitude_screening', 'local_virtual_space', 'occupied_domain', 'other', 'pair_screening', 'triple_screening'), description="Local-correlation object or screening stage controlled by this code- or method-specific threshold."),
        "name": Q("name", "str", description="Code- or method-specific threshold label, e.g. `TCutPNO` or `TCutPairs`."),
        "value": Q("value", "float", description="Numerical value of the local-correlation screening threshold.")},
        {},
        "Numerical cutoff controlling screening in a local-correlation workflow.",
    )

LocalCorrelationThreshold._m_definition.cls = LocalCorrelationThreshold


class MultireferencePTSettings(NumericalSettings):
    """Numerical controls for multireference perturbation treatments (CASPT/NEVPT/RASPT/MRMP/XMCQDPT)."""

    __slots__ = ()
    contraction_type: str
    imaginary_level_shift: Quantity
    ipea_shift: Quantity
    real_level_shift: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.MultireferencePTSettings",
        {"contraction_type": Q("contraction_type", "enum", values=('internally_contracted', 'partially_contracted', 'strongly_contracted', 'uncontracted'), description="Contraction flavour used for the perturbative correction. • strongly_contracted : strongly contracted NEVPT / CASPT variants • partially_contracted: partially contracted NEVPT / CASPT variants • internally_contracted: generic internal…"),
        "imaginary_level_shift": Q("imaginary_level_shift", "float", unit="hartree", description="Imaginary level shift used as an alternative intruder-state stabilizer. Typically a small positive value (e.g., 0.1 Ha)."),
        "ipea_shift": Q("ipea_shift", "float", unit="hartree", description="IPEA shift applied to the zeroth-order Hamiltonian. Defaults vary by code (often 0.25 Ha)."),
        "real_level_shift": Q("real_level_shift", "float", unit="hartree", description="Real level shift applied to denominators to mitigate intruder states. Common values are 0.1-0.3 Ha.")},
        {},
        "Numerical controls for multireference perturbation treatments (CASPT/NEVPT/RASPT/MRMP/XMCQDPT).",
    )

MultireferencePTSettings._m_definition.cls = MultireferencePTSettings


class MultireferenceSCFSettings(NumericalSettings):
    """Numerical knobs for multireference SCF optimizations (CASSCF/RASSCF/DMRG-SCF)."""

    __slots__ = ()
    min_subspace_gap: Quantity
    shift_active: Quantity
    shift_core: Quantity
    shift_virtual: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.MultireferenceSCFSettings",
        {"min_subspace_gap": Q("min_subspace_gap", "float", unit="hartree", description="Minimum enforced energy separation between orbital subspaces, typically to keep active/inactive/virtual spaces apart."),
        "shift_active": Q("shift_active", "float", unit="hartree", description="Level shift applied to the active orbitals (e.g., Molpro `SHIFTO`). Can be positive or negative."),
        "shift_core": Q("shift_core", "float", unit="hartree", description="Static down-shift applied to the core/internal block. Helps decouple inactive orbitals from the active space."),
        "shift_virtual": Q("shift_virtual", "float", unit="hartree", description="Static up-shift applied to the virtual orbital block during macro iterations. Use when virtuals alone are shifted.")},
        {},
        "Numerical knobs for multireference SCF optimizations (CASSCF/RASSCF/DMRG-SCF).",
    )

MultireferenceSCFSettings._m_definition.cls = MultireferenceSCFSettings


class PPCutoff(_data.ArchiveSection):
    """A single plane-wave cutoff recommendation for a pseudopotential, specifying context metadata such as which physical expansion it controls (wavefunction, charge density, etc.) and its precision (package recommendation, library tier, or…"""

    __slots__ = ()
    cutoff_kind: str
    cutoff_role: str
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.PPCutoff",
        {"cutoff_kind": Q("cutoff_kind", "enum", values=('augmentation', 'charge_density', 'response', 'unavailable', 'wavefunction'), description="Identifies which physical expansion this cutoff controls. Plane-wave DFT codes use different cutoffs for the wavefunction basis, charge density grid, PAW augmentation charges, and response functions (e.g., for GW calculations). This…"),
        "cutoff_role": Q("cutoff_role", "enum", values=('balanced', 'fast', 'recommended', 'recommended_max', 'recommended_min', 'stringent'), description="Pseudopotential files may provide more than one cutoff recommendation. This field captures the recommendation context for the cutoff value: whether it represents a single simulation package recommendation, bounds in a recommended range…"),
        "value": Q("value", "float", unit="joule", description="The cutoff energy.")},
        {},
        "A single plane-wave cutoff recommendation for a pseudopotential, specifying context metadata such as which physical expansion it controls (wavefunction, charge density, etc.) and its precision (package recommendation, library tier, or…",
    )

PPCutoff._m_definition.cls = PPCutoff


class Pseudopotential(NumericalSettings):
    """Section containing high-level metadata (type, cutoff energy, XC functional) that identifies which pseudopotential was used. Pseudopotentials approximate the potential of core electrons and the nucleus, enabling efficient treatment of…"""

    __slots__ = ()
    is_gw_optimized: bool
    is_norm_conserving: bool
    l_max: int
    lm_max: int
    n_valence_electrons: float
    name: str
    pseudization_scheme: str
    r_core: Quantity
    reference_configuration: str
    species_scope: list[ArchiveReference]
    type: str
    cutoffs: SectionList
    relativistic_treatment: RelativityModel
    xc_functional: XCFunctional
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.Pseudopotential",
        {"is_gw_optimized": Q("is_gw_optimized", "bool", description="Whether this pseudopotential was optimized for GW/excited-state calculations. GW-optimized pseudopotentials are validated for scattering properties far above the Fermi level and typically include more semi-core states. They remain valid…"),
        "is_norm_conserving": Q("is_norm_conserving", "bool", description="Denotes whether the pseudopotential is norm-conserving."),
        "l_max": Q("l_max", "int", description="Maximum angular momentum of the pseudopotential projectors."),
        "lm_max": Q("lm_max", "int", description="Maximum magnetic quantum number of the pseudopotential projectors."),
        "n_valence_electrons": Q("n_valence_electrons", "float", description="Number of valence electrons explicitly treated by the pseudopotential. This also determines the effective ionic charge seen by the valence electrons."),
        "name": Q("name", "str", description="Native code name of the pseudopotential."),
        "pseudization_scheme": Q("pseudization_scheme", "enum", values=('Bessel', 'Extra-Soft', 'Polynomial', 'Troullier-Martins', 'unavailable'), description="Method used to generate the smooth pseudopotential: - `'Troullier-Martins'`: Standard scheme with continuous derivatives - `'Polynomial'`: Polynomial matching at core radius - `'Bessel'`: Bessel function based construction -…"),
        "r_core": Q("r_core", "float", unit="meter", description="Core radius defining the pseudopotential smoothing region: - For norm-conserving and ultrasoft pseudopotentials: smaller values require higher cutoff energies but provide better transferability and accuracy - For PAW: augmentation…"),
        "reference_configuration": Q("reference_configuration", "str", description="Electronic configuration used to generate the pseudopotential (e.g., \"3s1 3d0.5\" or \"3p6 3d7 4s1\"). Documents the valence electron occupations used during generation. The configuration string may only show the outermost valence orbitals…"),
        "species_scope": Q("species_scope", "reference", shape=('*',), description="References to the `AtomsState` sections using this pseudopotential."),
        "type": Q("type", "enum", values=('NC', 'NC-PAW', 'NC-PAW-GW', 'PAW', 'US'), description="Pseudopotential formalism classification.")},
        {"cutoffs": S("cutoffs", "nomad_simulations.schema_packages.numerical_settings.PPCutoff", True),
        "relativistic_treatment": S("relativistic_treatment", "nomad_simulations.schema_packages.model_method.RelativityModel", False),
        "xc_functional": S("xc_functional", "nomad_simulations.schema_packages.model_method.XCFunctional", False)},
        "Section containing high-level metadata (type, cutoff energy, XC functional) that identifies which pseudopotential was used. Pseudopotentials approximate the potential of core electrons and the nucleus, enabling efficient treatment of…",
    )

Pseudopotential._m_definition.cls = Pseudopotential


class SelfConsistency(NumericalSettings):
    """Deprecated. The self-consistent field (SCF) convergence concept has been split across the workflow schema: per-iteration measured data lives in `SCFSteps` (see outputs.py); the per-property convergence thresholds (`threshold_change`)…"""

    __slots__ = ()
    n_max_iterations: int
    scf_minimization_algorithm: str
    threshold_change: float
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.SelfConsistency",
        {"n_max_iterations": Q("n_max_iterations", "int", description="Specifies the maximum number of allowed self-consistent iterations. Convergence is not reached once the number of iterations exceeds this quantity."),
        "scf_minimization_algorithm": Q("scf_minimization_algorithm", "str", description="Specifies the algorithm used for self consistency minimization."),
        "threshold_change": Q("threshold_change", "float", description="Specifies the threshold for the change between two subsequent self-consistent iterations on a given output property. Convergence is reached once this total change is below this threshold. Supports flexible units (e.g., energy in…")},
        {},
        "Deprecated. The self-consistent field (SCF) convergence concept has been split across the workflow schema: per-iteration measured data lives in `SCFSteps` (see outputs.py); the per-property convergence thresholds (`threshold_change`)…",
    )

SelfConsistency._m_definition.cls = SelfConsistency


class Smearing(NumericalSettings):
    """Section specifying the smearing of the occupation numbers to either simulate temperature effects or improve SCF convergence."""

    __slots__ = ()
    kind: str
    width: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.Smearing",
        {"kind": Q("kind", "enum", values=('Fermi-Dirac', 'Gaussian', 'Methfessel-Paxton'), description="Smearing routine employed."),
        "width": Q("width", "float", unit="joule", description="Width of the smearing distribution.")},
        {},
        "Section specifying the smearing of the occupation numbers to either simulate temperature effects or improve SCF convergence.",
    )

Smearing._m_definition.cls = Smearing


class SolvationSettings(NumericalSettings):
    """Numerical and evaluation settings for implicit-solvation models. Stores discretization and solver choices (surface tessellation, PB grids, etc.)."""

    __slots__ = ()
    born_radii_particle_indices: list[int]
    born_radii_system_ref: ArchiveReference
    effective_born_radii: Quantity
    epsilon_interior: float
    ionic_strength: Quantity
    n_born: int
    surface_tessellation: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.numerical_settings.SolvationSettings",
        {"born_radii_particle_indices": Q("born_radii_particle_indices", "int", shape=('n_born',), description="Optional indices into born_radii_system_ref's particle list. If omitted, a 1:1 mapping to that system's particle ordering is assumed."),
        "born_radii_system_ref": Q("born_radii_system_ref", "reference", description="ModelSystem whose particle ordering the Born radii refer to. If omitted, normalization should default to the last representative ModelSystem."),
        "effective_born_radii": Q("effective_born_radii", "float", unit="meter", shape=('n_born',), description="Per-particle effective Born radii R_i^Born used by GB/GBSA electrostatics."),
        "epsilon_interior": Q("epsilon_interior", "float", description="Interior (solute) dielectric ε_in; GB/PB often use ε_in > 1. Default is 1.0 if missing."),
        "ionic_strength": Q("ionic_strength", "float", unit="mole / liter", description="Bulk ionic strength (salt) for PB; optional for GB parameterizations."),
        "n_born": Q("n_born", "int", description="Number of Born radii provided (length of effective_born_radii)."),
        "surface_tessellation": Q("surface_tessellation", "int", shape=('*',), description="Number of Lebedev/Geodesic points per atom used in the cavity discretisation (relevant for surface-integral PCM codes).")},
        {},
        "Numerical and evaluation settings for implicit-solvation models. Stores discretization and solver choices (surface tessellation, PB grids, etc.).",
    )

SolvationSettings._m_definition.cls = SolvationSettings


class Outputs(SimulationTime):
    """Output properties of a simulation. This base class can be used for inheritance in any of the output properties defined in this schema."""

    __slots__ = ()
    model_method_ref: ArchiveReference
    model_system_ref: ArchiveReference
    absorption_spectra: SectionList
    chemical_potentials: SectionList
    crystal_field_splittings: SectionList
    electronic_band_gaps: SectionList
    electronic_band_structures: SectionList
    electronic_dos: SectionList
    electronic_eigenvalues: SectionList
    electronic_greens_functions: SectionList
    electronic_self_energies: SectionList
    fermi_surfaces: SectionList
    hopping_matrices: SectionList
    hybridization_functions: SectionList
    kinetic_energies: SectionList
    molecular_orbitals: SectionList
    occupancies: SectionList
    permittivities: SectionList
    potential_energies: SectionList
    quasiparticle_weights: SectionList
    radii_of_gyration: SectionList
    scf_steps: SCFSteps
    temperatures: SectionList
    total_energies: SectionList
    total_forces: SectionList
    xas_spectra: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.outputs.Outputs",
        {"model_method_ref": Q("model_method_ref", "reference", description="Reference to the `ModelMethod` section containing the details of the mathematical model with which the output physical properties were calculated."),
        "model_system_ref": Q("model_system_ref", "reference", description="Reference to the `ModelSystem` section in which the output physical properties were calculated.")},
        {"absorption_spectra": S("absorption_spectra", "nomad_simulations.schema_packages.properties.spectral_profile.AbsorptionSpectrum", True),
        "chemical_potentials": S("chemical_potentials", "nomad_simulations.schema_packages.properties.thermodynamics.ChemicalPotential", True),
        "crystal_field_splittings": S("crystal_field_splittings", "nomad_simulations.schema_packages.properties.hopping_matrix.CrystalFieldSplitting", True),
        "electronic_band_gaps": S("electronic_band_gaps", "nomad_simulations.schema_packages.properties.band_gap.ElectronicBandGap", True),
        "electronic_band_structures": S("electronic_band_structures", "nomad_simulations.schema_packages.properties.band_structure.ElectronicBandStructure", True),
        "electronic_dos": S("electronic_dos", "nomad_simulations.schema_packages.properties.spectral_profile.ElectronicDensityOfStates", True),
        "electronic_eigenvalues": S("electronic_eigenvalues", "nomad_simulations.schema_packages.properties.electronic_eigenvalues.ElectronicEigenvalues", True),
        "electronic_greens_functions": S("electronic_greens_functions", "nomad_simulations.schema_packages.properties.greens_function.ElectronicGreensFunction", True),
        "electronic_self_energies": S("electronic_self_energies", "nomad_simulations.schema_packages.properties.greens_function.ElectronicSelfEnergy", True),
        "fermi_surfaces": S("fermi_surfaces", "nomad_simulations.schema_packages.properties.fermi_surface.FermiSurface", True),
        "hopping_matrices": S("hopping_matrices", "nomad_simulations.schema_packages.properties.hopping_matrix.HoppingMatrix", True),
        "hybridization_functions": S("hybridization_functions", "nomad_simulations.schema_packages.properties.greens_function.HybridizationFunction", True),
        "kinetic_energies": S("kinetic_energies", "nomad_simulations.schema_packages.properties.energies.KineticEnergy", True),
        "molecular_orbitals": S("molecular_orbitals", "nomad_simulations.schema_packages.properties.molecular_orbitals.MolecularOrbitals", True),
        "occupancies": S("occupancies", "nomad_simulations.schema_packages.properties.electronic_eigenvalues.Occupancy", True),
        "permittivities": S("permittivities", "nomad_simulations.schema_packages.properties.permittivity.Permittivity", True),
        "potential_energies": S("potential_energies", "nomad_simulations.schema_packages.properties.energies.PotentialEnergy", True),
        "quasiparticle_weights": S("quasiparticle_weights", "nomad_simulations.schema_packages.properties.greens_function.QuasiparticleWeight", True),
        "radii_of_gyration": S("radii_of_gyration", "nomad_simulations.schema_packages.properties.structure.RadiusOfGyration", True),
        "scf_steps": S("scf_steps", "nomad_simulations.schema_packages.outputs.SCFSteps", False),
        "temperatures": S("temperatures", "nomad_simulations.schema_packages.properties.thermodynamics.Temperature", True),
        "total_energies": S("total_energies", "nomad_simulations.schema_packages.properties.energies.TotalEnergy", True),
        "total_forces": S("total_forces", "nomad_simulations.schema_packages.properties.forces.TotalForce", True),
        "xas_spectra": S("xas_spectra", "nomad_simulations.schema_packages.properties.spectral_profile.XASSpectrum", True)},
        "Output properties of a simulation. This base class can be used for inheritance in any of the output properties defined in this schema.",
    )

Outputs._m_definition.cls = Outputs


class SCFSteps(_data.ArchiveSection):
    """Data recorded at each step of a self-consistent DFT calculation. The SCF quantities describe the iterative convergence process for one system configuration, i.e. within one `Outputs` section. They do not describe a sequence of…"""

    __slots__ = ()
    code_specific_quantities: dict[str, Any]
    delta_charge_abs: Quantity
    delta_charge_density_rms: Quantity
    delta_charge_relative: Quantity
    delta_density_matrix_max: Quantity
    delta_density_matrix_rms: Quantity
    delta_energies_total: Quantity
    delta_force_abs: Quantity
    delta_potential_rms: Quantity
    delta_wavefunction_rms: Quantity
    durations: Quantity
    energies_total: Quantity
    energy_error_estimate: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.outputs.SCFSteps",
        {"code_specific_quantities": Q("code_specific_quantities", "json", description="Code specific quantities that are recorded during SCF convergence."),
        "delta_charge_abs": Q("delta_charge_abs", "float", unit="coulomb", shape=('*',), description="Volume-integrated absolute change of the electron density between consecutive SCF steps, `integral |rho_n(r) - rho_(n-1)(r)| d^3r`, expressed as a charge (equivalently a number of electrons). Reported by all-electron codes such as…"),
        "delta_charge_density_rms": Q("delta_charge_density_rms", "float", unit="coulomb / meter ** 3", shape=('*',), description="Root mean square, over real-space grid points, of the change of the electron density between consecutive SCF steps. Unlike `delta_charge_abs` the volume is retained, so this is a charge density. Reported by plane-wave codes such as VASP…"),
        "delta_charge_relative": Q("delta_charge_relative", "float", unit="dimensionless", shape=('*',), description="Integrated absolute density change normalized by the electron count, `integral |rho_n - rho_(n-1)| d^3r / N`, hence dimensionless. Reported by exciting (\"charge distance\") and GPAW (per valence electron)."),
        "delta_density_matrix_max": Q("delta_density_matrix_max", "float", unit="dimensionless", shape=('*',), description="Maximum absolute change of the density-matrix elements `P_munu` between consecutive SCF steps; the max-norm counterpart of `delta_density_matrix_rms`. Reported by Gaussian-basis codes such as CP2K, CRYSTAL (`PX`), and ORCA (`Max-DP`)."),
        "delta_density_matrix_rms": Q("delta_density_matrix_rms", "float", unit="dimensionless", shape=('*',), description="Root mean square of the change of the density-matrix elements `P_munu` (in the non-orthonormal atomic-orbital basis) between consecutive SCF steps. The elements are dimensionless, so is this residual. Reported by Gaussian-basis codes…"),
        "delta_energies_total": Q("delta_energies_total", "float", unit="joule", shape=('*',), description="Absolute change of total energy between consecutive SCF steps. When derived from `energies_total`, the values follow $\\Delta E_i = \\lvert E_{i+1} - E_i \\rvert$, so N SCF energies produce N - 1 energy deltas."),
        "delta_force_abs": Q("delta_force_abs", "float", unit="newton", shape=('*',), description="Absolute change of forces at each SCF step."),
        "delta_potential_rms": Q("delta_potential_rms", "float", unit="joule", shape=('*',), description="Root mean square of change of potential energy at each SCF step."),
        "delta_wavefunction_rms": Q("delta_wavefunction_rms", "float", unit="dimensionless", shape=('*',), description="Root mean square of change of wavefunction coefficients at each SCF step. Dimensionless quantity representing convergence of orbital coefficients."),
        "durations": Q("durations", "float", unit="second", shape=('*',), description="Time spent at each SCF step."),
        "energies_total": Q("energies_total", "float", unit="joule", shape=('*',), description="Ordered sequence of total energies from the SCF iterations within one system configuration."),
        "energy_error_estimate": Q("energy_error_estimate", "float", unit="joule", shape=('*',), description="Estimate of the remaining error in the total energy at each SCF step, derived from the density residual rather than from the change of the total energy itself. For example, Quantum ESPRESSO's \"estimated scf accuracy\" is the Hartree…")},
        {},
        "Data recorded at each step of a self-consistent DFT calculation. The SCF quantities describe the iterative convergence process for one system configuration, i.e. within one `Outputs` section. They do not describe a sequence of…",
    )

SCFSteps._m_definition.cls = SCFSteps


class WorkflowOutputs(Outputs):
    """This section contains output properties that depend on a single system, but were calculated as part of a workflow (e.g., the energies from a geometry optimization), and thus may include step information."""

    __slots__ = ()
    step: int
    _m_definition = D(
        "nomad_simulations.schema_packages.outputs.WorkflowOutputs",
        {"step": Q("step", "int", description="The step number with respect to the workflow.")},
        {},
        "This section contains output properties that depend on a single system, but were calculated as part of a workflow (e.g., the energies from a geometry optimization), and thus may include step information.",
    )

WorkflowOutputs._m_definition.cls = WorkflowOutputs


class TrajectoryOutputs(WorkflowOutputs):
    """This section contains output properties that depend on a single system, but were calculated as part of a trajectory (e.g., temperatures from a molecular dynamics simulation), and thus may include time information."""

    __slots__ = ()
    time: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.outputs.TrajectoryOutputs",
        {"time": Q("time", "float", unit="picosecond", description="The elapsed simulated physical time since the start of the trajectory.")},
        {},
        "This section contains output properties that depend on a single system, but were calculated as part of a trajectory (e.g., temperatures from a molecular dynamics simulation), and thus may include time information.",
    )

TrajectoryOutputs._m_definition.cls = TrajectoryOutputs


class PhysicalProperty(_metainfo_common.PlotSection):
    """A base section for computational output properties, containing all relevant (meta)data. This includes support for visualization and plotting."""

    __slots__ = ()
    contribution_type: str
    entity_ref: ArchiveReference
    iri: str
    is_converged: bool
    is_derived: bool
    label: str
    name: str
    physical_property_ref: ArchiveReference
    type: str
    contributions: SectionList
    errors: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.physical_property.PhysicalProperty",
        {"contribution_type": Q("contribution_type", "str", description="Type of contribution to the physical property. Hence, only applies to `contributions` instances. Example: `TotalEnergy` may have contributions like _kinetic_, _potential_, etc."),
        "entity_ref": Q("entity_ref", "reference", description="Reference to the entity that the physical property refers to. Examples: - a simulated physical property may refer to the macroscopic system as a whole. In that case, `outputs.model_system_ref` (see outputs.py) points to the…"),
        "iri": Q("iri", "str", description="Internationalized Resource Identifier (IRI) pointing to a definition, typically within a larger, ontological framework."),
        "is_converged": Q("is_converged", "bool", description="Flag indicating whether the calculation that yields this physical property is converged or not after a SCF or optimization process. This information is obtained from the workflow section."),
        "is_derived": Q("is_derived", "bool", description="Flag indicating whether the physical property is derived from other physical properties. We make the distinction between directly parsed and derived physical properties: - Directly parsed: the physical property is directly parsed from…"),
        "label": Q("label", "str", description="Label for additional classification of the physical property. Example: an `ElectronicBandGap` can be labeled as `'DFT'` or `'GW'` depending on the methodology used to calculate it."),
        "name": Q("name", "str", description="Name of the physical property. Example: `'ElectronicBandGap'`."),
        "physical_property_ref": Q("physical_property_ref", "reference", description="Reference to the `PhysicalProperty` section from which the physical property was derived. If `physical_property_ref` is populated, the quantity `is_derived` is set to True via normalization."),
        "type": Q("type", "str", description="Type categorization of the physical property. Example: an `ElectronicBandGap` can be `'direct'` or `'indirect'`.")},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.physical_property.PhysicalProperty", True),
        "errors": S("errors", "nomad_simulations.schema_packages.errors.ErrorEstimate", True)},
        "A base section for computational output properties, containing all relevant (meta)data. This includes support for visualization and plotting.",
    )

PhysicalProperty._m_definition.cls = PhysicalProperty


class ElectronicBandGap(PhysicalProperty):
    """Energy difference between the highest occupied electronic state and the lowest unoccupied electronic state."""

    __slots__ = ()
    momentum_transfer: list[float]
    spin_channel: int
    type: str
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.band_gap.ElectronicBandGap",
        {"momentum_transfer": Q("momentum_transfer", "float", shape=(2, 3), description="If the electronic band gap is `'indirect'`, the reciprocal momentum transfer for which the band gap is defined in units of the `reciprocal_lattice_vectors`. The initial and final momentum 3D vectors are given in the first and second…"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic band gap. It can take values of 0 or 1."),
        "type": Q("type", "enum", values=('direct', 'indirect'), description="Type categorization of the electronic band gap. This quantity is directly related with `momentum_transfer` as by definition, the electronic band gap is `'direct'` for zero momentum transfer (or if `momentum_transfer` is `None`) and…"),
        "value": Q("value", "float", unit="joule", description="The value of the electronic band gap. This value must be positive.")},
        {},
        "Energy difference between the highest occupied electronic state and the lowest unoccupied electronic state.",
    )

ElectronicBandGap._m_definition.cls = ElectronicBandGap


class BaseElectronicEigenvalues(PhysicalProperty):
    """A base section used to define basic quantities for the `ElectronicEigenvalues` and `ElectronicBandStructure` properties."""

    __slots__ = ()
    n_levels: int
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.electronic_eigenvalues.BaseElectronicEigenvalues",
        {"n_levels": Q("n_levels", "int", description="Number of energy levels per sampling point."),
        "value": Q("value", "float", unit="joule", shape=('*', '*'), description="Value of the electronic eigenvalues.")},
        {},
        "A base section used to define basic quantities for the `ElectronicEigenvalues` and `ElectronicBandStructure` properties.",
    )

BaseElectronicEigenvalues._m_definition.cls = BaseElectronicEigenvalues


class ElectronicEigenvalues(BaseElectronicEigenvalues):
    """NOMAD section ``nomad_simulations.schema_packages.properties.electronic_eigenvalues.ElectronicEigenvalues``."""

    __slots__ = ()
    highest_occupied: Quantity
    lowest_unoccupied: Quantity
    occupation: list[float]
    spin_channel: int
    contributions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.electronic_eigenvalues.ElectronicEigenvalues",
        {"highest_occupied": Q("highest_occupied", "float", unit="joule", description="Highest occupied electronic eigenvalue. Together with `lowest_unoccupied`, it defines the electronic band gap."),
        "lowest_unoccupied": Q("lowest_unoccupied", "float", unit="joule", description="Lowest unoccupied electronic eigenvalue. Together with `highest_occupied`, it defines the electronic band gap."),
        "occupation": Q("occupation", "float", shape=('*', 'n_levels'), description="Occupation of the electronic eigenvalues. This is a number depending whether the `spin_channel` has been set or not. If `spin_channel` is set, then this number is between 0 and 1, where 0 means that the state is unoccupied and 1 means…"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic eigenvalues. It can take values of 0 or 1.")},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.properties.electronic_eigenvalues.BaseElectronicEigenvalues", True)},
        "",
    )

ElectronicEigenvalues._m_definition.cls = ElectronicEigenvalues


class ElectronicBandStructure(ElectronicEigenvalues):
    """Accessible energies by the charges (electrons and holes) in the reciprocal space."""

    __slots__ = ()
    reciprocal_cell: ArchiveReference
    k_path: KLinePath_
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.band_structure.ElectronicBandStructure",
        {"reciprocal_cell": Q("reciprocal_cell", "reference", description="Reciprocal lattice vectors associated with the k-space sampling used for these eigenvalues, taken from the corresponding `KSpace` numerical settings.")},
        {"k_path": S("k_path", "nomad_simulations.schema_packages.variables.KLinePath", False)},
        "Accessible energies by the charges (electrons and holes) in the reciprocal space.",
    )

ElectronicBandStructure._m_definition.cls = ElectronicBandStructure


class Occupancy(PhysicalProperty):
    """Electrons occupancy of an atom per orbital and spin. This is a number defined between 0 and 1 for spin-polarized systems, and between 0 and 2 for non-spin-polarized systems. This property is important when studying if an orbital or spin…"""

    __slots__ = ()
    orbitals_state_ref: ArchiveReference
    spin_channel: int
    value: float
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.electronic_eigenvalues.Occupancy",
        {"orbitals_state_ref": Q("orbitals_state_ref", "reference", description="Reference to the `ElectronicState` section in which the occupancy is calculated. This can reference individual orbitals, orbital manifolds, or hybrid/molecular orbitals. The parent AtomsState can be accessed via…"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic property. It can take values of 0 and 1."),
        "value": Q("value", "float", description="Value of the electronic occupancy for the orbital defined by `orbitals_state_ref`. If `spin_channel` is set, then this number is between 0 and 1, where 0 means that the state is unoccupied and 1 means that the state is fully occupied;…")},
        {},
        "Electrons occupancy of an atom per orbital and spin. This is a number defined between 0 and 1 for spin-polarized systems, and between 0 and 2 for non-spin-polarized systems. This property is important when studying if an orbital or spin…",
    )

Occupancy._m_definition.cls = Occupancy


class BaseEnergy(PhysicalProperty):
    """Abstract class used to define a common `value` quantity with the appropriate units for different types of energies, which avoids repeating the definitions for each energy class."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.energies.BaseEnergy",
        {"value": Q("value", "float", unit="joule")},
        {},
        "Abstract class used to define a common `value` quantity with the appropriate units for different types of energies, which avoids repeating the definitions for each energy class.",
    )

BaseEnergy._m_definition.cls = BaseEnergy


class KineticEnergy(BaseEnergy):
    """Physical property section describing the kinetic energy of a (sub)system."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.energies.KineticEnergy",
        {},
        {},
        "Physical property section describing the kinetic energy of a (sub)system.",
    )

KineticEnergy._m_definition.cls = KineticEnergy


class PotentialEnergy(BaseEnergy):
    """Physical property section describing the potential energy of a (sub)system."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.energies.PotentialEnergy",
        {},
        {},
        "Physical property section describing the potential energy of a (sub)system.",
    )

PotentialEnergy._m_definition.cls = PotentialEnergy


class TotalEnergy(BaseEnergy):
    """The converged total energy of one system configuration. Individual energetic components belong inside this section through its `contributions` subsections. The listed contributions do not have to be exhaustive, so the total energy is…"""

    __slots__ = ()
    contributions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.energies.TotalEnergy",
        {},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.properties.energies.BaseEnergy", True)},
        "The converged total energy of one system configuration. Individual energetic components belong inside this section through its `contributions` subsections. The listed contributions do not have to be exhaustive, so the total energy is…",
    )

TotalEnergy._m_definition.cls = TotalEnergy


class FermiSurface(PhysicalProperty):
    """Energy boundary in reciprocal space that separates the filled and empty electronic states in a metal. It is related with the crossing points in reciprocal space by the chemical potential or, equivalently at zero temperature, the Fermi…"""

    __slots__ = ()
    n_bands: int
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.fermi_surface.FermiSurface",
        {"n_bands": Q("n_bands", "int", description="Number of bands / eigenvalues.")},
        {},
        "Energy boundary in reciprocal space that separates the filled and empty electronic states in a metal. It is related with the crossing points in reciprocal space by the chemical potential or, equivalently at zero temperature, the Fermi…",
    )

FermiSurface._m_definition.cls = FermiSurface


class BaseForce(PhysicalProperty):
    """Base class used to define a common `value` quantity with the appropriate units for different types of forces, which avoids repeating the definitions for each force class."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.forces.BaseForce",
        {"value": Q("value", "float", unit="newton", shape=('*', '*'))},
        {},
        "Base class used to define a common `value` quantity with the appropriate units for different types of forces, which avoids repeating the definitions for each force class.",
    )

BaseForce._m_definition.cls = BaseForce


class TotalForce(BaseForce):
    """The total force of a system. `contributions` specify individual contributions to the `TotalForce`."""

    __slots__ = ()
    contributions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.forces.TotalForce",
        {},
        {"contributions": S("contributions", "nomad_simulations.schema_packages.properties.forces.BaseForce", True)},
        "The total force of a system. `contributions` specify individual contributions to the `TotalForce`.",
    )

TotalForce._m_definition.cls = TotalForce


class BaseGreensFunction(PhysicalProperty):
    """A base class used to define shared commonalities between Green's function-related properties. This is the case for `ElectronicGreensFunction`, `ElectronicSelfEnergy`, `HybridizationFunction` in DMFT simulations."""

    __slots__ = ()
    entity_ref: ArchiveReference
    local_model_type: str
    n_atoms: int
    space_id: str
    spin_channel: int
    imaginary_time: ImaginaryTime
    k_mesh: KMesh_
    matsubara_frequency: MatsubaraFrequency
    real_frequency: Frequency
    time: Time
    wigner_seitz: WignerSeitz
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.greens_function.BaseGreensFunction",
        {"entity_ref": Q("entity_ref", "reference", description="Reference to the `ElectronicState` section describing the correlated orbitals for which the Green's function properties are calculated. The parent AtomsState can be accessed via `entity_ref.get_parent_entity()`."),
        "local_model_type": Q("local_model_type", "enum", values=('impurity', 'lattice'), description="Type of Green's function calculated from the mapping of the local Hubbard-Kanamori model into the Anderson impurity model."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms involved in the correlations effect and used for the matrix representation of the property. Can be derived from entity_ref if needed."),
        "space_id": Q("space_id", "enum", values=('it', 'iw', 'k', 'kit', 'kiw', 'kt', 'kw', 'r', 'rit', 'riw', 'rt', 'rw', 't', 'w'), description="String used to identify the space in which the Green's function property is represented. The spaces are:"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic property. It can take values of 0 and 1.")},
        {"imaginary_time": S("imaginary_time", "nomad_simulations.schema_packages.variables.ImaginaryTime", False),
        "k_mesh": S("k_mesh", "nomad_simulations.schema_packages.variables.KMesh", False),
        "matsubara_frequency": S("matsubara_frequency", "nomad_simulations.schema_packages.variables.MatsubaraFrequency", False),
        "real_frequency": S("real_frequency", "nomad_simulations.schema_packages.variables.Frequency", False),
        "time": S("time", "nomad_simulations.schema_packages.variables.Time", False),
        "wigner_seitz": S("wigner_seitz", "nomad_simulations.schema_packages.variables.WignerSeitz", False)},
        "A base class used to define shared commonalities between Green's function-related properties. This is the case for `ElectronicGreensFunction`, `ElectronicSelfEnergy`, `HybridizationFunction` in DMFT simulations.",
    )

BaseGreensFunction._m_definition.cls = BaseGreensFunction


class ElectronicGreensFunction(BaseGreensFunction):
    """Charge-charge correlation functions."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.greens_function.ElectronicGreensFunction",
        {"value": Q("value", "other", unit="1 / joule", description="Value of the electronic Green's function matrix stored as an HDF5 dataset. The conventional dataset layout is [n_kpoints, n_frequencies, n_orbitals, n_orbitals] for k- and frequency-resolved Green's functions, but the actual dimensions…")},
        {},
        "Charge-charge correlation functions.",
    )

ElectronicGreensFunction._m_definition.cls = ElectronicGreensFunction


class ElectronicSelfEnergy(BaseGreensFunction):
    """Corrections to the energy of an electron due to its interactions with its environment."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.greens_function.ElectronicSelfEnergy",
        {"value": Q("value", "other", unit="joule", description="Value of the electronic self-energy matrix stored as an HDF5 dataset. The conventional dataset layout is [n_kpoints, n_frequencies, n_orbitals, n_orbitals] for k- and frequency-resolved self-energies, but the actual dimensions depend on…")},
        {},
        "Corrections to the energy of an electron due to its interactions with its environment.",
    )

ElectronicSelfEnergy._m_definition.cls = ElectronicSelfEnergy


class HybridizationFunction(BaseGreensFunction):
    """Dynamical hopping of the electrons in a lattice in and out of the reservoir or bath."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.greens_function.HybridizationFunction",
        {"value": Q("value", "other", unit="joule", description="Value of the electronic hybridization function stored as an HDF5 dataset. The conventional dataset layout is [n_kpoints, n_frequencies, n_orbitals, n_orbitals] for k- and frequency-resolved hybridization functions, but the actual…")},
        {},
        "Dynamical hopping of the electrons in a lattice in and out of the reservoir or bath.",
    )

HybridizationFunction._m_definition.cls = HybridizationFunction


class QuasiparticleWeight(PhysicalProperty):
    """Renormalization of the electronic mass due to the interactions with the environment. Within the Fermi liquid theory of solids, this is calculated as:"""

    __slots__ = ()
    entity_ref: ArchiveReference
    n_atoms: int
    n_correlated_orbitals: int
    spin_channel: int
    system_correlation_strengths: str
    value: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.greens_function.QuasiparticleWeight",
        {"entity_ref": Q("entity_ref", "reference", description="Reference to the `ElectronicState` section describing the correlated orbitals for which the quasiparticle weight is calculated. The parent AtomsState can be accessed via `entity_ref.get_parent_entity()`."),
        "n_atoms": Q("n_atoms", "int", description="Number of atoms involved in the correlations effect and used for the matrix representation of the quasiparticle weight. Can be derived from entity_ref if needed."),
        "n_correlated_orbitals": Q("n_correlated_orbitals", "int", description="Number of orbitals involved in the correlations effect and used for the matrix representation of the quasiparticle weight."),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic property. It can take values of 0 and 1."),
        "system_correlation_strengths": Q("system_correlation_strengths", "enum", values=('Mott insulator', 'OSMI', 'non-correlated metal', 'strongly-correlated metal'), description="String used to identify the type of system based on the strength of the electron-electron interactions."),
        "value": Q("value", "float", shape=('*',), description="Value of the quasi-particle weight matrices. Must be between 0 and 1.")},
        {},
        "Renormalization of the electronic mass due to the interactions with the environment. Within the Fermi liquid theory of solids, this is calculated as:",
    )

QuasiparticleWeight._m_definition.cls = QuasiparticleWeight


class CrystalFieldSplitting(PhysicalProperty):
    """Energy difference between the degenerated orbitals of an ion in a crystal field environment."""

    __slots__ = ()
    n_orbitals: int
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.hopping_matrix.CrystalFieldSplitting",
        {"n_orbitals": Q("n_orbitals", "int", description="Number of orbitals in the tight-binding model. The `entity_ref` reference is used to refer to the `ElectronicState` section, which navigates to the relevant basis orbitals (e.g., `SphericalSymmetryState`)."),
        "value": Q("value", "float", unit="joule", description="Value of the crystal field splittings in joules. This is the intra-orbital local contribution, i.e., the same orbital at the same Wigner-Seitz point (0, 0, 0).")},
        {},
        "Energy difference between the degenerated orbitals of an ion in a crystal field environment.",
    )

CrystalFieldSplitting._m_definition.cls = CrystalFieldSplitting


class HoppingMatrix(PhysicalProperty):
    """Transition probability between two atomic orbitals in a tight-binding model. Entity references for orbitals should use the `ElectronicState` navigation section. Individual quantum state objects (e.g., `SphericalSymmetryState`) are…"""

    __slots__ = ()
    degeneracy_factors: list[int]
    n_orbitals: int
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.hopping_matrix.HoppingMatrix",
        {"degeneracy_factors": Q("degeneracy_factors", "int", shape=('*',), description="Degeneracy of each Wigner-Seitz point."),
        "n_orbitals": Q("n_orbitals", "int", description="Number of orbitals in the tight-binding model. The `entity_ref` reference is used to refer to the `ElectronicState` section, which navigates to the relevant basis orbitals (e.g., `SphericalSymmetryState`)."),
        "value": Q("value", "other", unit="joule", description="Value of the hopping matrix in joules stored as an HDF5 dataset. The elements are complex numbers defined for each Wigner-Seitz point and each pair of orbitals. Note this contains also the onsite values, i.e., it includes the…")},
        {},
        "Transition probability between two atomic orbitals in a tight-binding model. Entity references for orbitals should use the `ElectronicState` navigation section. Individual quantum state objects (e.g., `SphericalSymmetryState`) are…",
    )

HoppingMatrix._m_definition.cls = HoppingMatrix


class MolecularOrbitals(PhysicalProperty):
    """Molecular-orbital eigenstates in an atom-centered AO basis. `spin_channel` selects the representation: set (0=alpha, 1=beta) gives spin orbitals with occupations in [0,1]; unset gives spin-summed spatial orbitals with occupations in…"""

    __slots__ = ()
    basis_set_ref: ArchiveReference
    coefficients: Any
    coefficients_im: Any
    homo_lumo_gap_normalized: Quantity
    homo_lumo_gap_parsed: Quantity
    homo_normalized: Quantity
    homo_parsed: Quantity
    kind: str
    lumo_normalized: Quantity
    lumo_parsed: Quantity
    n_ao: int
    n_mo: int
    occupations: list[float]
    role: list[str]
    spin_channel: int
    symmetry: list[str]
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.molecular_orbitals.MolecularOrbitals",
        {"basis_set_ref": Q("basis_set_ref", "reference", description="Reference to the atom-centered basis set used to expand these orbitals."),
        "coefficients": Q("coefficients", "other", description="The AO→MO coefficient matrix **C**, such that ψ_i(r) = ∑_μ C[i,μ] φ_μ(r). Row index i runs over MOs (`n_mo`), column index μ runs over AOs (`n_ao`). Expected dataset shape: [`n_mo`, `n_ao`]."),
        "coefficients_im": Q("coefficients_im", "other", description="Imaginary component of the AO→MO coefficient matrix. Combine with `coefficients` to obtain the full complex matrix: C_complex = coefficients + 1j * coefficients_im Omit for strictly real wave functions (non-relativistic calculations…"),
        "homo_lumo_gap_normalized": Q("homo_lumo_gap_normalized", "float", unit="joule", description="HOMO-LUMO gap of the derived frontier pair, taken as `lumo_normalized - homo_normalized`. Left unset when that pair is unavailable; does **not** fall back to `homo_lumo_gap_parsed`."),
        "homo_lumo_gap_parsed": Q("homo_lumo_gap_parsed", "float", unit="joule", description="HOMO-LUMO gap as directly reported by the code. Strictly a parsed value, **not** derived from `homo_parsed`/`lumo_parsed`. Leave unset if the code reports no gap directly."),
        "homo_normalized": Q("homo_normalized", "float", unit="joule", description="Highest occupied molecular orbital (HOMO) energy, derived purely from `value` and `occupations` for `kind=canonical`. Left unset when the occupied/unoccupied boundary cannot be resolved; does **not** fall back to `homo_parsed`."),
        "homo_parsed": Q("homo_parsed", "float", unit="joule", description="Highest occupied molecular orbital (HOMO) energy as reported by the code."),
        "kind": Q("kind", "enum", values=('canonical', 'localized', 'natural'), description="Classification of the orbital set by the transformation that defines it:"),
        "lumo_normalized": Q("lumo_normalized", "float", unit="joule", description="Lowest unoccupied molecular orbital (LUMO) energy, derived purely from `value` and `occupations` for `kind=canonical`. Left unset when the occupied/unoccupied boundary cannot be resolved; does **not** fall back to `lumo_parsed`."),
        "lumo_parsed": Q("lumo_parsed", "float", unit="joule", description="Lowest unoccupied molecular orbital (LUMO) energy as reported by the code."),
        "n_ao": Q("n_ao", "int", description="Number of atomic orbitals (size of the AO basis)."),
        "n_mo": Q("n_mo", "int", description="Number of molecular orbitals."),
        "occupations": Q("occupations", "float", shape=('n_mo',), description="Occupation number for each molecular orbital. Expected in [0, 2] (spin-summed; [0, 1] for spin orbitals). Occupation numbers from approximate methods (e.g. MP2/CC natural orbitals) can fall slightly outside; values beyond the…"),
        "role": Q("role", "enum", shape=('n_mo',), values=('active', 'core', 'deleted', 'inactive', 'virtual'), description="Role of each MO within a correlated calculation or active-space protocol:"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the molecular orbitals: 0 for α-spin, 1 for β-spin."),
        "symmetry": Q("symmetry", "str", shape=('n_mo',), description="Symmetry label of each MO in the molecule's point group (e.g. a₁, b₂u, π_g). Leave empty for systems with no detected symmetry."),
        "value": Q("value", "float", unit="joule", shape=('n_mo',), description="Orbital energies (eigenvalues) for each molecular orbital, mirroring `ElectronicEigenvalues.value`. Defined only for `kind=canonical`; may be absent for natural/localized orbitals.")},
        {},
        "Molecular-orbital eigenstates in an atom-centered AO basis. `spin_channel` selects the representation: set (0=alpha, 1=beta) gives spin orbitals with occupations in [0,1]; unset gives spin-summed spatial orbitals with occupations in…",
    )

MolecularOrbitals._m_definition.cls = MolecularOrbitals


class Permittivity(PhysicalProperty):
    """Response of the material to polarize in the presence of an electric field. Alternative names: `DielectricFunction`."""

    __slots__ = ()
    type: str
    value: list[Any]
    frequencies: Frequency
    q_mesh: KMesh_
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.permittivity.Permittivity",
        {"type": Q("type", "enum", values=('dynamic', 'static'), description="Type of permittivity which allows to identify if the permittivity depends on the frequency or not."),
        "value": Q("value", "other", shape=('*',), description="Value of the permittivity tensor. If the value does not depend on the scattering vector `q`, then we can extract the optical absorption spectrum from the imaginary part of the permittivity tensor (this is also called macroscopic…")},
        {"frequencies": S("frequencies", "nomad_simulations.schema_packages.variables.Frequency", False),
        "q_mesh": S("q_mesh", "nomad_simulations.schema_packages.variables.KMesh", False)},
        "Response of the material to polarize in the presence of an electric field. Alternative names: `DielectricFunction`.",
    )

Permittivity._m_definition.cls = Permittivity


class SpectralProfile(PhysicalProperty):
    """A base section used to define the spectral profile."""

    __slots__ = ()
    value: list[float]
    energies: Energy2
    frequencies: Energy2
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.spectral_profile.SpectralProfile",
        {"value": Q("value", "float", shape=('*',), description="The value of the intensities of a spectral profile. Must be positive.")},
        {"energies": S("energies", "nomad_simulations.schema_packages.variables.Energy2", False),
        "frequencies": S("frequencies", "nomad_simulations.schema_packages.variables.Energy2", False)},
        "A base section used to define the spectral profile.",
    )

SpectralProfile._m_definition.cls = SpectralProfile


class AbsorptionSpectrum(SpectralProfile):
    """NOMAD section ``nomad_simulations.schema_packages.properties.spectral_profile.AbsorptionSpectrum``."""

    __slots__ = ()
    axis: str
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.spectral_profile.AbsorptionSpectrum",
        {"axis": Q("axis", "enum", values=('xx', 'yy', 'zz'), description="Axis of the absorption spectrum. This is related with the polarization direction, and can be seen as the principal term in the tensor `Permittivity.value` (see permittivity.py module).")},
        {},
        "",
    )

AbsorptionSpectrum._m_definition.cls = AbsorptionSpectrum


class DOSProfile(SpectralProfile):
    """A base section used to define the `value` of the `ElectronicDensityOfState` property. This is useful when containing contributions for `projected_dos` with the correct unit."""

    __slots__ = ()
    value: Quantity
    energies: Energy2
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.spectral_profile.DOSProfile",
        {"value": Q("value", "float", unit="1 / joule", shape=('*',), description="The value of the electronic DOS. Must be positive.")},
        {"energies": S("energies", "nomad_simulations.schema_packages.variables.Energy2", False)},
        "A base section used to define the `value` of the `ElectronicDensityOfState` property. This is useful when containing contributions for `projected_dos` with the correct unit.",
    )

DOSProfile._m_definition.cls = DOSProfile


class ElectronicDensityOfStates(DOSProfile):
    """Number of electronic states accessible for the charges per energy and per volume."""

    __slots__ = ()
    energies_origin: Quantity
    normalization_factor: float
    spin_channel: int
    energies: Energy2
    projected_dos: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.spectral_profile.ElectronicDensityOfStates",
        {"energies_origin": Q("energies_origin", "float", unit="joule", description="Energy level denoting the origin along the energy axis, used for comparison and visualization. This value is fully derived during normalization from the sibling `ElectronicEigenvalues.highest_occupied` (when a resolvable reference is…"),
        "normalization_factor": Q("normalization_factor", "float", description="Normalization factor for electronic DOS to get a cell-independent intensive DOS. The cell-independent intensive DOS is as the integral from the lowest (most negative) energy to the Fermi level for a neutrally charged system (i.e., the…"),
        "spin_channel": Q("spin_channel", "int", description="Spin channel of the corresponding electronic DOS. It can take values of 0 or 1.")},
        {"energies": S("energies", "nomad_simulations.schema_packages.variables.Energy2", False),
        "projected_dos": S("projected_dos", "nomad_simulations.schema_packages.properties.spectral_profile.DOSProfile", True)},
        "Number of electronic states accessible for the charges per energy and per volume.",
    )

ElectronicDensityOfStates._m_definition.cls = ElectronicDensityOfStates


class XASSpectrum(AbsorptionSpectrum):
    """X-ray Absorption Spectrum (XAS)."""

    __slots__ = ()
    exafs_spectrum: AbsorptionSpectrum
    xanes_spectrum: AbsorptionSpectrum
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.spectral_profile.XASSpectrum",
        {},
        {"exafs_spectrum": S("exafs_spectrum", "nomad_simulations.schema_packages.properties.spectral_profile.AbsorptionSpectrum", False),
        "xanes_spectrum": S("xanes_spectrum", "nomad_simulations.schema_packages.properties.spectral_profile.AbsorptionSpectrum", False)},
        "X-ray Absorption Spectrum (XAS).",
    )

XASSpectrum._m_definition.cls = XASSpectrum


class RadiusOfGyration(PhysicalProperty):
    """Radius of gyration (Rg)."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.structure.RadiusOfGyration",
        {"value": Q("value", "float", unit="meter", description="Value of Rg.")},
        {},
        "Radius of gyration (Rg).",
    )

RadiusOfGyration._m_definition.cls = RadiusOfGyration


class ChemicalPotential(BaseEnergy):
    """Free energy cost of adding or extracting a particle from a thermodynamic system. At finite temperature, the chemical potential determines the equilibrium condition for particle exchange between different phases or subsystems. It can be…"""

    __slots__ = ()
    particle_number: float
    temperature: Quantity
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.ChemicalPotential",
        {"particle_number": Q("particle_number", "float", description="Number of particles (or particle density) for which the chemical potential applies. Can represent electron number, atom number, or other relevant particle count."),
        "temperature": Q("temperature", "float", unit="kelvin", description="Temperature at which the chemical potential is calculated. Essential for finite-temperature calculations."),
        "type": Q("type", "str", description="Type of chemical potential calculation. Examples: 'electronic', 'atomic', 'ionic', 'molecular'. Helps identify what kind of particles this applies to.")},
        {},
        "Free energy cost of adding or extracting a particle from a thermodynamic system. At finite temperature, the chemical potential determines the equilibrium condition for particle exchange between different phases or subsystems. It can be…",
    )

ChemicalPotential._m_definition.cls = ChemicalPotential


class Enthalpy(BaseEnergy):
    """The total heat content of a system, defined as 'InternalEnergy' + 'Pressure' * 'Volume'."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Enthalpy",
        {},
        {},
        "The total heat content of a system, defined as 'InternalEnergy' + 'Pressure' * 'Volume'.",
    )

Enthalpy._m_definition.cls = Enthalpy


class Entropy(PhysicalProperty):
    """A measure of the disorder or randomness in a system. From a thermodynamic perspective, `Entropy` is a measure of the system's energy dispersal at a specific temperature, and can be interpreted as the unavailability of a system's thermal…"""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Entropy",
        {"value": Q("value", "float", unit="joule / kelvin")},
        {},
        "A measure of the disorder or randomness in a system. From a thermodynamic perspective, `Entropy` is a measure of the system's energy dispersal at a specific temperature, and can be interpreted as the unavailability of a system's thermal…",
    )

Entropy._m_definition.cls = Entropy


class GibbsFreeEnergy(BaseEnergy):
    """The energy available to do work in a system at constant temperature and pressure, given by `Enthalpy` - `Temperature` * `Entropy`."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.GibbsFreeEnergy",
        {},
        {},
        "The energy available to do work in a system at constant temperature and pressure, given by `Enthalpy` - `Temperature` * `Entropy`.",
    )

GibbsFreeEnergy._m_definition.cls = GibbsFreeEnergy


class Heat(BaseEnergy):
    """The transfer of thermal energy **into** a system."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Heat",
        {},
        {},
        "The transfer of thermal energy **into** a system.",
    )

Heat._m_definition.cls = Heat


class HeatCapacity(PhysicalProperty):
    """Amount of heat to be supplied to a material to produce a unit change in its temperature."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.HeatCapacity",
        {"value": Q("value", "float", unit="joule / kelvin")},
        {},
        "Amount of heat to be supplied to a material to produce a unit change in its temperature.",
    )

HeatCapacity._m_definition.cls = HeatCapacity


class HelmholtzFreeEnergy(BaseEnergy):
    """The energy available to do work in a system at constant volume and temperature, given by `InternalEnergy` - `Temperature` * `Entropy`."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.HelmholtzFreeEnergy",
        {},
        {},
        "The energy available to do work in a system at constant volume and temperature, given by `InternalEnergy` - `Temperature` * `Entropy`.",
    )

HelmholtzFreeEnergy._m_definition.cls = HelmholtzFreeEnergy


class Hessian(PhysicalProperty):
    """A square matrix of second-order partial derivatives of a potential energy function, describing the local curvature of the energy surface."""

    __slots__ = ()
    eigenvalues: Quantity
    n_hessian_dim: int
    n_negative_eigenvalues: int
    stationary_point_type: str
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Hessian",
        {"eigenvalues": Q("eigenvalues", "float", unit="joule / meter ** 2", shape=('*',), description="Eigenvalues of the Hessian. Sorted during normalization with positive values descending, followed by zeros, then negative values ascending (most negative first). Very low-magnitude modes in solid-state phonon calculations (e.g., <100…"),
        "n_hessian_dim": Q("n_hessian_dim", "int", description="Matrix dimension (number of degrees of freedom) of the square Hessian in the coordinate basis used by the parser. For Cartesian atomic Hessians this is typically 3 * N_atoms; constrained/filtered coordinates should use the remaining…"),
        "n_negative_eigenvalues": Q("n_negative_eigenvalues", "int", description="Number of negative Hessian eigenvalues (imaginary vibrational frequencies). A value of 0 indicates a local minimum, 1 a first-order saddle point, and >1 a higher-order saddle point. Leave unset if the Hessian was evaluated away from a…"),
        "stationary_point_type": Q("stationary_point_type", "enum", values=('maximum', 'minimum', 'non_stationary', 'saddle_point', 'unavailable'), description="Stationary-point classification (requires zero gradient) based on Hessian eigenvalue signs. Use 'saddle_point' for any stationary point with one or more negative eigenvalues (a transition state corresponds to exactly one). Use 'maximum'…"),
        "value": Q("value", "float", unit="joule / meter ** 2", shape=('n_hessian_dim', 'n_hessian_dim'))},
        {},
        "A square matrix of second-order partial derivatives of a potential energy function, describing the local curvature of the energy surface.",
    )

Hessian._m_definition.cls = Hessian


class InternalEnergy(BaseEnergy):
    """The total energy contained within a system, encompassing both kinetic and potential energies of the particles. The change in `InternalEnergy` for some thermodynamic process may be expressed as the `Heat` minus the `Work`."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.InternalEnergy",
        {},
        {},
        "The total energy contained within a system, encompassing both kinetic and potential energies of the particles. The change in `InternalEnergy` for some thermodynamic process may be expressed as the `Heat` minus the `Work`.",
    )

InternalEnergy._m_definition.cls = InternalEnergy


class MassDensity(PhysicalProperty):
    """Mass per unit volume of a material."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.MassDensity",
        {"value": Q("value", "float", unit="kilogram / meter ** 3")},
        {},
        "Mass per unit volume of a material.",
    )

MassDensity._m_definition.cls = MassDensity


class Pressure(PhysicalProperty):
    """The force exerted per unit area by gas particles as they collide with the walls of their container."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Pressure",
        {"value": Q("value", "float", unit="pascal")},
        {},
        "The force exerted per unit area by gas particles as they collide with the walls of their container.",
    )

Pressure._m_definition.cls = Pressure


class Temperature(PhysicalProperty):
    """a measure of the average kinetic energy of the particles in a system."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Temperature",
        {"value": Q("value", "float", unit="kelvin")},
        {},
        "a measure of the average kinetic energy of the particles in a system.",
    )

Temperature._m_definition.cls = Temperature


class VirialTensor(BaseEnergy):
    """A measure of the distribution of internal forces and the overall stress within a system of particles. Mathematically, the virial tensor is defined as minus the sum of the dot product between the position and force vectors for each…"""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.VirialTensor",
        {},
        {},
        "A measure of the distribution of internal forces and the overall stress within a system of particles. Mathematically, the virial tensor is defined as minus the sum of the dot product between the position and force vectors for each…",
    )

VirialTensor._m_definition.cls = VirialTensor


class Volume(PhysicalProperty):
    """the amount of three-dimensional space that a substance or material occupies."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Volume",
        {"value": Q("value", "float", unit="meter ** 3")},
        {},
        "the amount of three-dimensional space that a substance or material occupies.",
    )

Volume._m_definition.cls = Volume


class Work(BaseEnergy):
    """The energy transferred to a system by means of force applied over a distance."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.properties.thermodynamics.Work",
        {},
        {},
        "The energy transferred to a system by means of force applied over a distance.",
    )

Work._m_definition.cls = Work


class Variables(_data.ArchiveSection):
    """Variables over which the physical property varies, and they are defined as grid points, i.e., discretized values by `n_points` and `points`. These are used to calculate the `shape` of the physical property."""

    __slots__ = ()
    n_points: int
    name: str
    points: float
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.Variables",
        {"n_points": Q("n_points", "int", description="Number of points in which the variable is discretized."),
        "name": Q("name", "str", description="Name of the variable."),
        "points": Q("points", "float", description="Points in which the variable is discretized. It might be overwritten with specific units.")},
        {},
        "Variables over which the physical property varies, and they are defined as grid points, i.e., discretized values by `n_points` and `points`. These are used to calculate the `shape` of the physical property.",
    )

Variables._m_definition.cls = Variables


class Energy2(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.Energy2``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.Energy2",
        {"points": Q("points", "float", unit="joule", shape=('n_points',), description="Points in which the energy is discretized.")},
        {},
        "",
    )

Energy2._m_definition.cls = Energy2


class Frequency(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.Frequency``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.Frequency",
        {"points": Q("points", "float", unit="joule", shape=('n_points',), description="Points in which the frequency is discretized, in joules.")},
        {},
        "",
    )

Frequency._m_definition.cls = Frequency


class ImaginaryTime(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.ImaginaryTime``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.ImaginaryTime",
        {"points": Q("points", "other", unit="second", shape=('n_points',), description="Points in which the imaginary time is discretized, in seconds.")},
        {},
        "",
    )

ImaginaryTime._m_definition.cls = ImaginaryTime


class KLinePath_(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.KLinePath``."""

    __slots__ = ()
    points: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.KLinePath",
        {"points": Q("points", "reference", description="Reference to the `KLinePath.points` in which the physical property is calculated. These are 3D arrays stored in fractional coordinates.")},
        {},
        "",
    )

KLinePath_._m_definition.cls = KLinePath_


class KMesh_(Variables):
    """K-point mesh over which the physical property is calculated. This is used to define `ElectronicEigenvalues(PhysicalProperty)` and other k-space properties. The `points` are obtained from a reference to the `NumericalSettings` section,…"""

    __slots__ = ()
    points: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.KMesh",
        {"points": Q("points", "reference", description="Reference to the `KMesh.points` over which the physical property is calculated. These are 3D arrays stored in fractional coordinates.")},
        {},
        "K-point mesh over which the physical property is calculated. This is used to define `ElectronicEigenvalues(PhysicalProperty)` and other k-space properties. The `points` are obtained from a reference to the `NumericalSettings` section,…",
    )

KMesh_._m_definition.cls = KMesh_


class MatsubaraFrequency(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.MatsubaraFrequency``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.MatsubaraFrequency",
        {"points": Q("points", "other", unit="joule", shape=('n_points',), description="Points in which the imaginary or Matsubara frequency is discretized, in joules.")},
        {},
        "",
    )

MatsubaraFrequency._m_definition.cls = MatsubaraFrequency


class Temperature_(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.Temperature``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.Temperature",
        {"points": Q("points", "float", unit="kelvin", shape=('n_points',), description="Points in which the temperature is discretized.")},
        {},
        "",
    )

Temperature_._m_definition.cls = Temperature_


class Time(Variables):
    """NOMAD section ``nomad_simulations.schema_packages.variables.Time``."""

    __slots__ = ()
    points: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.Time",
        {"points": Q("points", "float", unit="second", shape=('n_points',), description="Points in which the time is discretized, in seconds.")},
        {},
        "",
    )

Time._m_definition.cls = Time


class WignerSeitz(Variables):
    """Wigner-Seitz points in which the real space is discretized. This variable is used to define `HoppingMatrix(PhysicalProperty)` and other inter-cell properties. See, e.g., https://en.wikipedia.org/wiki/Wigner–Seitz_cell."""

    __slots__ = ()
    points: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.variables.WignerSeitz",
        {"points": Q("points", "float", shape=('n_points', 3), description="Wigner-Seitz points with respect to the origin cell, (0, 0, 0). These are 3D arrays stored in fractional coordinates.")},
        {},
        "Wigner-Seitz points in which the real space is discretized. This variable is used to define `HoppingMatrix(PhysicalProperty)` and other inter-cell properties. See, e.g., https://en.wikipedia.org/wiki/Wigner–Seitz_cell.",
    )

WignerSeitz._m_definition.cls = WignerSeitz


class SimulationWorkflowModel(_data.ArchiveSection):
    """Base class for simulation workflow model sub-section definition."""

    __slots__ = ()
    initial_method: ArchiveReference
    initial_system: ArchiveReference
    convergence_targets: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationWorkflowModel",
        {"initial_method": Q("initial_method", "reference", description="Reference to the input model_method."),
        "initial_system": Q("initial_system", "reference", description="Reference to the input model_system.")},
        {"convergence_targets": S("convergence_targets", "nomad_simulations.schema_packages.workflow.general.WorkflowConvergenceTarget", True)},
        "Base class for simulation workflow model sub-section definition.",
    )

SimulationWorkflowModel._m_definition.cls = SimulationWorkflowModel


class SimulationWorkflowMethod(SimulationWorkflowModel):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.general.SimulationWorkflowMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationWorkflowMethod",
        {},
        {},
        "",
    )

SimulationWorkflowMethod._m_definition.cls = SimulationWorkflowMethod


class BeyondDFTMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTMethod",
        {},
        {},
        "",
    )

BeyondDFTMethod._m_definition.cls = BeyondDFTMethod


class WorkflowTime(_data.ArchiveSection):
    """Contains time-related quantities."""

    __slots__ = ()
    cpu1_end: Quantity
    cpu1_start: Quantity
    datetime_end: datetime
    wall_end: Quantity
    wall_start: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.WorkflowTime",
        {"cpu1_end": Q("cpu1_end", "float", unit="second", description="The end time of the workflow on the (first) CPU 1."),
        "cpu1_start": Q("cpu1_start", "float", unit="second", description="The starting time of the workflow on the (first) CPU 1."),
        "datetime_end": Q("datetime_end", "datetime", description="The date and time when the workflow ended."),
        "wall_end": Q("wall_end", "float", unit="second", description="The internal wall-clock time from the end of the workflow."),
        "wall_start": Q("wall_start", "float", unit="second", description="The internal wall-clock time from the starting of the workflow.")},
        {},
        "Contains time-related quantities.",
    )

WorkflowTime._m_definition.cls = WorkflowTime


class SimulationWorkflowResults(WorkflowTime):
    """Base class for simulation workflow results sub-section definition."""

    __slots__ = ()
    finished_normally: bool
    is_converged: bool
    convergence: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationWorkflowResults",
        {"finished_normally": Q("finished_normally", "bool", description="Indicates if calculation terminated normally."),
        "is_converged": Q("is_converged", "bool", description="Represents if the convergence targets have been reached (True) or not (False).")},
        {"convergence": S("convergence", "nomad_simulations.schema_packages.workflow.general.WorkflowConvergenceResults", True)},
        "Base class for simulation workflow results sub-section definition.",
    )

SimulationWorkflowResults._m_definition.cls = SimulationWorkflowResults


class BeyondDFTResults(SimulationWorkflowResults):
    """Contains reference to DFT outputs."""

    __slots__ = ()
    dft: ElectronicStructureResults
    ext: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTResults",
        {},
        {"dft": S("dft", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", False),
        "ext": S("ext", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", True)},
        "Contains reference to DFT outputs.",
    )

BeyondDFTResults._m_definition.cls = BeyondDFTResults


class SimulationTask(_workflow.Task):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.general.SimulationTask``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationTask",
        {},
        {},
        "",
    )

SimulationTask._m_definition.cls = SimulationTask


class SimulationWorkflow(_workflow.Workflow, SimulationTask):
    """Base class for simulation workflows. It contains sub-sections model and results which are included in inputs and outputs, respectively."""

    __slots__ = ()
    method: SimulationWorkflowMethod
    results: SimulationWorkflowResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.general.SimulationWorkflowMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.general.SimulationWorkflowResults", False)},
        "Base class for simulation workflows. It contains sub-sections model and results which are included in inputs and outputs, respectively.",
    )

SimulationWorkflow._m_definition.cls = SimulationWorkflow


class SerialWorkflow(SimulationWorkflow):
    """Base class for workflows where tasks are executed sequentially."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SerialWorkflow",
        {},
        {},
        "Base class for workflows where tasks are executed sequentially.",
    )

SerialWorkflow._m_definition.cls = SerialWorkflow


class BeyondDFTWorkflow(SerialWorkflow):
    """Definitions for workflows based on DFT."""

    __slots__ = ()
    method: BeyondDFTMethod
    results: BeyondDFTResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.beyond_dft.BeyondDFTResults", False)},
        "Definitions for workflows based on DFT.",
    )

BeyondDFTWorkflow._m_definition.cls = BeyondDFTWorkflow


class BeyondHFMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFMethod",
        {},
        {},
        "",
    )

BeyondHFMethod._m_definition.cls = BeyondHFMethod


class BeyondHFResults(SimulationWorkflowResults):
    """Contains references to HF outputs (baseline) and extended post-HF results."""

    __slots__ = ()
    ext: SectionList
    hf: ElectronicStructureResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFResults",
        {},
        {"ext": S("ext", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", True),
        "hf": S("hf", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", False)},
        "Contains references to HF outputs (baseline) and extended post-HF results.",
    )

BeyondHFResults._m_definition.cls = BeyondHFResults


class BeyondHFWorkflow(SerialWorkflow):
    """Base workflow for post-HF methods (e.g., HF → CC, HF → CI)."""

    __slots__ = ()
    method: BeyondHFMethod
    results: BeyondHFResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.beyond_hf.BeyondHFResults", False)},
        "Base workflow for post-HF methods (e.g., HF → CC, HF → CI).",
    )

BeyondHFWorkflow._m_definition.cls = BeyondHFWorkflow


class HFCIMethod(BeyondHFMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIMethod",
        {},
        {},
        "",
    )

HFCIMethod._m_definition.cls = HFCIMethod


class HFCIResults(BeyondHFResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIResults",
        {},
        {},
        "",
    )

HFCIResults._m_definition.cls = HFCIResults


class HFCIWorkflow(BeyondHFWorkflow):
    """Definitions for Configuration-Interaction calculations based on HF (HF → CI)."""

    __slots__ = ()
    method: HFCIMethod
    results: HFCIResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.configuration_interaction.HFCIResults", False)},
        "Definitions for Configuration-Interaction calculations based on HF (HF → CI).",
    )

HFCIWorkflow._m_definition.cls = HFCIWorkflow


class LocalCCWorkflow(SerialWorkflow):
    """Common workflow for local coupled-cluster correlation treatments. The conceptual steps are reference calculation, orbital localization or local-space construction, and local coupled cluster. The reference calculation supplies orbitals;…"""

    __slots__ = ()
    method: LocalCCWorkflowMethod
    results: LocalCCWorkflowResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowResults", False)},
        "Common workflow for local coupled-cluster correlation treatments. The conceptual steps are reference calculation, orbital localization or local-space construction, and local coupled cluster. The reference calculation supplies orbitals;…",
    )

LocalCCWorkflow._m_definition.cls = LocalCCWorkflow


class DFTLocalCCWorkflow(LocalCCWorkflow):
    """Definitions for local coupled-cluster calculations using a DFT/Kohn-Sham reference (DFT reference -> orbital localization -> local CC)."""

    __slots__ = ()
    method: DFTLocalCCMethod
    results: DFTLocalCCResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCResults", False)},
        "Definitions for local coupled-cluster calculations using a DFT/Kohn-Sham reference (DFT reference -> orbital localization -> local CC).",
    )

DFTLocalCCWorkflow._m_definition.cls = DFTLocalCCWorkflow


class LocalCCWorkflowMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowMethod``."""

    __slots__ = ()
    orbital_localization: OrbitalLocalization
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowMethod",
        {},
        {"orbital_localization": S("orbital_localization", "nomad_simulations.schema_packages.model_method.OrbitalLocalization", False)},
        "",
    )

LocalCCWorkflowMethod._m_definition.cls = LocalCCWorkflowMethod


class DFTLocalCCMethod(LocalCCWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCMethod",
        {},
        {},
        "",
    )

DFTLocalCCMethod._m_definition.cls = DFTLocalCCMethod


class LocalCCWorkflowResults(SimulationWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.LocalCCWorkflow.LocalCCWorkflowResults",
        {},
        {},
        "",
    )

LocalCCWorkflowResults._m_definition.cls = LocalCCWorkflowResults


class DFTLocalCCResults(LocalCCWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCResults``."""

    __slots__ = ()
    dft: ElectronicStructureResults
    ext: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.DFTLocalCCWorkflow.DFTLocalCCResults",
        {},
        {"dft": S("dft", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", False),
        "ext": S("ext", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", True)},
        "",
    )

DFTLocalCCResults._m_definition.cls = DFTLocalCCResults


class HFCCMethod(BeyondHFMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCMethod",
        {},
        {},
        "",
    )

HFCCMethod._m_definition.cls = HFCCMethod


class HFCCResults(BeyondHFResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCResults",
        {},
        {},
        "",
    )

HFCCResults._m_definition.cls = HFCCResults


class HFCCWorkflow(BeyondHFWorkflow):
    """Definitions for Coupled-Cluster calculations based on HF (HF → CC)."""

    __slots__ = ()
    method: HFCCMethod
    results: HFCCResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.coupled_cluster.HFCCResults", False)},
        "Definitions for Coupled-Cluster calculations based on HF (HF → CC).",
    )

HFCCWorkflow._m_definition.cls = HFCCWorkflow


class HFLocalCCWorkflow(LocalCCWorkflow):
    """Definitions for local coupled-cluster calculations based on HF (HF -> orbital localization -> local CC)."""

    __slots__ = ()
    method: HFLocalCCMethod
    results: HFLocalCCResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCResults", False)},
        "Definitions for local coupled-cluster calculations based on HF (HF -> orbital localization -> local CC).",
    )

HFLocalCCWorkflow._m_definition.cls = HFLocalCCWorkflow


class HFLocalCCMethod(LocalCCWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCMethod",
        {},
        {},
        "",
    )

HFLocalCCMethod._m_definition.cls = HFLocalCCMethod


class HFLocalCCResults(LocalCCWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCResults``."""

    __slots__ = ()
    ext: SectionList
    hf: ElectronicStructureResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.coupled_cluster.HFLocalCCWorkflow.HFLocalCCResults",
        {},
        {"ext": S("ext", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", True),
        "hf": S("hf", "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults", False)},
        "",
    )

HFLocalCCResults._m_definition.cls = HFLocalCCResults


class DFTTBDMFTMethod(BeyondDFTMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTMethod",
        {},
        {},
        "",
    )

DFTTBDMFTMethod._m_definition.cls = DFTTBDMFTMethod


class DFTTBDMFTResults(BeyondDFTResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTResults",
        {},
        {},
        "",
    )

DFTTBDMFTResults._m_definition.cls = DFTTBDMFTResults


class DFTTBDMFTWorkflow(BeyondDFTWorkflow):
    """Definitions for DMFT worklow based on DFT and TB."""

    __slots__ = ()
    method: DFTTBDMFTMethod
    results: DFTTBDMFTResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.dmft.DFTTBDMFTResults", False)},
        "Definitions for DMFT worklow based on DFT and TB.",
    )

DFTTBDMFTWorkflow._m_definition.cls = DFTTBDMFTWorkflow


class Elastic(SimulationWorkflow):
    """Definitions for an elastic workflow."""

    __slots__ = ()
    method: ElasticMethod
    results: ElasticResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.elastic.Elastic",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.elastic.ElasticMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.elastic.ElasticResults", False)},
        "Definitions for an elastic workflow.",
    )

Elastic._m_definition.cls = Elastic


class ElasticMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.elastic.ElasticMethod``."""

    __slots__ = ()
    calculation_method: str
    elastic_constants_order: int
    fitting_error_maximum: float
    program: ArchiveReference
    strain_maximum: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.elastic.ElasticMethod",
        {"calculation_method": Q("calculation_method", "str", description="Method used to calculate elastic constants, can either be energy or stress."),
        "elastic_constants_order": Q("elastic_constants_order", "int", description="Order of the calculated elastic constants."),
        "fitting_error_maximum": Q("fitting_error_maximum", "float", description="Maximum error in polynomial fit."),
        "program": Q("program", "reference", description="Program used to calculate the energies."),
        "strain_maximum": Q("strain_maximum", "float", description="Maximum strain applied to crystal.")},
        {},
        "",
    )

ElasticMethod._m_definition.cls = ElasticMethod


class SerialWorkflowResults(SimulationWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.general.SerialWorkflowResults``."""

    __slots__ = ()
    free_energy_calculations: SectionList
    pressures: SectionList
    radii_of_gyration: SectionList
    temperatures: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SerialWorkflowResults",
        {},
        {"free_energy_calculations": S("free_energy_calculations", "nomad_simulations.schema_packages.workflow.trajectory.FreeEnergyCalculations", True),
        "pressures": S("pressures", "nomad_simulations.schema_packages.workflow.trajectory.Pressures", True),
        "radii_of_gyration": S("radii_of_gyration", "nomad_simulations.schema_packages.workflow.trajectory.RadiiOfGyration", True),
        "temperatures": S("temperatures", "nomad_simulations.schema_packages.workflow.trajectory.Temperatures", True)},
        "",
    )

SerialWorkflowResults._m_definition.cls = SerialWorkflowResults


class ThermodynamicsResults(SerialWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsResults",
        {},
        {},
        "",
    )

ThermodynamicsResults._m_definition.cls = ThermodynamicsResults


class ElasticResults(ThermodynamicsResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.elastic.ElasticResults``."""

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
        "nomad_simulations.schema_packages.workflow.elastic.ElasticResults",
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
        {"strain_diagrams": S("strain_diagrams", "nomad_simulations.schema_packages.workflow.elastic.StrainDiagrams", True)},
        "",
    )

ElasticResults._m_definition.cls = ElasticResults


class StrainDiagrams(_data.ArchiveSection):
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
        "nomad_simulations.schema_packages.workflow.elastic.StrainDiagrams",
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


class EOSFit(_data.ArchiveSection):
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
        "nomad_simulations.schema_packages.workflow.equation_of_state.EOSFit",
        {"bulk_modulus": Q("bulk_modulus", "float", unit="pascal", description="Calculated value of the bulk modulus by fitting the volume-energy data."),
        "bulk_modulus_derivative": Q("bulk_modulus_derivative", "float", description="Calculated value of the pressure derivative of the bulk modulus."),
        "equilibrium_energy": Q("equilibrium_energy", "float", unit="joule", description="Calculated value of the equilibrium energy by fitting the volume-energy data."),
        "equilibrium_volume": Q("equilibrium_volume", "float", unit="meter ** 3", description="Calculated value of the equilibrium volume by fitting the volume-energy data."),
        "fitted_energies": Q("fitted_energies", "float", unit="joule", shape=('*',), description="Array of the fitted energies corresponding to each volume."),
        "function_name": Q("function_name", "enum", values=('birch_euler', 'birch_murnaghan', 'murnaghan', 'pourier_tarantola', 'vinet'), description="Specifies the function used to perform the fitting of the volume-energy data. Value can be one of birch_euler, birch_lagrange, birch_murnaghan, mie_gruneisen, murnaghan, pack_evans_james, poirier_tarantola, tait, vinet."),
        "rms_error": Q("rms_error", "float", description="Root-mean squared value of the error in the fitting.")},
        {},
        "Section containing results of an equation of state fit.",
    )

EOSFit._m_definition.cls = EOSFit


class ParallelWorkflow(SimulationWorkflow):
    """Base class for workflows where tasks are executed concurrently."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.ParallelWorkflow",
        {},
        {},
        "Base class for workflows where tasks are executed concurrently.",
    )

ParallelWorkflow._m_definition.cls = ParallelWorkflow


class EquationOfState(ParallelWorkflow):
    """Definitions for equation of state workflow."""

    __slots__ = ()
    method: EquationOfStateMethod
    results: EquationOfStateResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfState",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateResults", False)},
        "Definitions for equation of state workflow.",
    )

EquationOfState._m_definition.cls = EquationOfState


class EquationOfStateMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateMethod``."""

    __slots__ = ()
    program: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateMethod",
        {"program": Q("program", "reference", description="Program used to calculate the energies.")},
        {},
        "",
    )

EquationOfStateMethod._m_definition.cls = EquationOfStateMethod


class EquationOfStateResults(SimulationWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateResults``."""

    __slots__ = ()
    energies: Quantity
    n_points: int
    volumes: Quantity
    eos_fit: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.equation_of_state.EquationOfStateResults",
        {"energies": Q("energies", "float", unit="joule", shape=('n_points',), description="Array of energies corresponding to each volume."),
        "n_points": Q("n_points", "int", description="Number of volume-energy pairs in data."),
        "volumes": Q("volumes", "float", unit="meter ** 3", shape=('n_points',), description="Array of volumes per atom for which the energies are evaluated.")},
        {"eos_fit": S("eos_fit", "nomad_simulations.schema_packages.workflow.equation_of_state.EOSFit", True)},
        "",
    )

EquationOfStateResults._m_definition.cls = EquationOfStateResults


class WorkflowConvergenceTarget(_data.ArchiveSection):
    """Base section for defining convergence targets. It handles all convergence checking logic based on `threshold_type`."""

    __slots__ = ()
    threshold: float
    threshold_type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.WorkflowConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…"),
        "threshold_type": Q("threshold_type", "enum", values=('absolute', 'maximum', 'relative', 'rms'), description="Specifies the mathematical method used to evaluate convergence between successive iterations. Supported methods include:")},
        {},
        "Base section for defining convergence targets. It handles all convergence checking logic based on `threshold_type`.",
    )

WorkflowConvergenceTarget._m_definition.cls = WorkflowConvergenceTarget


class DensityConvergenceTarget(WorkflowConvergenceTarget):
    """Convergence target for the SCF electron-density residual. Codes report this residual in incommensurable ways, so `type` selects which `scf_steps` field is read; its expected unit is read off that field. The norm rides on…"""

    __slots__ = ()
    threshold: float
    type: str
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.DensityConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…"),
        "type": Q("type", "enum", values=('charge_abs', 'charge_density_rms', 'charge_relative', 'density_matrix_max', 'density_matrix_rms'), description="Which density-convergence residual this target tracks. Selects the `scf_steps.delta_<type>` quantity read for the check (and thereby its expected unit).")},
        {},
        "Convergence target for the SCF electron-density residual. Codes report this residual in incommensurable ways, so `type` selects which `scf_steps` field is read; its expected unit is read off that field. The norm rides on…",
    )

DensityConvergenceTarget._m_definition.cls = DensityConvergenceTarget


class ElectronicStructureResults(SimulationWorkflowResults):
    """Contains definitions for results of an electronic structure simulation."""

    __slots__ = ()
    dos: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.ElectronicStructureResults",
        {"dos": Q("dos", "reference", description="Reference to the electronic density of states output.")},
        {},
        "Contains definitions for results of an electronic structure simulation.",
    )

ElectronicStructureResults._m_definition.cls = ElectronicStructureResults


class EnergyConvergenceTarget(WorkflowConvergenceTarget):
    """Convergence target for total energy differences."""

    __slots__ = ()
    threshold: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.EnergyConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…")},
        {},
        "Convergence target for total energy differences.",
    )

EnergyConvergenceTarget._m_definition.cls = EnergyConvergenceTarget


class ForceConvergenceTarget(WorkflowConvergenceTarget):
    """Convergence target for atomic forces. Note: Force convergence uses vector norms. If force data has shape [n_atoms, 3], the L2 norm is computed per atom before applying the threshold comparison."""

    __slots__ = ()
    threshold: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.ForceConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…")},
        {},
        "Convergence target for atomic forces. Note: Force convergence uses vector norms. If force data has shape [n_atoms, 3], the L2 norm is computed per atom before applying the threshold comparison.",
    )

ForceConvergenceTarget._m_definition.cls = ForceConvergenceTarget


class PotentialConvergenceTarget(WorkflowConvergenceTarget):
    """Convergence target for potential energy differences."""

    __slots__ = ()
    threshold: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.PotentialConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…")},
        {},
        "Convergence target for potential energy differences.",
    )

PotentialConvergenceTarget._m_definition.cls = PotentialConvergenceTarget


class SimulationTaskReference(_workflow.TaskReference, SimulationTask):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.general.SimulationTaskReference``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.SimulationTaskReference",
        {},
        {},
        "",
    )

SimulationTaskReference._m_definition.cls = SimulationTaskReference


class WavefunctionConvergenceTarget(WorkflowConvergenceTarget):
    """Convergence target for wavefunction coefficient differences."""

    __slots__ = ()
    threshold: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.WavefunctionConvergenceTarget",
        {"threshold": Q("threshold", "float", description="Convergence threshold. Must be non-negative. When threshold_type is 'relative', must be dimensionless. When threshold_type is 'absolute', 'maximum', or 'rms', must have physical units. Child classes override this to add convergence path…")},
        {},
        "Convergence target for wavefunction coefficient differences.",
    )

WavefunctionConvergenceTarget._m_definition.cls = WavefunctionConvergenceTarget


class WorkflowConvergenceResults(_data.ArchiveSection):
    """Results of workflow convergence checks. This class allows for flexible convergence result reporting, especially useful in nested workflow hierarchies where convergence results may need to be aggregated from multiple sources or represent…"""

    __slots__ = ()
    convergence_target_ref: ArchiveReference
    is_reached: bool
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.general.WorkflowConvergenceResults",
        {"convergence_target_ref": Q("convergence_target_ref", "reference", description="Reference to the workflow convergence target that this result corresponds to."),
        "is_reached": Q("is_reached", "bool", description="Indicates whether this convergence target was reached (True) or not (False).")},
        {},
        "Results of workflow convergence checks. This class allows for flexible convergence result reporting, especially useful in nested workflow hierarchies where convergence results may need to be aggregated from multiple sources or represent…",
    )

WorkflowConvergenceResults._m_definition.cls = WorkflowConvergenceResults


class GeometryOptimization(SerialWorkflow):
    """Definitions for geometry optimization workflow."""

    __slots__ = ()
    method: GeometryOptimizationMethod
    results: GeometryOptimizationResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimization",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationResults", False)},
        "Definitions for geometry optimization workflow.",
    )

GeometryOptimization._m_definition.cls = GeometryOptimization


class GeometryOptimizationModel(SimulationWorkflowMethod):
    """Workflow model describing a geometry optimization."""

    __slots__ = ()
    n_steps_maximum: int
    optimization_method: str
    optimization_type: str
    sampling_frequency: int
    single_point_convergence_targets: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationModel",
        {"n_steps_maximum": Q("n_steps_maximum", "int", description="Maximum number of optimization steps."),
        "optimization_method": Q("optimization_method", "str", description="The method used for geometry optimization. Some known possible values are: `\"steepest_descent\"`, `\"conjugate_gradient\"`, `\"low_memory_broyden_fletcher_goldfarb_shanno\"`."),
        "optimization_type": Q("optimization_type", "enum", values=('atomic', 'cell_shape', 'cell_volume', 'static'), description="The type of geometry optimization, which denotes what is being optimized."),
        "sampling_frequency": Q("sampling_frequency", "int", description="The number of optimization steps between saved outputs.")},
        {"single_point_convergence_targets": S("single_point_convergence_targets", "nomad_simulations.schema_packages.workflow.general.WorkflowConvergenceTarget", True)},
        "Workflow model describing a geometry optimization.",
    )

GeometryOptimizationModel._m_definition.cls = GeometryOptimizationModel


class GeometryOptimizationMethod(GeometryOptimizationModel):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationMethod",
        {},
        {},
        "",
    )

GeometryOptimizationMethod._m_definition.cls = GeometryOptimizationMethod


class GeometryOptimizationResults(SimulationWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationResults``."""

    __slots__ = ()
    energies: Quantity
    final_displacement_maximum: Quantity
    final_energy_difference: Quantity
    final_force_maximum: Quantity
    is_single_point_converged: bool
    n_steps: int
    steps: list[int]
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.geometry_optimization.GeometryOptimizationResults",
        {"energies": Q("energies", "float", unit="joule", shape=('n_steps',), description="List of energy_total values gathered from the single configuration calculations that are a part of the optimization trajectory."),
        "final_displacement_maximum": Q("final_displacement_maximum", "float", unit="meter", description="The maximum displacement in the last optimization step with respect to previous."),
        "final_energy_difference": Q("final_energy_difference", "float", unit="joule", description="The difference in the energy_total between the last two steps during optimization."),
        "final_force_maximum": Q("final_force_maximum", "float", unit="newton", description="The maximum net force in the last optimization step."),
        "is_single_point_converged": Q("is_single_point_converged", "bool", description="Aggregated SCF convergence status across all optimization steps."),
        "n_steps": Q("n_steps", "int", description="Number of saved optimization steps."),
        "steps": Q("steps", "int", shape=('n_steps',), description="The step index corresponding to each saved configuration.")},
        {},
        "",
    )

GeometryOptimizationResults._m_definition.cls = GeometryOptimizationResults


class DFTGWMethod(BeyondDFTMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.gw.DFTGWMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.gw.DFTGWMethod",
        {},
        {},
        "",
    )

DFTGWMethod._m_definition.cls = DFTGWMethod


class DFTGWResults(BeyondDFTResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.gw.DFTGWResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.gw.DFTGWResults",
        {},
        {},
        "",
    )

DFTGWResults._m_definition.cls = DFTGWResults


class DFTGWWorkflow(BeyondDFTWorkflow):
    """Definitions for GW calculations based on DFT."""

    __slots__ = ()
    method: DFTGWMethod
    results: DFTGWResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.gw.DFTGWWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.gw.DFTGWMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.gw.DFTGWResults", False)},
        "Definitions for GW calculations based on DFT.",
    )

DFTGWWorkflow._m_definition.cls = DFTGWWorkflow


class DMFTMaxEntWorkflow(BeyondDFTWorkflow):
    """Definitions for MaxEnt (Maximum Entropy) worklow based on DMFT."""

    __slots__ = ()
    method: DMTMaxEntMethod
    results: DMTMaxEntResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.max_ent.DMFTMaxEntWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntResults", False)},
        "Definitions for MaxEnt (Maximum Entropy) worklow based on DMFT.",
    )

DMFTMaxEntWorkflow._m_definition.cls = DMFTMaxEntWorkflow


class DMTMaxEntMethod(BeyondDFTMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntMethod",
        {},
        {},
        "",
    )

DMTMaxEntMethod._m_definition.cls = DMTMaxEntMethod


class DMTMaxEntResults(BeyondDFTResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.max_ent.DMTMaxEntResults",
        {},
        {},
        "",
    )

DMTMaxEntResults._m_definition.cls = DMTMaxEntResults


class MDSettings(NumericalSettings):
    """Abstract class for classifying numerical settings relevant for molecular dynamics runs."""

    __slots__ = ()
    frame_end: int
    frame_start: int
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.MDSettings",
        {"frame_end": Q("frame_end", "int", description="Trajectory frame number where the application of these settings end."),
        "frame_start": Q("frame_start", "int", description="Trajectory frame number where the application of these settings start.")},
        {},
        "Abstract class for classifying numerical settings relevant for molecular dynamics runs.",
    )

MDSettings._m_definition.cls = MDSettings


class BarostatParameters(MDSettings):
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
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.BarostatParameters",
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

BarostatParameters._m_definition.cls = BarostatParameters


class CorrelationFunction(PhysicalProperty):
    """Abstract base section for time correlation functions calculated from a trajectory. This is an abstract class not intended to be directly populated. Use concrete implementations instead."""

    __slots__ = ()
    direction: str
    n_times: int
    times: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.CorrelationFunction",
        {"direction": Q("direction", "enum", values=('x', 'xy', 'xyz', 'xz', 'y', 'yz', 'z'), description="Describes the direction in which the correlation function was calculated."),
        "n_times": Q("n_times", "int", description="Number of times windows for the calculation of the correlation function."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the correlation function.")},
        {},
        "Abstract base section for time correlation functions calculated from a trajectory. This is an abstract class not intended to be directly populated. Use concrete implementations instead.",
    )

CorrelationFunction._m_definition.cls = CorrelationFunction


class EnsembleProperty(PhysicalProperty):
    """Abstract base section for static observables calculated from a trajectory (i.e., from an ensemble average). This is an abstract class not intended to be directly populated. Use concrete implementations instead."""

    __slots__ = ()
    frame_end: int
    frame_start: int
    n_bins: int
    n_prune: int
    n_smooth: int
    n_variables: int
    variables_name: list[str]
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.EnsembleProperty",
        {"frame_end": Q("frame_end", "int", description="Trajectory frame number where the ensemble averaging ends."),
        "frame_start": Q("frame_start", "int", description="Trajectory frame number where the ensemble averaging starts."),
        "n_bins": Q("n_bins", "int", description="Number of bins."),
        "n_prune": Q("n_prune", "int", description="Frequency with which to select frames for calculation of the observable `values'."),
        "n_smooth": Q("n_smooth", "int", description="Number of bins over which the running average was computed for the observable `values'."),
        "n_variables": Q("n_variables", "int", description="Number of variables along which the property is determined."),
        "variables_name": Q("variables_name", "str", shape=('n_variables',), description="Name/description of the independent variables along which the observable is defined.")},
        {},
        "Abstract base section for static observables calculated from a trajectory (i.e., from an ensemble average). This is an abstract class not intended to be directly populated. Use concrete implementations instead.",
    )

EnsembleProperty._m_definition.cls = EnsembleProperty


class DiffusionConstant(EnsembleProperty):
    """Section containing information regarding the diffusion constants."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.DiffusionConstant",
        {"value": Q("value", "float", unit="meter ** 2 / second", description="Values of the diffusion constants.")},
        {},
        "Section containing information regarding the diffusion constants.",
    )

DiffusionConstant._m_definition.cls = DiffusionConstant


class FreeEnergyCalculationParameters(MDSettings):
    """Parameters for a free energy workflow run."""

    __slots__ = ()
    calc_type: str
    current_lambda_index: int
    current_lambdas: list[float]
    energy_derivative: Quantity
    energy_differences: Quantity
    n_frames: int
    n_states: int
    pv_energy: Quantity
    times: Quantity
    lambdas: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.FreeEnergyCalculationParameters",
        {"calc_type": Q("calc_type", "enum", values=('alchemical', 'umbrella_sampling'), description="Specifies the type of workflow. Allowed values are:"),
        "current_lambda_index": Q("current_lambda_index", "int", description="Index into each Lambdas.lambda_values for the current simulation step/state (only valid if all targets share an aligned λ grid)."),
        "current_lambdas": Q("current_lambdas", "float", shape=('*',), description="Scalar λ per Lambdas entry order."),
        "energy_derivative": Q("energy_derivative", "float", unit="kilojoule / avogadro_number", shape=('n_frames',), description="dH/dλ at the current lambda state for each time frame, as written by GROMACS to the XVG file."),
        "energy_differences": Q("energy_differences", "float", unit="kilojoule / avogadro_number", shape=('n_frames', 'n_states'), description="ΔH between the current lambda state and each other state for each time frame (n_states columns in the XVG file)."),
        "n_frames": Q("n_frames", "int", description="Number of time frames in the XVG free-energy output."),
        "n_states": Q("n_states", "int", description="Number of lambda states in the XVG free-energy differences."),
        "pv_energy": Q("pv_energy", "float", unit="kilojoule / avogadro_number", shape=('n_frames',), description="PV contribution to the free energy for each time frame."),
        "times": Q("times", "float", unit="picosecond", shape=('n_frames',), description="Simulation time for each frame in the XVG output.")},
        {"lambdas": S("lambdas", "nomad_simulations.schema_packages.workflow.molecular_dynamics.Lambdas", True)},
        "Parameters for a free energy workflow run.",
    )

FreeEnergyCalculationParameters._m_definition.cls = FreeEnergyCalculationParameters


class Lambdas(_data.ArchiveSection):
    """Parameters for one lambda dimension / interaction type."""

    __slots__ = ()
    endpoints_on: list[bool]
    interaction_type: str
    lambda_values: list[float]
    scheme: str
    softcore_alpha: float
    softcore_enabled: bool
    softcore_p: int
    softcore_sigma: float
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.Lambdas",
        {"endpoints_on": Q("endpoints_on", "bool", shape=(2,), description="Specifies whether the interaction is ‘on’ at the endpoints: [initial@λ=0, final@λ=1]."),
        "interaction_type": Q("interaction_type", "enum", values=('bonded', 'coulomb', 'mass', 'output', 'restraint', 'temperature', 'vdw'), description="The type of lambda interpolation"),
        "lambda_values": Q("lambda_values", "float", shape=('*',), description="Grid of λ values for this interaction (e.g., [0.0, 0.1, …, 1.0])."),
        "scheme": Q("scheme", "enum", values=('annihilate', 'decouple'), description="Alchemical scheme for this interaction, if applicable."),
        "softcore_alpha": Q("softcore_alpha", "float", description="Soft-core α parameter."),
        "softcore_enabled": Q("softcore_enabled", "bool", description="Soft-core on/off for nonbonded."),
        "softcore_p": Q("softcore_p", "int", description="Soft-core power p."),
        "softcore_sigma": Q("softcore_sigma", "float", description="Soft-core σ (if used).")},
        {},
        "Parameters for one lambda dimension / interaction type.",
    )

Lambdas._m_definition.cls = Lambdas


class MeanSquaredDisplacement(CorrelationFunction):
    """Section containing information about a calculation of any mean squared displacements (msds)."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.MeanSquaredDisplacement",
        {"value": Q("value", "float", unit="meter ** 2", shape=('n_times',), description="Mean squared displacement values.")},
        {},
        "Section containing information about a calculation of any mean squared displacements (msds).",
    )

MeanSquaredDisplacement._m_definition.cls = MeanSquaredDisplacement


class MolecularDynamics(SerialWorkflow):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamics``."""

    __slots__ = ()
    method: MolecularDynamicsMethod
    results: MolecularDynamicsResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamics",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsResults", False)},
        "",
    )

MolecularDynamics._m_definition.cls = MolecularDynamics


class MolecularDynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsMethod``."""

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
    free_energy_calculation_parameters: SectionList
    shear_parameters: SectionList
    thermostat_parameters: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsMethod",
        {"coordinate_save_frequency": Q("coordinate_save_frequency", "int", description="The number of timesteps between saving the coordinates."),
        "force_save_frequency": Q("force_save_frequency", "int", description="The number of timesteps between saving the forces."),
        "integration_timestep": Q("integration_timestep", "float", unit="second", description="The timestep at which the numerical integration is performed."),
        "integrator_type": Q("integrator_type", "enum", values=('brownian', 'conjugate_gradient', 'langevin_goga', 'langevin_leap_frog', 'langevin_schneider', 'leap_frog', 'rRESPA_multitimescale', 'velocity_verlet'), description="Name of the integrator."),
        "n_steps": Q("n_steps", "int", description="Number of timesteps performed."),
        "thermodynamic_ensemble": Q("thermodynamic_ensemble", "enum", values=('NPH', 'NPT', 'NVE', 'NVT'), description="The type of thermodynamic ensemble that was simulated."),
        "thermodynamics_save_frequency": Q("thermodynamics_save_frequency", "int", description="The number of timesteps between saving the thermodynamic quantities."),
        "velocity_save_frequency": Q("velocity_save_frequency", "int", description="The number of timesteps between saving the velocities.")},
        {"barostat_parameters": S("barostat_parameters", "nomad_simulations.schema_packages.workflow.molecular_dynamics.BarostatParameters", True),
        "free_energy_calculation_parameters": S("free_energy_calculation_parameters", "nomad_simulations.schema_packages.workflow.molecular_dynamics.FreeEnergyCalculationParameters", True),
        "shear_parameters": S("shear_parameters", "nomad_simulations.schema_packages.workflow.molecular_dynamics.ShearParameters", True),
        "thermostat_parameters": S("thermostat_parameters", "nomad_simulations.schema_packages.workflow.molecular_dynamics.ThermostatParameters", True)},
        "",
    )

MolecularDynamicsMethod._m_definition.cls = MolecularDynamicsMethod


class MolecularDynamicsResults(SerialWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsResults``."""

    __slots__ = ()
    n_steps: int
    trajectory: list[ArchiveReference]
    diffusion_constants: SectionList
    mean_squared_displacements: SectionList
    radial_distribution_functions: SectionList
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.MolecularDynamicsResults",
        {"n_steps": Q("n_steps", "int", description="Number of trajectory steps"),
        "trajectory": Q("trajectory", "reference", shape=('n_steps',), description="Reference to the system of each step in the trajectory.")},
        {"diffusion_constants": S("diffusion_constants", "nomad_simulations.schema_packages.workflow.molecular_dynamics.DiffusionConstant", True),
        "mean_squared_displacements": S("mean_squared_displacements", "nomad_simulations.schema_packages.workflow.molecular_dynamics.MeanSquaredDisplacement", True),
        "radial_distribution_functions": S("radial_distribution_functions", "nomad_simulations.schema_packages.workflow.molecular_dynamics.RadialDistributionFunction", True)},
        "",
    )

MolecularDynamicsResults._m_definition.cls = MolecularDynamicsResults


class RadialDistributionFunction(EnsembleProperty):
    """Section containing information about the calculation of radial distribution functions (rdfs)."""

    __slots__ = ()
    bins: Quantity
    value: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.RadialDistributionFunction",
        {"bins": Q("bins", "float", unit="meter", shape=('n_bins',), description="Distances along which the rdf was calculated."),
        "value": Q("value", "float", shape=('n_bins',), description="Values of the property.")},
        {},
        "Section containing information about the calculation of radial distribution functions (rdfs).",
    )

RadialDistributionFunction._m_definition.cls = RadialDistributionFunction


class ShearParameters(MDSettings):
    """Section containing the parameters pertaining to the shear flow for a molecular dynamics run."""

    __slots__ = ()
    shear_rate: Quantity
    shear_type: str
    step_end: int
    step_start: int
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.ShearParameters",
        {"shear_rate": Q("shear_rate", "float", unit="1 / picosecond", shape=(3, 3), description="The external stress tensor include normal (diagonal elements; which are zero in shear simulations) and shear stress' rates (off-diagonal elements). Its elements are: [[σ_x, τ_yx, τ_zx], [τ_xy, σ_y, τ_zy], [τ_xz, τ_yz, σ_z]], where σ and…"),
        "shear_type": Q("shear_type", "enum", values=('ashurst_hoover', 'lees_edwards', 'trozzi_ciccotti'), description="The name of the method used to implement the effect of shear flow within the simulation."),
        "step_end": Q("step_end", "int", description="Trajectory step number where this shearing ends."),
        "step_start": Q("step_start", "int", description="Trajectory step where this shearing starts.")},
        {},
        "Section containing the parameters pertaining to the shear flow for a molecular dynamics run.",
    )

ShearParameters._m_definition.cls = ShearParameters


class ThermostatParameters(MDSettings):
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
        "nomad_simulations.schema_packages.workflow.molecular_dynamics.ThermostatParameters",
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
        "thermostat_type": Q("thermostat_type", "enum", values=('andersen', 'berendsen', 'brownian', 'dissipative_particle_dynamics', 'langevin_goga', 'langevin_leap_frog', 'langevin_schneider', 'nose_hoover', 'velocity_rescaling', 'velocity_rescaling_langevin', 'velocity_rescaling_woodcock'), description="The name of the thermostat used for temperature control. If skipped or an empty string is used, it means no thermostat was applied.")},
        {},
        "Section containing the parameters pertaining to the thermostat for a molecular dynamics run.",
    )

ThermostatParameters._m_definition.cls = ThermostatParameters


class Phonon(SimulationWorkflow):
    """Definitions for a phonon workflow."""

    __slots__ = ()
    method: PhononMethod
    results: PhononResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.phonon.Phonon",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.phonon.PhononMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.phonon.PhononResults", False)},
        "Definitions for a phonon workflow.",
    )

Phonon._m_definition.cls = Phonon


class PhononMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.phonon.PhononMethod``."""

    __slots__ = ()
    force_calculator: str
    mesh_density: Quantity
    phonon_calculator: str
    random_displacements: bool
    with_grueneisen_parameters: bool
    with_non_analytic_correction: bool
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.phonon.PhononMethod",
        {"force_calculator": Q("force_calculator", "str", description="Name of the program used to calculate the forces."),
        "mesh_density": Q("mesh_density", "float", unit="1 / meter ** 3", description="Density of the k-mesh for sampling."),
        "phonon_calculator": Q("phonon_calculator", "str", description="Name of the program used to perform phonon calculation."),
        "random_displacements": Q("random_displacements", "bool", description="Identifies if displacements are made randomly."),
        "with_grueneisen_parameters": Q("with_grueneisen_parameters", "bool", description="Identifies if Grueneisen parameters are calculated."),
        "with_non_analytic_correction": Q("with_non_analytic_correction", "bool", description="Identifies if non-analytical term corrections are applied to dynamical matrix.")},
        {},
        "",
    )

PhononMethod._m_definition.cls = PhononMethod


class PhononResults(SimulationWorkflowResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.phonon.PhononResults``."""

    __slots__ = ()
    displacements: Quantity
    group_velocity: Quantity
    n_atoms: int
    n_bands: int
    n_displacements: int
    n_imaginary_frequencies: int
    n_qpoints: int
    qpoints: list[float]
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.phonon.PhononResults",
        {"displacements": Q("displacements", "float", unit="meter", shape=('n_displacements', 'n_atoms', 3), description="Value of the displacements applied to each atom in the simulation cell."),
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


class PhotonPolarizationMethod(SimulationWorkflowMethod):
    """Defines the full macroscopic dielectric tensor methodology: BSE method reference."""

    __slots__ = ()
    bse_method_ref: ArchiveReference
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.photon_polarization.PhotonPolarizationMethod",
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
        "nomad_simulations.schema_packages.workflow.photon_polarization.PhotonPolarizationResults",
        {"n_polarizations": Q("n_polarizations", "int", description="Number of polarizations for the phonons used for the calculations."),
        "spectrum_polarization": Q("spectrum_polarization", "reference", shape=('n_polarizations',), description="Spectrum for a given polarization of the photon.")},
        {},
        "Groups all polarization outputs: spectrum.",
    )

PhotonPolarizationResults._m_definition.cls = PhotonPolarizationResults


class PhotonPolarizationWorkflow(ParallelWorkflow):
    """Definitions for photon polarization workflow."""

    __slots__ = ()
    method: PhotonPolarizationMethod
    results: PhotonPolarizationResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.photon_polarization.PhotonPolarizationWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.photon_polarization.PhotonPolarizationMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.photon_polarization.PhotonPolarizationResults", False)},
        "Definitions for photon polarization workflow.",
    )

PhotonPolarizationWorkflow._m_definition.cls = PhotonPolarizationWorkflow


class SinglePoint(SimulationWorkflow):
    """Definitions for single point workflow."""

    __slots__ = ()
    method: SinglePointMethod
    results: SinglePointResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.single_point.SinglePoint",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.single_point.SinglePointMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.single_point.SinglePointResults", False)},
        "Definitions for single point workflow.",
    )

SinglePoint._m_definition.cls = SinglePoint


class SinglePointMethod(SimulationWorkflowMethod):
    """Contains definitions for the input model of a single point workflow, including the input settings that control the self-consistent field (SCF) loop. The per-property convergence thresholds are carried by `convergence_targets` (see…"""

    __slots__ = ()
    n_max_iterations: int
    scf_minimization_algorithm: str
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.single_point.SinglePointMethod",
        {"n_max_iterations": Q("n_max_iterations", "int", description="Maximum number of allowed self-consistent field (SCF) iterations."),
        "scf_minimization_algorithm": Q("scf_minimization_algorithm", "str", description="The algorithm used to minimize the energy in the self-consistent field (SCF) loop.")},
        {},
        "Contains definitions for the input model of a single point workflow, including the input settings that control the self-consistent field (SCF) loop. The per-property convergence thresholds are carried by `convergence_targets` (see…",
    )

SinglePointMethod._m_definition.cls = SinglePointMethod


class SinglePointResults(SimulationWorkflowResults):
    """Contains defintions for the results of a single point workflow."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.single_point.SinglePointResults",
        {},
        {},
        "Contains defintions for the results of a single point workflow.",
    )

SinglePointResults._m_definition.cls = SinglePointResults


class DFTTBMethod(BeyondDFTMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.tb.DFTTBMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.tb.DFTTBMethod",
        {},
        {},
        "",
    )

DFTTBMethod._m_definition.cls = DFTTBMethod


class DFTTBResults(BeyondDFTResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.tb.DFTTBResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.tb.DFTTBResults",
        {},
        {},
        "",
    )

DFTTBResults._m_definition.cls = DFTTBResults


class DFTTBWorkflow(BeyondDFTWorkflow):
    """Definitions for TB calculations based on DFT."""

    __slots__ = ()
    method: DFTTBMethod
    results: DFTTBResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.tb.DFTTBWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.tb.DFTTBMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.tb.DFTTBResults", False)},
        "Definitions for TB calculations based on DFT.",
    )

DFTTBWorkflow._m_definition.cls = DFTTBWorkflow


class Thermodynamics(SerialWorkflow):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.thermodynamics.Thermodynamics``."""

    __slots__ = ()
    method: ThermodynamicsMethod
    results: ThermodynamicsResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.thermodynamics.Thermodynamics",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsResults", False)},
        "",
    )

Thermodynamics._m_definition.cls = Thermodynamics


class ThermodynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.thermodynamics.ThermodynamicsMethod",
        {},
        {},
        "",
    )

ThermodynamicsMethod._m_definition.cls = ThermodynamicsMethod


class ConfigurationalProperty(PhysicalProperty):
    """Abstract base section for observables calculated and stored at each individual frame of a trajectory. This is an abstract class not intended to be directly populated. Use concrete implementations instead."""

    __slots__ = ()
    frames: list[int]
    n_frames: int
    times: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.trajectory.ConfigurationalProperty",
        {"frames": Q("frames", "int", shape=('n_frames',), description="Frames for which the observable is stored."),
        "n_frames": Q("n_frames", "int", description="Number of frames for which the observable is stored."),
        "times": Q("times", "float", unit="second", shape=('n_frames',), description="Times for which the observable is stored.")},
        {},
        "Abstract base section for observables calculated and stored at each individual frame of a trajectory. This is an abstract class not intended to be directly populated. Use concrete implementations instead.",
    )

ConfigurationalProperty._m_definition.cls = ConfigurationalProperty


class FreeEnergyCalculations(ConfigurationalProperty):
    """Section containing information regarding the instantaneous (i.e., for a single configuration) values of free energies calculated via thermodynamic perturbation. The values stored are actually infinitesimal changes in the free energy,…"""

    __slots__ = ()
    lambda_index: int
    method_ref: ArchiveReference
    n_states: int
    value_PV_energy_magnitude: Quantity
    value_total_energy_derivative_magnitude: Quantity
    value_total_energy_differences_magnitude: Quantity
    value_total_energy_magnitude: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.trajectory.FreeEnergyCalculations",
        {"lambda_index": Q("lambda_index", "int", description="Index of the lambda state for the present simulation within the free energy calculation workflow. I.e., lambda = method_ref.lambdas.values[lambda_index]"),
        "method_ref": Q("method_ref", "reference", description="Links the free energy results with the method parameters."),
        "n_states": Q("n_states", "int", description="Number of states defined for the interpolation of the system, as indicate in `method_ref`."),
        "value_PV_energy_magnitude": Q("value_PV_energy_magnitude", "other", unit="joule", description="Value of the pressure-volume energy (i.e., P*V) for the present lambda state. The expected dimensions are [\"n_frames\"]. This quantity is a reference to the data (file+path), which is stored in an HDF5 file for efficiency."),
        "value_total_energy_derivative_magnitude": Q("value_total_energy_derivative_magnitude", "other", unit="joule", description="Value of the derivative of the total energy with respect to lambda, evaluated for the current lambda state. The expected dimensions are [\"n_frames\"]. This quantity is a reference to the data (file+path), which is stored in an HDF5 file…"),
        "value_total_energy_differences_magnitude": Q("value_total_energy_differences_magnitude", "other", unit="joule", description="Values correspond to the difference in total energy between each specified lambda state and the reference state, which corresponds to the value of lambda of the current simulation. The expected dimensions are [\"n_frames\", \"n_states\"].…"),
        "value_total_energy_magnitude": Q("value_total_energy_magnitude", "other", unit="joule", description="Value of the total energy for the present lambda state. The expected dimensions are [\"n_frames\"]. This quantity is a reference to the data (file+path), which is stored in an HDF5 file for efficiency.")},
        {},
        "Section containing information regarding the instantaneous (i.e., for a single configuration) values of free energies calculated via thermodynamic perturbation. The values stored are actually infinitesimal changes in the free energy,…",
    )

FreeEnergyCalculations._m_definition.cls = FreeEnergyCalculations


class Pressures(ConfigurationalProperty):
    """Pressure as a function of time."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.trajectory.Pressures",
        {"value": Q("value", "float", unit="pascal", shape=('*',), description="Specifies the pressure over a series of frames/steps.")},
        {},
        "Pressure as a function of time.",
    )

Pressures._m_definition.cls = Pressures


class RadiiOfGyration(ConfigurationalProperty):
    """Section containing information about the calculation of radius of gyration (Rg)."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.trajectory.RadiiOfGyration",
        {"value": Q("value", "float", unit="meter", shape=('n_frames',), description="Values of the property.")},
        {},
        "Section containing information about the calculation of radius of gyration (Rg).",
    )

RadiiOfGyration._m_definition.cls = RadiiOfGyration


class Temperatures(ConfigurationalProperty):
    """Temperature as a function of time."""

    __slots__ = ()
    value: Quantity
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.trajectory.Temperatures",
        {"value": Q("value", "float", unit="kelvin", shape=('*',), description="Specifies the temperature over a series of frames/steps.")},
        {},
        "Temperature as a function of time.",
    )

Temperatures._m_definition.cls = Temperatures


class XSMethod(BeyondDFTMethod):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.xs.XSMethod``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.xs.XSMethod",
        {},
        {},
        "",
    )

XSMethod._m_definition.cls = XSMethod


class XSResults(BeyondDFTResults):
    """NOMAD section ``nomad_simulations.schema_packages.workflow.xs.XSResults``."""

    __slots__ = ()
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.xs.XSResults",
        {},
        {},
        "",
    )

XSResults._m_definition.cls = XSResults


class XSWorkflow(BeyondDFTWorkflow):
    """Definitions for XS workflow based in DFT, GW and PhotonPolarizationWorkflow."""

    __slots__ = ()
    method: XSMethod
    results: XSResults
    _m_definition = D(
        "nomad_simulations.schema_packages.workflow.xs.XSWorkflow",
        {},
        {"method": S("method", "nomad_simulations.schema_packages.workflow.xs.XSMethod", False),
        "results": S("results", "nomad_simulations.schema_packages.workflow.xs.XSResults", False)},
        "Definitions for XS workflow based in DFT, GW and PhotonPolarizationWorkflow.",
    )

XSWorkflow._m_definition.cls = XSWorkflow
