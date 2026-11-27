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
from . import workflow as _workflow


class SimulationWorkflow(_workflow.Workflow):
    """NOMAD section ``simulationworkflowschema.general.SimulationWorkflow``."""

    __slots__ = ()
    method: SimulationWorkflowMethod
    results: SimulationWorkflowResults
    _m_definition = D(
        "simulationworkflowschema.general.SimulationWorkflow",
        {},
        {"method": S("method", "simulationworkflowschema.general.SimulationWorkflowMethod", False),
        "results": S("results", "simulationworkflowschema.general.SimulationWorkflowResults", False)},
        "",
    )

SimulationWorkflow._m_definition.cls = SimulationWorkflow


class ChemicalReaction(SimulationWorkflow):
    """NOMAD section ``simulationworkflowschema.chemical_reaction.ChemicalReaction``."""

    __slots__ = ()
    method: ChemicalReactionMethod
    results: ChemicalReactionResults
    _m_definition = D(
        "simulationworkflowschema.chemical_reaction.ChemicalReaction",
        {},
        {"method": S("method", "simulationworkflowschema.chemical_reaction.ChemicalReactionMethod", False),
        "results": S("results", "simulationworkflowschema.chemical_reaction.ChemicalReactionResults", False)},
        "",
    )

ChemicalReaction._m_definition.cls = ChemicalReaction


class SimulationWorkflowMethod(_data.ArchiveSection):
    """NOMAD section ``simulationworkflowschema.general.SimulationWorkflowMethod``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.general.SimulationWorkflowMethod",
        {},
        {},
        "",
    )

SimulationWorkflowMethod._m_definition.cls = SimulationWorkflowMethod


class ChemicalReactionMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.chemical_reaction.ChemicalReactionMethod``."""

    __slots__ = ()
    reaction_type: str
    _m_definition = D(
        "simulationworkflowschema.chemical_reaction.ChemicalReactionMethod",
        {"reaction_type": Q("reaction_type", "enum", values=('surface_adsorption',), description="The type of the chemical reaction.")},
        {},
        "",
    )

ChemicalReactionMethod._m_definition.cls = ChemicalReactionMethod


class SimulationWorkflowResults(_data.ArchiveSection):
    """NOMAD section ``simulationworkflowschema.general.SimulationWorkflowResults``."""

    __slots__ = ()
    calculation_result_ref: ArchiveReference
    calculations_ref: list[ArchiveReference]
    n_calculations: int
    _m_definition = D(
        "simulationworkflowschema.general.SimulationWorkflowResults",
        {"calculation_result_ref": Q("calculation_result_ref", "reference", description="Reference to calculation result. In the case of serial workflows, this corresponds to the final step in the simulation. For the parallel case, it refers to the reference calculation."),
        "calculations_ref": Q("calculations_ref", "reference", shape=('n_calculations',), description="List of references to each calculation section in the simulation."),
        "n_calculations": Q("n_calculations", "int", description="Number of calculations in workflow.")},
        {},
        "",
    )

SimulationWorkflowResults._m_definition.cls = SimulationWorkflowResults


class ChemicalReactionResults(SimulationWorkflowResults):
    """NOMAD section ``simulationworkflowschema.chemical_reaction.ChemicalReactionResults``."""

    __slots__ = ()
    activation_energy: Quantity
    reaction_energy: Quantity
    _m_definition = D(
        "simulationworkflowschema.chemical_reaction.ChemicalReactionResults",
        {"activation_energy": Q("activation_energy", "float", unit="joule", description="Calculated value of the activation energy, E_activation = E_transitions - E_reactants"),
        "reaction_energy": Q("reaction_energy", "float", unit="joule", description="Calculated value of the reaction energy, E_reaction= E_products - E_reactants")},
        {},
        "",
    )

ChemicalReactionResults._m_definition.cls = ChemicalReactionResults


class SerialSimulation(SimulationWorkflow):
    """NOMAD section ``simulationworkflowschema.general.SerialSimulation``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.general.SerialSimulation",
        {},
        {},
        "",
    )

SerialSimulation._m_definition.cls = SerialSimulation


class BeyondDFT(SerialSimulation):
    """Base class used to normalize standard workflows beyond DFT containing two specific SinglePoint tasks (GWWorkflow = DFT + GW, DMFTWorkflow = DFT + DMFT, MaxEntWorkflow = DMFT + MaxEnt, and so on) and store the outputs in the self.results…"""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.general.BeyondDFT",
        {},
        {},
        "Base class used to normalize standard workflows beyond DFT containing two specific SinglePoint tasks (GWWorkflow = DFT + GW, DMFTWorkflow = DFT + DMFT, MaxEntWorkflow = DMFT + MaxEnt, and so on) and store the outputs in the self.results…",
    )

BeyondDFT._m_definition.cls = BeyondDFT


class DFTPlusTBPlusDMFT(BeyondDFT):
    """The DMFT workflow is generated in an extra EntryArchive IF both the TB SinglePoint and the DMFT SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: DFTPlusTBPlusDMFTMethod
    results: DFTPlusTBPlusDMFTResults
    _m_definition = D(
        "simulationworkflowschema.dmft.DFTPlusTBPlusDMFT",
        {},
        {"method": S("method", "simulationworkflowschema.dmft.DFTPlusTBPlusDMFTMethod", False),
        "results": S("results", "simulationworkflowschema.dmft.DFTPlusTBPlusDMFTResults", False)},
        "The DMFT workflow is generated in an extra EntryArchive IF both the TB SinglePoint and the DMFT SinglePoint EntryArchives are present in the upload.",
    )

DFTPlusTBPlusDMFT._m_definition.cls = DFTPlusTBPlusDMFT


class DFTMethod(SimulationWorkflowMethod):
    """Base class defining the DFT input methodologies: starting XC functional and electrons representation (basis set)."""

    __slots__ = ()
    electrons_representation: ArchiveReference
    starting_point: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.general.DFTMethod",
        {"electrons_representation": Q("electrons_representation", "reference", description="Reference to the basis set used."),
        "starting_point": Q("starting_point", "reference", description="Reference to the starting point (XC functional or HF) used.")},
        {},
        "Base class defining the DFT input methodologies: starting XC functional and electrons representation (basis set).",
    )

DFTMethod._m_definition.cls = DFTMethod


class DFTPlusTBPlusDMFTMethod(DFTMethod):
    """Specifies all DFT, TB and DMFT input methodologies: starting XC functional, electrons representation (basis set), TB method reference, DMFT method reference."""

    __slots__ = ()
    dmft_method_ref: ArchiveReference
    tb_method_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.dmft.DFTPlusTBPlusDMFTMethod",
        {"dmft_method_ref": Q("dmft_method_ref", "reference", description="DMFT methodology reference."),
        "tb_method_ref": Q("tb_method_ref", "reference", description="TB methodology reference.")},
        {},
        "Specifies all DFT, TB and DMFT input methodologies: starting XC functional, electrons representation (basis set), TB method reference, DMFT method reference.",
    )

DFTPlusTBPlusDMFTMethod._m_definition.cls = DFTPlusTBPlusDMFTMethod


class DFTPlusTBPlusDMFTResults(SimulationWorkflowResults):
    """Groups DFT, TB and DMFT outputs: band gaps (all), DOS (DFT, TB), band structures (DFT, TB), Greens functions (DMFT). The ResultsNormalizer takes care of adding a label 'DFT', 'PROJECTION, or 'DMFT' in the method…"""

    __slots__ = ()
    dft_outputs: ElectronicStructureOutputs
    dmft_outputs: ElectronicStructureOutputs
    tb_outputs: ElectronicStructureOutputs
    _m_definition = D(
        "simulationworkflowschema.dmft.DFTPlusTBPlusDMFTResults",
        {},
        {"dft_outputs": S("dft_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "dmft_outputs": S("dmft_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "tb_outputs": S("tb_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False)},
        "Groups DFT, TB and DMFT outputs: band gaps (all), DOS (DFT, TB), band structures (DFT, TB), Greens functions (DMFT). The ResultsNormalizer takes care of adding a label 'DFT', 'PROJECTION, or 'DMFT' in the method…",
    )

DFTPlusTBPlusDMFTResults._m_definition.cls = DFTPlusTBPlusDMFTResults


class ParallelSimulation(SimulationWorkflow):
    """NOMAD section ``simulationworkflowschema.general.ParallelSimulation``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.general.ParallelSimulation",
        {},
        {},
        "",
    )

ParallelSimulation._m_definition.cls = ParallelSimulation


class Elastic(ParallelSimulation):
    """NOMAD section ``simulationworkflowschema.elastic.Elastic``."""

    __slots__ = ()
    method: ElasticMethod
    results: ElasticResults
    _m_definition = D(
        "simulationworkflowschema.elastic.Elastic",
        {},
        {"method": S("method", "simulationworkflowschema.elastic.ElasticMethod", False),
        "results": S("results", "simulationworkflowschema.elastic.ElasticResults", False)},
        "",
    )

Elastic._m_definition.cls = Elastic


class ElasticMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.elastic.ElasticMethod``."""

    __slots__ = ()
    calculation_method: str
    elastic_constants_order: int
    energy_stress_calculator: str
    fitting_error_maximum: float
    strain_maximum: float
    _m_definition = D(
        "simulationworkflowschema.elastic.ElasticMethod",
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
    """NOMAD section ``simulationworkflowschema.thermodynamics.ThermodynamicsResults``."""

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
    stability: Stability
    _m_definition = D(
        "simulationworkflowschema.thermodynamics.ThermodynamicsResults",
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
        {"stability": S("stability", "simulationworkflowschema.thermodynamics.Stability", False)},
        "",
    )

ThermodynamicsResults._m_definition.cls = ThermodynamicsResults


class ElasticResults(ThermodynamicsResults):
    """NOMAD section ``simulationworkflowschema.elastic.ElasticResults``."""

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
        "simulationworkflowschema.elastic.ElasticResults",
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
        {"strain_diagrams": S("strain_diagrams", "simulationworkflowschema.elastic.StrainDiagrams", True)},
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
        "simulationworkflowschema.elastic.StrainDiagrams",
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
        "simulationworkflowschema.equation_of_state.EOSFit",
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


class EquationOfState(ParallelSimulation):
    """NOMAD section ``simulationworkflowschema.equation_of_state.EquationOfState``."""

    __slots__ = ()
    method: EquationOfStateMethod
    results: EquationOfStateResults
    _m_definition = D(
        "simulationworkflowschema.equation_of_state.EquationOfState",
        {},
        {"method": S("method", "simulationworkflowschema.equation_of_state.EquationOfStateMethod", False),
        "results": S("results", "simulationworkflowschema.equation_of_state.EquationOfStateResults", False)},
        "",
    )

EquationOfState._m_definition.cls = EquationOfState


class EquationOfStateMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.equation_of_state.EquationOfStateMethod``."""

    __slots__ = ()
    energy_calculator: str
    _m_definition = D(
        "simulationworkflowschema.equation_of_state.EquationOfStateMethod",
        {"energy_calculator": Q("energy_calculator", "str", description="Name of program used to calculate energy.")},
        {},
        "",
    )

EquationOfStateMethod._m_definition.cls = EquationOfStateMethod


class EquationOfStateResults(SimulationWorkflowResults):
    """NOMAD section ``simulationworkflowschema.equation_of_state.EquationOfStateResults``."""

    __slots__ = ()
    energies: Quantity
    n_points: int
    volumes: Quantity
    eos_fit: SectionList
    _m_definition = D(
        "simulationworkflowschema.equation_of_state.EquationOfStateResults",
        {"energies": Q("energies", "float", unit="joule", shape=('n_points',), description="Array of energies corresponding to each volume."),
        "n_points": Q("n_points", "int", description="Number of volume-energy pairs in data."),
        "volumes": Q("volumes", "float", unit="meter ** 3", shape=('n_points',), description="Array of volumes per atom for which the energies are evaluated.")},
        {"eos_fit": S("eos_fit", "simulationworkflowschema.equation_of_state.EOSFit", True)},
        "",
    )

EquationOfStateResults._m_definition.cls = EquationOfStateResults


class ElectronicStructureOutputs(SimulationWorkflowResults):
    """Base class defining the typical output properties of any electronic structure SinglePoint calculation: DFT, TB, DMFT, GW, MaxEnt, XS."""

    __slots__ = ()
    band_gap: list[ArchiveReference]
    band_structure: list[ArchiveReference]
    dos: list[ArchiveReference]
    greens_functions: list[ArchiveReference]
    _m_definition = D(
        "simulationworkflowschema.general.ElectronicStructureOutputs",
        {"band_gap": Q("band_gap", "reference", shape=('*',), description="Reference to the band gap section."),
        "band_structure": Q("band_structure", "reference", shape=('*',), description="Reference to the band structure section."),
        "dos": Q("dos", "reference", shape=('*',), description="Reference to the density of states section."),
        "greens_functions": Q("greens_functions", "reference", shape=('*',), description="Ref to the Green functions section.")},
        {},
        "Base class defining the typical output properties of any electronic structure SinglePoint calculation: DFT, TB, DMFT, GW, MaxEnt, XS.",
    )

ElectronicStructureOutputs._m_definition.cls = ElectronicStructureOutputs


class MagneticOutputs(SimulationWorkflowResults):
    """Base class defining the typical output properties of magnetic SinglePoint calculations."""

    __slots__ = ()
    electric_field_gradient: list[ArchiveReference]
    magnetic_shielding: list[ArchiveReference]
    magnetic_susceptibility_nmr: list[ArchiveReference]
    spin_spin_coupling: list[ArchiveReference]
    _m_definition = D(
        "simulationworkflowschema.general.MagneticOutputs",
        {"electric_field_gradient": Q("electric_field_gradient", "reference", shape=('*',), description="Reference to the electric field gradient tensors."),
        "magnetic_shielding": Q("magnetic_shielding", "reference", shape=('*',), description="Reference to the magnetic shielding tensors."),
        "magnetic_susceptibility_nmr": Q("magnetic_susceptibility_nmr", "reference", shape=('*',), description="Reference to the magnetic susceptibility tensors."),
        "spin_spin_coupling": Q("spin_spin_coupling", "reference", shape=('*',), description="Reference to the spin-spin coupling tensors.")},
        {},
        "Base class defining the typical output properties of magnetic SinglePoint calculations.",
    )

MagneticOutputs._m_definition.cls = MagneticOutputs


class GeometryOptimization(SerialSimulation):
    """NOMAD section ``simulationworkflowschema.geometry_optimization.GeometryOptimization``."""

    __slots__ = ()
    method: GeometryOptimizationMethod
    results: GeometryOptimizationResults
    _m_definition = D(
        "simulationworkflowschema.geometry_optimization.GeometryOptimization",
        {},
        {"method": S("method", "simulationworkflowschema.geometry_optimization.GeometryOptimizationMethod", False),
        "results": S("results", "simulationworkflowschema.geometry_optimization.GeometryOptimizationResults", False)},
        "",
    )

GeometryOptimization._m_definition.cls = GeometryOptimization


class GeometryOptimizationMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.geometry_optimization.GeometryOptimizationMethod``."""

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
        "simulationworkflowschema.geometry_optimization.GeometryOptimizationMethod",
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
    """NOMAD section ``simulationworkflowschema.geometry_optimization.GeometryOptimizationResults``."""

    __slots__ = ()
    energies: Quantity
    final_displacement_maximum: Quantity
    final_energy_difference: Quantity
    final_force_maximum: Quantity
    is_converged_geometry: bool
    optimization_steps: int
    steps: list[int]
    _m_definition = D(
        "simulationworkflowschema.geometry_optimization.GeometryOptimizationResults",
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


class DFTPlusGW(BeyondDFT):
    """The GW workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the GW SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: DFTPlusGWMethod
    results: DFTPlusGWResults
    _m_definition = D(
        "simulationworkflowschema.gw.DFTPlusGW",
        {},
        {"method": S("method", "simulationworkflowschema.gw.DFTPlusGWMethod", False),
        "results": S("results", "simulationworkflowschema.gw.DFTPlusGWResults", False)},
        "The GW workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the GW SinglePoint EntryArchives are present in the upload.",
    )

DFTPlusGW._m_definition.cls = DFTPlusGW


class DFTPlusGWMethod(DFTMethod):
    """Specifies both DFT and GW input methodologies: starting XC functional, electrons representation (basis set), GW method reference."""

    __slots__ = ()
    gw_method_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.gw.DFTPlusGWMethod",
        {"gw_method_ref": Q("gw_method_ref", "reference", description="Reference to the GW methodology.")},
        {},
        "Specifies both DFT and GW input methodologies: starting XC functional, electrons representation (basis set), GW method reference.",
    )

DFTPlusGWMethod._m_definition.cls = DFTPlusGWMethod


class DFTPlusGWResults(SimulationWorkflowResults):
    """Groups DFT and GW outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method `get_gw_workflow_properties`."""

    __slots__ = ()
    dft_outputs: ElectronicStructureOutputs
    gw_outputs: ElectronicStructureOutputs
    _m_definition = D(
        "simulationworkflowschema.gw.DFTPlusGWResults",
        {},
        {"dft_outputs": S("dft_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "gw_outputs": S("gw_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False)},
        "Groups DFT and GW outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method `get_gw_workflow_properties`.",
    )

DFTPlusGWResults._m_definition.cls = DFTPlusGWResults


class DMFTPlusMaxEnt(BeyondDFT):
    """The MaxEnt (Maximum Entropy) workflow is generated in an extra EntryArchive IF both the DMFT SinglePoint and the MaxEnt SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: DMFTPlusMaxEntMethod
    results: DMFTPlusMaxEntResults
    _m_definition = D(
        "simulationworkflowschema.max_ent.DMFTPlusMaxEnt",
        {},
        {"method": S("method", "simulationworkflowschema.max_ent.DMFTPlusMaxEntMethod", False),
        "results": S("results", "simulationworkflowschema.max_ent.DMFTPlusMaxEntResults", False)},
        "The MaxEnt (Maximum Entropy) workflow is generated in an extra EntryArchive IF both the DMFT SinglePoint and the MaxEnt SinglePoint EntryArchives are present in the upload.",
    )

DMFTPlusMaxEnt._m_definition.cls = DMFTPlusMaxEnt


class DMFTPlusMaxEntMethod(SimulationWorkflowMethod):
    """Specifies both DMFT and MaxEnt input methodologies: DMFT method references, MaxEnt method reference."""

    __slots__ = ()
    dmft_method_ref: ArchiveReference
    maxent_method_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.max_ent.DMFTPlusMaxEntMethod",
        {"dmft_method_ref": Q("dmft_method_ref", "reference", description="DMFT methodology reference."),
        "maxent_method_ref": Q("maxent_method_ref", "reference", description="MaxEnt methodology reference.")},
        {},
        "Specifies both DMFT and MaxEnt input methodologies: DMFT method references, MaxEnt method reference.",
    )

DMFTPlusMaxEntMethod._m_definition.cls = DMFTPlusMaxEntMethod


class DMFTPlusMaxEntResults(SimulationWorkflowResults):
    """Groups DMFT and MaxEnt outputs: greens functions (DMFT, MaxEnt), band gaps (MaxEnt), DOS (MaxEnt), band structures (MaxEnt). The ResultsNormalizer takes care of adding a label 'DMFT' or 'MaxEnt' in the method…"""

    __slots__ = ()
    dmft_outputs: ElectronicStructureOutputs
    maxent_outputs: ElectronicStructureOutputs
    _m_definition = D(
        "simulationworkflowschema.max_ent.DMFTPlusMaxEntResults",
        {},
        {"dmft_outputs": S("dmft_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "maxent_outputs": S("maxent_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False)},
        "Groups DMFT and MaxEnt outputs: greens functions (DMFT, MaxEnt), band gaps (MaxEnt), DOS (MaxEnt), band structures (MaxEnt). The ResultsNormalizer takes care of adding a label 'DMFT' or 'MaxEnt' in the method…",
    )

DMFTPlusMaxEntResults._m_definition.cls = DMFTPlusMaxEntResults


class BarostatParameters(_data.ArchiveSection):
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
        "simulationworkflowschema.molecular_dynamics.BarostatParameters",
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


class Property(_data.ArchiveSection):
    """Generic parent section for all property types."""

    __slots__ = ()
    error_type: str
    label: str
    type: str
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.Property",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "label": Q("label", "str", description="Name or description of the property."),
        "type": Q("type", "enum", values=('atomic', 'molecular'), description="Describes if the observable is calculated at the molecular or atomic level.")},
        {},
        "Generic parent section for all property types.",
    )

Property._m_definition.cls = Property


class CorrelationFunction(Property):
    """Generic section containing information about a calculation of any time correlation function from a trajectory."""

    __slots__ = ()
    direction: str
    correlation_function_values: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.CorrelationFunction",
        {"direction": Q("direction", "enum", values=('x', 'xy', 'xyz', 'xz', 'y', 'yz', 'z'), description="Describes the direction in which the correlation function was calculated.")},
        {"correlation_function_values": S("correlation_function_values", "simulationworkflowschema.molecular_dynamics.CorrelationFunctionValues", True)},
        "Generic section containing information about a calculation of any time correlation function from a trajectory.",
    )

CorrelationFunction._m_definition.cls = CorrelationFunction


class PropertyValues(Section):
    """Generic parent section for information regarding the values of a property."""

    __slots__ = ()
    errors: list[float]
    label: str
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.PropertyValues",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the property."),
        "label": Q("label", "str", description="Describes the atoms or molecule types involved in determining the property.")},
        {},
        "Generic parent section for information regarding the values of a property.",
    )

PropertyValues._m_definition.cls = PropertyValues


class CorrelationFunctionValues(PropertyValues):
    """Generic section containing information regarding the values of a correlation function."""

    __slots__ = ()
    n_times: int
    times: Quantity
    value_magnitude: list[float]
    value_unit: str
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.CorrelationFunctionValues",
        {"n_times": Q("n_times", "int", description="Number of times windows for the calculation of the correlation function."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the correlation function."),
        "value_magnitude": Q("value_magnitude", "float", shape=('n_times',), description="Values of the property."),
        "value_unit": Q("value_unit", "str", description="Unit of the property, using UnitRegistry() notation.")},
        {},
        "Generic section containing information regarding the values of a correlation function.",
    )

CorrelationFunctionValues._m_definition.cls = CorrelationFunctionValues


class DiffusionConstantValues(PropertyValues):
    """Section containing information regarding the diffusion constants."""

    __slots__ = ()
    error_type: str
    value: Quantity
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.DiffusionConstantValues",
        {"error_type": Q("error_type", "str", description="Describes the type of error reported for this observable."),
        "value": Q("value", "float", unit="meter ** 2 / second", description="Values of the diffusion constants.")},
        {},
        "Section containing information regarding the diffusion constants.",
    )

DiffusionConstantValues._m_definition.cls = DiffusionConstantValues


class EnsembleProperty(Property):
    """Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average)."""

    __slots__ = ()
    n_smooth: int
    n_variables: int
    variables_name: list[str]
    ensemble_property_values: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.EnsembleProperty",
        {"n_smooth": Q("n_smooth", "int", description="Number of bins over which the running average was computed for the observable `values'."),
        "n_variables": Q("n_variables", "int", description="Number of variables along which the property is determined."),
        "variables_name": Q("variables_name", "str", shape=('n_variables',), description="Name/description of the independent variables along which the observable is defined.")},
        {"ensemble_property_values": S("ensemble_property_values", "simulationworkflowschema.molecular_dynamics.EnsemblePropertyValues", True)},
        "Generic section containing information about a calculation of any static observable from a trajectory (i.e., from an ensemble average).",
    )

EnsembleProperty._m_definition.cls = EnsembleProperty


class EnsemblePropertyValues(PropertyValues):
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
        "simulationworkflowschema.molecular_dynamics.EnsemblePropertyValues",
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

EnsemblePropertyValues._m_definition.cls = EnsemblePropertyValues


class FreeEnergyCalculationParameters(_data.ArchiveSection):
    """Section containing the parameters pertaining to a free energy calculation workflow that interpolates between two system states (defined via the interpolation parameter lambda). The parameters are stored for each molecular dynamics run…"""

    __slots__ = ()
    atom_indices: int
    final_state_bonded: bool
    final_state_coloumb: bool
    final_state_vdw: bool
    initial_state_bonded: bool
    initial_state_coloumb: bool
    initial_state_vdw: bool
    lambda_index: int
    type: str
    lambdas: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.FreeEnergyCalculationParameters",
        {"atom_indices": Q("atom_indices", "int", description="List of atom indices involved in the interpolation."),
        "final_state_bonded": Q("final_state_bonded", "bool", description="Specifies whether bonded interactions are on (True) or off (False) in the final state (i.e., lambda = 0)."),
        "final_state_coloumb": Q("final_state_coloumb", "bool", description="Specifies whether vdw interactions are on (True) or off (False) in the final state (i.e., lambda = 0)."),
        "final_state_vdw": Q("final_state_vdw", "bool", description="Specifies whether vdw interactions are on (True) or off (False) in the final state (i.e., lambda = 0)."),
        "initial_state_bonded": Q("initial_state_bonded", "bool", description="Specifies whether bonded interactions are on (True) or off (False) in the initial state (i.e., lambda = 0)."),
        "initial_state_coloumb": Q("initial_state_coloumb", "bool", description="Specifies whether vdw interactions are on (True) or off (False) in the initial state (i.e., lambda = 0)."),
        "initial_state_vdw": Q("initial_state_vdw", "bool", description="Specifies whether vdw interactions are on (True) or off (False) in the initial state (i.e., lambda = 0)."),
        "lambda_index": Q("lambda_index", "int", description="The index of the lambda in `lambdas` corresponding to the state of the current simulation."),
        "type": Q("type", "enum", values=('alchemical', 'umbrella_sampling'), description="Specifies the type of workflow. Allowed values are:")},
        {"lambdas": S("lambdas", "simulationworkflowschema.molecular_dynamics.Lambdas", True)},
        "Section containing the parameters pertaining to a free energy calculation workflow that interpolates between two system states (defined via the interpolation parameter lambda). The parameters are stored for each molecular dynamics run…",
    )

FreeEnergyCalculationParameters._m_definition.cls = FreeEnergyCalculationParameters


class TrajectoryProperty(Property):
    """Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory."""

    __slots__ = ()
    errors: list[float]
    frames: list[int]
    n_frames: int
    times: Quantity
    value_magnitude: list[float]
    value_unit: str
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.TrajectoryProperty",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the property."),
        "frames": Q("frames", "int", shape=('n_frames',), description="Frames for which the observable is stored."),
        "n_frames": Q("n_frames", "int", description="Number of frames for which the observable is stored."),
        "times": Q("times", "float", unit="second", shape=('n_frames',), description="Times for which the observable is stored."),
        "value_magnitude": Q("value_magnitude", "float", shape=('n_frames',), description="Values of the property."),
        "value_unit": Q("value_unit", "str", description="Unit of the property, using UnitRegistry() notation.")},
        {},
        "Generic section containing information about a calculation of any observable defined and stored at each individual frame of a trajectory.",
    )

TrajectoryProperty._m_definition.cls = TrajectoryProperty


class FreeEnergyCalculations(TrajectoryProperty):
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
        "simulationworkflowschema.molecular_dynamics.FreeEnergyCalculations",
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


class Lambdas(_data.ArchiveSection):
    """Section for storing all lambda parameters for free energy perturbation"""

    __slots__ = ()
    type: str
    value: float
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.Lambdas",
        {"type": Q("type", "enum", values=('bonded', 'coulomb', 'mass', 'output', 'restraint', 'temperature', 'vdw'), description="The type of lambda interpolation"),
        "value": Q("value", "float", description="List of lambdas.")},
        {},
        "Section for storing all lambda parameters for free energy perturbation",
    )

Lambdas._m_definition.cls = Lambdas


class MeanSquaredDisplacement(CorrelationFunction):
    """Section containing information about a calculation of any mean squared displacements (msds)."""

    __slots__ = ()
    mean_squared_displacement_values: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.MeanSquaredDisplacement",
        {},
        {"mean_squared_displacement_values": S("mean_squared_displacement_values", "simulationworkflowschema.molecular_dynamics.MeanSquaredDisplacementValues", True)},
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
        "simulationworkflowschema.molecular_dynamics.MeanSquaredDisplacementValues",
        {"errors": Q("errors", "float", shape=('*',), description="Error associated with the determination of the msds."),
        "times": Q("times", "float", unit="second", shape=('n_times',), description="Time windows used for the calculation of the msds."),
        "value": Q("value", "float", unit="meter ** 2", shape=('n_times',), description="Mean squared displacement values.")},
        {"diffusion_constant": S("diffusion_constant", "simulationworkflowschema.molecular_dynamics.DiffusionConstantValues", False)},
        "Section containing information regarding the values of a mean squared displacements (msds).",
    )

MeanSquaredDisplacementValues._m_definition.cls = MeanSquaredDisplacementValues


class MolecularDynamics(SerialSimulation):
    """NOMAD section ``simulationworkflowschema.molecular_dynamics.MolecularDynamics``."""

    __slots__ = ()
    method: MolecularDynamicsMethod
    results: MolecularDynamicsResults
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.MolecularDynamics",
        {},
        {"method": S("method", "simulationworkflowschema.molecular_dynamics.MolecularDynamicsMethod", False),
        "results": S("results", "simulationworkflowschema.molecular_dynamics.MolecularDynamicsResults", False)},
        "",
    )

MolecularDynamics._m_definition.cls = MolecularDynamics


class MolecularDynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.molecular_dynamics.MolecularDynamicsMethod``."""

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
        "simulationworkflowschema.molecular_dynamics.MolecularDynamicsMethod",
        {"coordinate_save_frequency": Q("coordinate_save_frequency", "int", description="The number of timesteps between saving the coordinates."),
        "force_save_frequency": Q("force_save_frequency", "int", description="The number of timesteps between saving the forces."),
        "integration_timestep": Q("integration_timestep", "float", unit="second", description="The timestep at which the numerical integration is performed."),
        "integrator_type": Q("integrator_type", "enum", values=('brownian', 'conjugant_gradient', 'langevin_goga', 'langevin_leap_frog', 'langevin_schneider', 'leap_frog', 'rRESPA_multitimescale', 'velocity_verlet'), description="Name of the integrator."),
        "n_steps": Q("n_steps", "int", description="Number of timesteps performed."),
        "thermodynamic_ensemble": Q("thermodynamic_ensemble", "enum", values=('NPH', 'NPT', 'NVE', 'NVT'), description="The type of thermodynamic ensemble that was simulated."),
        "thermodynamics_save_frequency": Q("thermodynamics_save_frequency", "int", description="The number of timesteps between saving the thermodynamic quantities."),
        "velocity_save_frequency": Q("velocity_save_frequency", "int", description="The number of timesteps between saving the velocities.")},
        {"barostat_parameters": S("barostat_parameters", "simulationworkflowschema.molecular_dynamics.BarostatParameters", True),
        "free_energy_calculation_parameters": S("free_energy_calculation_parameters", "simulationworkflowschema.molecular_dynamics.FreeEnergyCalculationParameters", True),
        "shear_parameters": S("shear_parameters", "simulationworkflowschema.molecular_dynamics.ShearParameters", True),
        "thermostat_parameters": S("thermostat_parameters", "simulationworkflowschema.molecular_dynamics.ThermostatParameters", True)},
        "",
    )

MolecularDynamicsMethod._m_definition.cls = MolecularDynamicsMethod


class MolecularDynamicsResults(ThermodynamicsResults):
    """NOMAD section ``simulationworkflowschema.molecular_dynamics.MolecularDynamicsResults``."""

    __slots__ = ()
    finished_normally: bool
    n_steps: int
    trajectory: list[ArchiveReference]
    correlation_functions: SectionList
    ensemble_properties: SectionList
    free_energy_calculations: SectionList
    mean_squared_displacements: SectionList
    radial_distribution_functions: SectionList
    radius_of_gyration: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.MolecularDynamicsResults",
        {"finished_normally": Q("finished_normally", "bool", description="Indicates if calculation terminated normally."),
        "n_steps": Q("n_steps", "int", description="Number of trajectory steps"),
        "trajectory": Q("trajectory", "reference", shape=('n_steps',), description="Reference to the system of each step in the trajectory.")},
        {"correlation_functions": S("correlation_functions", "simulationworkflowschema.molecular_dynamics.CorrelationFunction", True),
        "ensemble_properties": S("ensemble_properties", "simulationworkflowschema.molecular_dynamics.EnsembleProperty", True),
        "free_energy_calculations": S("free_energy_calculations", "simulationworkflowschema.molecular_dynamics.FreeEnergyCalculations", True),
        "mean_squared_displacements": S("mean_squared_displacements", "simulationworkflowschema.molecular_dynamics.MeanSquaredDisplacement", True),
        "radial_distribution_functions": S("radial_distribution_functions", "simulationworkflowschema.molecular_dynamics.RadialDistributionFunction", True),
        "radius_of_gyration": S("radius_of_gyration", "simulationworkflowschema.molecular_dynamics.RadiusOfGyration", True)},
        "",
    )

MolecularDynamicsResults._m_definition.cls = MolecularDynamicsResults


class RadialDistributionFunction(EnsembleProperty):
    """Section containing information about the calculation of radial distribution functions (rdfs)."""

    __slots__ = ()
    radial_distribution_function_values: SectionList
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.RadialDistributionFunction",
        {},
        {"radial_distribution_function_values": S("radial_distribution_function_values", "simulationworkflowschema.molecular_dynamics.RadialDistributionFunctionValues", True)},
        "Section containing information about the calculation of radial distribution functions (rdfs).",
    )

RadialDistributionFunction._m_definition.cls = RadialDistributionFunction


class RadialDistributionFunctionValues(EnsemblePropertyValues):
    """Section containing information regarding the values of radial distribution functions (rdfs)."""

    __slots__ = ()
    bins: Quantity
    value: list[float]
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.RadialDistributionFunctionValues",
        {"bins": Q("bins", "float", unit="meter", shape=('n_bins',), description="Distances along which the rdf was calculated."),
        "value": Q("value", "float", shape=('n_bins',), description="Values of the property.")},
        {},
        "Section containing information regarding the values of radial distribution functions (rdfs).",
    )

RadialDistributionFunctionValues._m_definition.cls = RadialDistributionFunctionValues


class RadiusOfGyration(TrajectoryProperty):
    """Section containing information about the calculation of radius of gyration (Rg)."""

    __slots__ = ()
    atomsgroup_ref: list[ArchiveReference]
    value: Quantity
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.RadiusOfGyration",
        {"atomsgroup_ref": Q("atomsgroup_ref", "reference", shape=(1,), description="References to the atoms_group section containing the molecule for which Rg was calculated."),
        "value": Q("value", "float", unit="meter", shape=('n_frames',), description="Values of the property.")},
        {},
        "Section containing information about the calculation of radius of gyration (Rg).",
    )

RadiusOfGyration._m_definition.cls = RadiusOfGyration


class ShearParameters(_data.ArchiveSection):
    """Section containing the parameters pertaining to the shear flow for a molecular dynamics run."""

    __slots__ = ()
    shear_rate: Quantity
    shear_type: str
    step_end: int
    step_start: int
    _m_definition = D(
        "simulationworkflowschema.molecular_dynamics.ShearParameters",
        {"shear_rate": Q("shear_rate", "float", unit="1 / picosecond", shape=(3, 3), description="The external stress tensor include normal (diagonal elements; which are zero in shear simulations) and shear stress' rates (off-diagonal elements). Its elements are: [[σ_x, τ_yx, τ_zx], [τ_xy, σ_y, τ_zy], [τ_xz, τ_yz, σ_z]], where σ and…"),
        "shear_type": Q("shear_type", "enum", values=('ashurst_hoover', 'lees_edwards', 'trozzi_ciccotti'), description="The name of the method used to implement the effect of shear flow within the simulation."),
        "step_end": Q("step_end", "int", description="Trajectory step number where this shearing ends."),
        "step_start": Q("step_start", "int", description="Trajectory step where this shearing starts.")},
        {},
        "Section containing the parameters pertaining to the shear flow for a molecular dynamics run.",
    )

ShearParameters._m_definition.cls = ShearParameters


class ThermostatParameters(_data.ArchiveSection):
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
        "simulationworkflowschema.molecular_dynamics.ThermostatParameters",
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


class Phonon(ParallelSimulation):
    """NOMAD section ``simulationworkflowschema.phonon.Phonon``."""

    __slots__ = ()
    method: PhononMethod
    results: PhononResults
    _m_definition = D(
        "simulationworkflowschema.phonon.Phonon",
        {},
        {"method": S("method", "simulationworkflowschema.phonon.PhononMethod", False),
        "results": S("results", "simulationworkflowschema.phonon.PhononResults", False)},
        "",
    )

Phonon._m_definition.cls = Phonon


class PhononMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.phonon.PhononMethod``."""

    __slots__ = ()
    force_calculator: str
    mesh_density: Quantity
    random_displacements: bool
    with_grueneisen_parameters: bool
    with_non_analytic_correction: bool
    _m_definition = D(
        "simulationworkflowschema.phonon.PhononMethod",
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
    """NOMAD section ``simulationworkflowschema.phonon.PhononResults``."""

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
        "simulationworkflowschema.phonon.PhononResults",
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
        "simulationworkflowschema.photon_polarization.PhotonPolarization",
        {},
        {"method": S("method", "simulationworkflowschema.photon_polarization.PhotonPolarizationMethod", False),
        "results": S("results", "simulationworkflowschema.photon_polarization.PhotonPolarizationResults", False)},
        "The PhotonPolarization workflow is generated in an extra EntryArchive FOR all polarization EntryArchives present in the upload. It groups them for a set of given method parameters.",
    )

PhotonPolarization._m_definition.cls = PhotonPolarization


class PhotonPolarizationMethod(SimulationWorkflowMethod):
    """Defines the full macroscopic dielectric tensor methodology: BSE method reference."""

    __slots__ = ()
    bse_method_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.photon_polarization.PhotonPolarizationMethod",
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
        "simulationworkflowschema.photon_polarization.PhotonPolarizationResults",
        {"n_polarizations": Q("n_polarizations", "int", description="Number of polarizations for the phonons used for the calculations."),
        "spectrum_polarization": Q("spectrum_polarization", "reference", shape=('n_polarizations',), description="Spectrum for a given polarization of the photon.")},
        {},
        "Groups all polarization outputs: spectrum.",
    )

PhotonPolarizationResults._m_definition.cls = PhotonPolarizationResults


class ParallelSimulation_(SimulationWorkflow):
    """NOMAD section ``simulationworkflowschema.single_point.ParallelSimulation``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.single_point.ParallelSimulation",
        {},
        {},
        "",
    )

ParallelSimulation_._m_definition.cls = ParallelSimulation_


class SinglePoint(SimulationWorkflow):
    """NOMAD section ``simulationworkflowschema.single_point.SinglePoint``."""

    __slots__ = ()
    method: SinglePointMethod
    results: SinglePointResults
    _m_definition = D(
        "simulationworkflowschema.single_point.SinglePoint",
        {},
        {"method": S("method", "simulationworkflowschema.single_point.SinglePointMethod", False),
        "results": S("results", "simulationworkflowschema.single_point.SinglePointResults", False)},
        "",
    )

SinglePoint._m_definition.cls = SinglePoint


class SinglePointMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.single_point.SinglePointMethod``."""

    __slots__ = ()
    method: str
    _m_definition = D(
        "simulationworkflowschema.single_point.SinglePointMethod",
        {"method": Q("method", "str", description="Calculation method used.")},
        {},
        "",
    )

SinglePointMethod._m_definition.cls = SinglePointMethod


class SinglePointResults(SimulationWorkflowResults):
    """NOMAD section ``simulationworkflowschema.single_point.SinglePointResults``."""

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
        "simulationworkflowschema.single_point.SinglePointResults",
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


class FirstPrinciplesPlusTB(SerialSimulation):
    """The TB (tight-binding) workflow is generated in an extra EntryArchive IF both the first principles SinglePoint and the TB SinglePoint EntryArchives are present in the upload."""

    __slots__ = ()
    method: FirstPrinciplesPlusTBMethod
    results: FirstPrinciplesPlusTBResults
    _m_definition = D(
        "simulationworkflowschema.tb.FirstPrinciplesPlusTB",
        {},
        {"method": S("method", "simulationworkflowschema.tb.FirstPrinciplesPlusTBMethod", False),
        "results": S("results", "simulationworkflowschema.tb.FirstPrinciplesPlusTBResults", False)},
        "The TB (tight-binding) workflow is generated in an extra EntryArchive IF both the first principles SinglePoint and the TB SinglePoint EntryArchives are present in the upload.",
    )

FirstPrinciplesPlusTB._m_definition.cls = FirstPrinciplesPlusTB


class FirstPrinciplesPlusTBMethod(SimulationWorkflowMethod):
    """Specifies both the first principles and the TB input methodologies."""

    __slots__ = ()
    first_principles_method_ref: ArchiveReference
    tb_method_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.tb.FirstPrinciplesPlusTBMethod",
        {"first_principles_method_ref": Q("first_principles_method_ref", "reference", description="First principles methodology reference."),
        "tb_method_ref": Q("tb_method_ref", "reference", description="TB methodology reference.")},
        {},
        "Specifies both the first principles and the TB input methodologies.",
    )

FirstPrinciplesPlusTBMethod._m_definition.cls = FirstPrinciplesPlusTBMethod


class FirstPrinciplesPlusTBResults(SimulationWorkflowResults):
    """Groups first principles and TB outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'FirstPrinciples' or 'TB' in the method `get_tb_workflow_properties`."""

    __slots__ = ()
    first_principles_outputs: ElectronicStructureOutputs
    tb_outputs: ElectronicStructureOutputs
    _m_definition = D(
        "simulationworkflowschema.tb.FirstPrinciplesPlusTBResults",
        {},
        {"first_principles_outputs": S("first_principles_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "tb_outputs": S("tb_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False)},
        "Groups first principles and TB outputs: band gaps, DOS, band structures. The ResultsNormalizer takes care of adding a label 'FirstPrinciples' or 'TB' in the method `get_tb_workflow_properties`.",
    )

FirstPrinciplesPlusTBResults._m_definition.cls = FirstPrinciplesPlusTBResults


class Decomposition(_data.ArchiveSection):
    """Section containing information about the system to which an unstable compound will decompose to."""

    __slots__ = ()
    formula: str
    fraction: float
    system_ref: ArchiveReference
    _m_definition = D(
        "simulationworkflowschema.thermodynamics.Decomposition",
        {"formula": Q("formula", "str", description="Chemical formula of the resulting system."),
        "fraction": Q("fraction", "float", description="Amount of the resulting system."),
        "system_ref": Q("system_ref", "reference", description="Reference to the resulting system.")},
        {},
        "Section containing information about the system to which an unstable compound will decompose to.",
    )

Decomposition._m_definition.cls = Decomposition


class Stability(_data.ArchiveSection):
    """Section containing information regarding the stability of the system."""

    __slots__ = ()
    delta_formation_energy: Quantity
    formation_energy: Quantity
    is_stable: bool
    n_references: int
    systems_ref: list[ArchiveReference]
    decomposition: SectionList
    _m_definition = D(
        "simulationworkflowschema.thermodynamics.Stability",
        {"delta_formation_energy": Q("delta_formation_energy", "float", unit="joule", description="Energy with respect to the convex hull."),
        "formation_energy": Q("formation_energy", "float", unit="joule", description="Calculated value of the formation energy of the compound."),
        "is_stable": Q("is_stable", "bool", description="Indicates if a compound is stable."),
        "n_references": Q("n_references", "int", description="Number of reference systems."),
        "systems_ref": Q("systems_ref", "reference", shape=('n_references',), description="References to the reference systems.")},
        {"decomposition": S("decomposition", "simulationworkflowschema.thermodynamics.Decomposition", True)},
        "Section containing information regarding the stability of the system.",
    )

Stability._m_definition.cls = Stability


class Thermodynamics(SerialSimulation):
    """NOMAD section ``simulationworkflowschema.thermodynamics.Thermodynamics``."""

    __slots__ = ()
    method: ThermodynamicsMethod
    results: ThermodynamicsResults
    _m_definition = D(
        "simulationworkflowschema.thermodynamics.Thermodynamics",
        {},
        {"method": S("method", "simulationworkflowschema.thermodynamics.ThermodynamicsMethod", False),
        "results": S("results", "simulationworkflowschema.thermodynamics.ThermodynamicsResults", False)},
        "",
    )

Thermodynamics._m_definition.cls = Thermodynamics


class ThermodynamicsMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.thermodynamics.ThermodynamicsMethod``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.thermodynamics.ThermodynamicsMethod",
        {},
        {},
        "",
    )

ThermodynamicsMethod._m_definition.cls = ThermodynamicsMethod


class XS(BeyondDFT):
    """The XS workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the PhotonPolarization EntryArchives are present in the upload."""

    __slots__ = ()
    method: XSMethod
    results: XSResults
    _m_definition = D(
        "simulationworkflowschema.xs.XS",
        {},
        {"method": S("method", "simulationworkflowschema.xs.XSMethod", False),
        "results": S("results", "simulationworkflowschema.xs.XSResults", False)},
        "The XS workflow is generated in an extra EntryArchive IF both the DFT SinglePoint and the PhotonPolarization EntryArchives are present in the upload.",
    )

XS._m_definition.cls = XS


class XSMethod(SimulationWorkflowMethod):
    """NOMAD section ``simulationworkflowschema.xs.XSMethod``."""

    __slots__ = ()
    _m_definition = D(
        "simulationworkflowschema.xs.XSMethod",
        {},
        {},
        "",
    )

XSMethod._m_definition.cls = XSMethod


class XSResults(SimulationWorkflowResults):
    """Groups DFT, GW and PhotonPolarization outputs: band gaps (DFT, GW), DOS (DFT, GW), band structures (DFT, GW), spectra (PhotonPolarization). The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method…"""

    __slots__ = ()
    dft_outputs: ElectronicStructureOutputs
    gw_outputs: ElectronicStructureOutputs
    spectra: SectionList
    _m_definition = D(
        "simulationworkflowschema.xs.XSResults",
        {},
        {"dft_outputs": S("dft_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "gw_outputs": S("gw_outputs", "simulationworkflowschema.general.ElectronicStructureOutputs", False),
        "spectra": S("spectra", "simulationworkflowschema.photon_polarization.PhotonPolarizationResults", True)},
        "Groups DFT, GW and PhotonPolarization outputs: band gaps (DFT, GW), DOS (DFT, GW), band structures (DFT, GW), spectra (PhotonPolarization). The ResultsNormalizer takes care of adding a label 'DFT' or 'GW' in the method…",
    )

XSResults._m_definition.cls = XSResults
