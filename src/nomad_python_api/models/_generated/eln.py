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
from . import data as _data
from . import metainfo_common as _metainfo_common


class AnnotatedFile(_data.ArchiveSection):
    """A Section for storing an annotated file"""

    __slots__ = ()
    description: str
    file: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.AnnotatedFile",
        {"description": Q("description", "str", description="A quantity for storing the annotation."),
        "file": Q("file", "str", description="Single workflow files.")},
        {},
        "A Section for storing an annotated file",
    )

AnnotatedFile._m_definition.cls = AnnotatedFile


class BasicAnalysisResult(_basesections.AnalysisResult):
    """A basic section for describing the result of an analysis."""

    __slots__ = ()
    result: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.BasicAnalysisResult",
        {"result": Q("result", "str")},
        {},
        "A basic section for describing the result of an analysis.",
    )

BasicAnalysisResult._m_definition.cls = BasicAnalysisResult


class ElnBaseSection(_data.ArchiveSection):
    """A generic abstract base section for ELNs that provides a few commonly used properties. If you inherit from this section, but do not need some quantities, list those quantities in the `eln.hide` annotation of your inheriting section…"""

    __slots__ = ()
    datetime: datetime
    description: str
    lab_id: str
    name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnBaseSection",
        {"datetime": Q("datetime", "datetime", description="The date and time associated with this section."),
        "description": Q("description", "str", description="Any information that cannot be captured in the other fields."),
        "lab_id": Q("lab_id", "str", description="An ID string that is unique at least for the lab that produced this data."),
        "name": Q("name", "str", description="A short human readable and descriptive name.")},
        {},
        "A generic abstract base section for ELNs that provides a few commonly used properties. If you inherit from this section, but do not need some quantities, list those quantities in the `eln.hide` annotation of your inheriting section…",
    )

ElnBaseSection._m_definition.cls = ElnBaseSection


class BasicEln(ElnBaseSection, _data.EntryData):
    """The most basic ELN to instantiate."""

    __slots__ = ()
    tags: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.BasicEln",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {},
        "The most basic ELN to instantiate.",
    )

BasicEln._m_definition.cls = BasicEln


class BasicMeasurementResult(_basesections.MeasurementResult):
    """A basic section for describing the result of a measurement."""

    __slots__ = ()
    result: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.BasicMeasurementResult",
        {"result": Q("result", "str")},
        {},
        "A basic section for describing the result of a measurement.",
    )

BasicMeasurementResult._m_definition.cls = BasicMeasurementResult


class CASExperimentalProperty(Section):
    """A section for experimental properties retrieved from the CAS API."""

    __slots__ = ()
    name: str
    property: str
    sourceNumber: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.CASExperimentalProperty",
        {"name": Q("name", "str", description="CAS experimental property name."),
        "property": Q("property", "str", description="CAS experimental property."),
        "sourceNumber": Q("sourceNumber", "str", description="CAS experimental property source.")},
        {},
        "A section for experimental properties retrieved from the CAS API.",
    )

CASExperimentalProperty._m_definition.cls = CASExperimentalProperty


class CASPropertyCitation(Section):
    """A section for citations of the experimental properties retrieved from the CAS API."""

    __slots__ = ()
    docUri: str
    source: str
    sourceNumber: int
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.CASPropertyCitation",
        {"docUri": Q("docUri", "str", description="CAS property citation document uri."),
        "source": Q("source", "str", description="CAS property citation source."),
        "sourceNumber": Q("sourceNumber", "int")},
        {},
        "A section for citations of the experimental properties retrieved from the CAS API.",
    )

CASPropertyCitation._m_definition.cls = CASPropertyCitation


class ElnWithFormulaBaseSection(ElnBaseSection):
    """A generic abstract base section for ELNs that provides a few commonly used for items with a chemical formula, e.g. chemicals or samples."""

    __slots__ = ()
    chemical_formula: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnWithFormulaBaseSection",
        {"chemical_formula": Q("chemical_formula", "str", description="The chemical formula. This will be used directly and indirectly in the search. The formula will be used itself as well as the extracted chemical elements.")},
        {},
        "A generic abstract base section for ELNs that provides a few commonly used for items with a chemical formula, e.g. chemicals or samples.",
    )

ElnWithFormulaBaseSection._m_definition.cls = ElnWithFormulaBaseSection


class Chemical(ElnWithFormulaBaseSection):
    """A ELN base section that can be used for chemicals."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.Chemical",
        {},
        {},
        "A ELN base section that can be used for chemicals.",
    )

Chemical._m_definition.cls = Chemical


class ELNAnalysis(_basesections.Analysis, _data.EntryData):
    """A basic electronic lab notebook for an analysis activity."""

    __slots__ = ()
    tags: list[str]
    analysis_identifiers: Section
    outputs: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNAnalysis",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"analysis_identifiers": S("analysis_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False),
        "outputs": S("outputs", "nomad.datamodel.metainfo.eln.BasicAnalysisResult", True)},
        "A basic electronic lab notebook for an analysis activity.",
    )

ELNAnalysis._m_definition.cls = ELNAnalysis


class ELNCollection(_basesections.Collection, _data.EntryData):
    """A basic electronic lab notebook for a collection of entities."""

    __slots__ = ()
    tags: list[str]
    collection_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNCollection",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"collection_identifiers": S("collection_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a collection of entities.",
    )

ELNCollection._m_definition.cls = ELNCollection


class ELNExperiment(_basesections.Experiment, _data.EntryData):
    """A basic electronic lab notebook for a collection of activities."""

    __slots__ = ()
    tags: list[str]
    experiment_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNExperiment",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"experiment_identifiers": S("experiment_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a collection of activities.",
    )

ELNExperiment._m_definition.cls = ELNExperiment


class ELNInstrument(_basesections.Instrument, _data.EntryData):
    """A basic electronic lab notebook for a generic instrument."""

    __slots__ = ()
    tags: list[str]
    instrument_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNInstrument",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"instrument_identifiers": S("instrument_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a generic instrument.",
    )

ELNInstrument._m_definition.cls = ELNInstrument


class ELNMeasurement(_basesections.Measurement, _data.EntryData):
    """A basic electronic lab notebook for a measurement activity."""

    __slots__ = ()
    tags: list[str]
    measurement_identifiers: Section
    results: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNMeasurement",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"measurement_identifiers": S("measurement_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False),
        "results": S("results", "nomad.datamodel.metainfo.eln.BasicMeasurementResult", True)},
        "A basic electronic lab notebook for a measurement activity.",
    )

ELNMeasurement._m_definition.cls = ELNMeasurement


class ELNProcess(_basesections.Process, _data.EntryData):
    """A basic electronic lab notebook for a material processing activity."""

    __slots__ = ()
    tags: list[str]
    process_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNProcess",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"process_identifiers": S("process_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a material processing activity.",
    )

ELNProcess._m_definition.cls = ELNProcess


class ELNSample(_basesections.CompositeSystem, _data.EntryData):
    """A basic electronic lab notebook for a generic sample."""

    __slots__ = ()
    tags: list[str]
    sample_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNSample",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"sample_identifiers": S("sample_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a generic sample.",
    )

ELNSample._m_definition.cls = ELNSample


class ELNSubstance(_basesections.PureSubstance, _data.EntryData):
    """A basic electronic lab notebook for a generic sample."""

    __slots__ = ()
    tags: list[str]
    substance_identifiers: Section
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ELNSubstance",
        {"tags": Q("tags", "str", shape=('*',), description="Add a tag that can be used for search.")},
        {"substance_identifiers": S("substance_identifiers", "nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers", False)},
        "A basic electronic lab notebook for a generic sample.",
    )

ELNSubstance._m_definition.cls = ELNSubstance


class ElnFileManager(ElnBaseSection, _data.EntryData):
    """Define a section for storing files"""

    __slots__ = ()
    Files: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnFileManager",
        {},
        {"Files": S("Files", "nomad.datamodel.metainfo.eln.AnnotatedFile", True)},
        "Define a section for storing files",
    )

ElnFileManager._m_definition.cls = ElnFileManager


class ElnParserRawFile(_data.EntryData):
    """An entry data section that is used to index a raw file with an associated ELN entry. This section (and any of its subsections) should not contain ELN annotations. If you need ELN annotations, you should create an `ElnParserSection` and…"""

    __slots__ = ()
    data_type: str
    eln: ArchiveReference
    file_ending: str
    file_size: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnParserRawFile",
        {"data_type": Q("data_type", "str", description="The type of the data contained in the raw file, e.g. X-Ray Diffraction."),
        "eln": Q("eln", "reference", description="An ELN section that is used to annotate the raw file."),
        "file_ending": Q("file_ending", "str", description="The file ending of the raw file, e.g. .txt, .csv, .hdf5."),
        "file_size": Q("file_size", "float", unit="byte", description="The size of the raw file in bytes.")},
        {},
        "An entry data section that is used to index a raw file with an associated ELN entry. This section (and any of its subsections) should not contain ELN annotations. If you need ELN annotations, you should create an `ElnParserSection` and…",
    )

ElnParserRawFile._m_definition.cls = ElnParserRawFile


class ElnParserSection(_basesections.BaseSection, _data.EntryData):
    """An electronic lab notebook section that is used to annotate data from a raw file."""

    __slots__ = ()
    data_file: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnParserSection",
        {"data_file": Q("data_file", "str")},
        {},
        "An electronic lab notebook section that is used to annotate data from a raw file.",
    )

ElnParserSection._m_definition.cls = ElnParserSection


class ElnWithStructureFile(_data.ArchiveSection):
    """A base section for for parsing crystal structure files, e.g. `.cif`, and populating the Material section in Results."""

    __slots__ = ()
    structure_file: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.ElnWithStructureFile",
        {"structure_file": Q("structure_file", "str", description="The structure file.")},
        {},
        "A base section for for parsing crystal structure files, e.g. `.cif`, and populating the Material section in Results.",
    )

ElnWithStructureFile._m_definition.cls = ElnWithStructureFile


class Sample(ElnWithFormulaBaseSection):
    """A ELN base section that can be used for samples."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.Sample",
        {},
        {},
        "A ELN base section that can be used for samples.",
    )

Sample._m_definition.cls = Sample


class SampleID(_data.ArchiveSection):
    """A base section that can be used for sample IDs. If the `sample_owner`, `sample_short_name`, `institute`, and `creation_datetime` quantities are provided, the sample_id will be automatically created as a combination of these four quantities."""

    __slots__ = ()
    creation_datetime: datetime
    institute: str
    sample_id: str
    sample_owner: str
    sample_short_name: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SampleID",
        {"creation_datetime": Q("creation_datetime", "datetime", description="Creation date of the sample."),
        "institute": Q("institute", "str", description="Alias/short name of the home institute of the owner, i.e. *HZB*."),
        "sample_id": Q("sample_id", "str", description="Full sample id. Ideally a human readable sample id convention, which is simple, understandable and still having chances of becoming unique. If the `sample_owner`, `sample_short_name`, `ìnstitute`, and `creation_datetime` are provided,…"),
        "sample_owner": Q("sample_owner", "str", description="Name or alias of the process operator, e.g. jmp"),
        "sample_short_name": Q("sample_short_name", "str", description="A short name of the sample (the identifier scribed on the smaple, or in the sample container), e.g. 4001-8, YAG-2-34. This is to be managed and decided internally by the labs, although we recomend to avoid the following characters on…")},
        {},
        "A base section that can be used for sample IDs. If the `sample_owner`, `sample_short_name`, `institute`, and `creation_datetime` quantities are provided, the sample_id will be automatically created as a combination of these four quantities.",
    )

SampleID._m_definition.cls = SampleID


class SolarCellBaseSectionWithOptoelectronicProperties(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellBaseSectionWithOptoelectronicProperties``."""

    __slots__ = ()
    bandgap: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellBaseSectionWithOptoelectronicProperties",
        {"bandgap": Q("bandgap", "float", unit="electron_volt", description="The bandgap of the solar cell.")},
        {},
        "",
    )

SolarCellBaseSectionWithOptoelectronicProperties._m_definition.cls = SolarCellBaseSectionWithOptoelectronicProperties


class SolarCellDefinition(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellDefinition``."""

    __slots__ = ()
    architecture: str
    solar_cell_area: Quantity
    stack_sequence: list[str]
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellDefinition",
        {"architecture": Q("architecture", "str", description="The cell architecture with respect to the direction of current flow and the order in which layers are deposited. The two most common are nip (also referred to as normal) and pin (also referred to as inverted) but there are also a few…"),
        "solar_cell_area": Q("solar_cell_area", "float", unit="centimeter ** 2", description="The total cell area in cm^2. The total area is defined as the area that would provide photovoltaic performance."),
        "stack_sequence": Q("stack_sequence", "str", shape=('*',), description="The stack sequence describing the cell. Use the following formatting guidelines - Start with the substrate to the left and list the materials in each layer of the device - If two materials, e.g. A and B, are mixed in one layer, list the…")},
        {},
        "",
    )

SolarCellDefinition._m_definition.cls = SolarCellDefinition


class SolarCellEQE(_metainfo_common.PlotSection):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellEQE``."""

    __slots__ = ()
    bandgap_eqe: Quantity
    eqe_array: list[float]
    eqe_data_file: str
    header_lines: int
    integrated_j0rad: Quantity
    integrated_jsc: Quantity
    light_bias: Quantity
    n_raw_values: int
    n_values: int
    photon_energy_array: Quantity
    raw_eqe_array: list[float]
    raw_photon_energy_array: Quantity
    raw_wavelength_array: Quantity
    urbach_energy: Quantity
    urbach_energy_fit_std_dev: Quantity
    voc_rad: Quantity
    wavelength_array: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellEQE",
        {"bandgap_eqe": Q("bandgap_eqe", "float", unit="electron_volt", description="Bandgap derived from the EQE spectrum."),
        "eqe_array": Q("eqe_array", "float", shape=('n_values',), description="EQE array of the spectrum"),
        "eqe_data_file": Q("eqe_data_file", "str", description="Drop here your eqe file and click save for processing."),
        "header_lines": Q("header_lines", "int", description="Number of header lines in the file. Edit in case your file has a header."),
        "integrated_j0rad": Q("integrated_j0rad", "float", unit="milliampere / centimeter ** 2", description="The integrated $J_{0, Rad}$ derived from the EQE data."),
        "integrated_jsc": Q("integrated_jsc", "float", unit="milliampere / centimeter ** 2", description="The integrated short circuit current density $J_{SC}$ from the product of the EQE spectrum with the *AM 1.5G* sun spectrum."),
        "light_bias": Q("light_bias", "float", unit="milliwatt / centimeter ** 2", description="The light intensity of any bias light during the EQE measurement."),
        "n_raw_values": Q("n_raw_values", "int"),
        "n_values": Q("n_values", "int"),
        "photon_energy_array": Q("photon_energy_array", "float", unit="electron_volt", shape=('n_values',), description="Interpolated/extrapolated photon energy array with a *E<sub>u</sub>* of the eqe spectrum"),
        "raw_eqe_array": Q("raw_eqe_array", "float", shape=('n_raw_values',), description="EQE array of the spectrum"),
        "raw_photon_energy_array": Q("raw_photon_energy_array", "float", unit="electron_volt", shape=('n_raw_values',), description="Raw Photon energy array of the eqe spectrum"),
        "raw_wavelength_array": Q("raw_wavelength_array", "float", unit="nanometer", shape=('n_raw_values',), description="Raw wavelength array of the eqe spectrum"),
        "urbach_energy": Q("urbach_energy", "float", unit="electron_volt", description="Urbach energy fitted from the eqe in eV."),
        "urbach_energy_fit_std_dev": Q("urbach_energy_fit_std_dev", "float", unit="electron_volt", description="Standard deviation of the fitted Urbach energy parameter from the eqe in eV."),
        "voc_rad": Q("voc_rad", "float", unit="volt", description="Radiative $V_{OC}$ derived from the EQE data in V."),
        "wavelength_array": Q("wavelength_array", "float", unit="nanometer", shape=('n_values',), description="Interpolated/extrapolated wavelength array with *E<sub>u</sub>* of the eqe spectrum")},
        {},
        "",
    )

SolarCellEQE._m_definition.cls = SolarCellEQE


class SolarCellJV(_metainfo_common.PlotSection):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellJV``."""

    __slots__ = ()
    certification_institute: str
    certified_values: bool
    current_density_at_maximun_power_point: Quantity
    data_file: str
    efficiency: float
    fill_factor: float
    light_intensity: Quantity
    n_values: int
    open_circuit_voltage: Quantity
    potential_at_maximum_power_point: Quantity
    series_resistance: Quantity
    short_circuit_current_density: Quantity
    shunt_resistance: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellJV",
        {"certification_institute": Q("certification_institute", "str", description="The name of the certification institute that has measured the certified device. Example: Newport NIM, National Institute of Metrology of China KIER, Korea Institute of Energy Research"),
        "certified_values": Q("certified_values", "bool", description="TRUE if the IV data is measured by an independent and certification institute. If your solar simulator is calibrated by a calibrated reference diode, that does not count as a certified result."),
        "current_density_at_maximun_power_point": Q("current_density_at_maximun_power_point", "float", unit="milliampere / centimeter ** 2", description="The current density at the maximum power point, *Jmp*."),
        "data_file": Q("data_file", "str"),
        "efficiency": Q("efficiency", "float", description="Power conversion efficiency."),
        "fill_factor": Q("fill_factor", "float", description="Fill factor."),
        "light_intensity": Q("light_intensity", "float", unit="milliwatt / centimeter ** 2", description="The light intensity during the IV measurement - If there are uncertainties, only state the best estimate, e.g. write 100 and not 90-100. - Standard AM 1.5 illumination correspond to 100 mW/cm2 - If you need to convert from illumination…"),
        "n_values": Q("n_values", "int"),
        "open_circuit_voltage": Q("open_circuit_voltage", "float", unit="volt", description="Open circuit voltage."),
        "potential_at_maximum_power_point": Q("potential_at_maximum_power_point", "float", unit="volt", description="The potential at the maximum power point, Vmp."),
        "series_resistance": Q("series_resistance", "float", unit="centimeter ** 2 * ohm", description="The series resistance as extracted from the *J-V* curve."),
        "short_circuit_current_density": Q("short_circuit_current_density", "float", unit="milliampere / centimeter ** 2", description="Short circuit current density."),
        "shunt_resistance": Q("shunt_resistance", "float", unit="centimeter ** 2 * ohm", description="The shunt resistance as extracted from the *J-V* curve.")},
        {},
        "",
    )

SolarCellJV._m_definition.cls = SolarCellJV


class SolarCellJVCurve(SolarCellJV):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellJVCurve``."""

    __slots__ = ()
    cell_name: str
    current_density: Quantity
    voltage: Quantity
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellJVCurve",
        {"cell_name": Q("cell_name", "str", description="Cell identification name."),
        "current_density": Q("current_density", "float", unit="milliampere / centimeter ** 2", shape=('n_values',), description="Current density array of the *JV* curve."),
        "voltage": Q("voltage", "float", unit="volt", shape=('n_values',), description="Voltage array of the of the *JV* curve.")},
        {},
        "",
    )

SolarCellJVCurve._m_definition.cls = SolarCellJVCurve


class SolarCellLayer(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.metainfo.eln.SolarCellLayer``."""

    __slots__ = ()
    layer_name: list[str]
    layer_thickness: Quantity
    solar_cell_layer_type: str
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.SolarCellLayer",
        {"layer_name": Q("layer_name", "str", shape=('0..*',), description="The name of the layer."),
        "layer_thickness": Q("layer_thickness", "float", unit="nanometer", description="The thickness of the layer in nm."),
        "solar_cell_layer_type": Q("solar_cell_layer_type", "str", description="type of the layer")},
        {},
        "",
    )

SolarCellLayer._m_definition.cls = SolarCellLayer


class Substance(_basesections.System):
    """A base section for any substance defined in the ELN."""

    __slots__ = ()
    canonical_smile: str
    cas_name: str
    cas_number: str
    cas_synonyms: list[str]
    cas_uri: str
    description: str
    image: str
    inchi: str
    inchi_key: str
    lab_id: str
    molecular_formula: str
    molecular_mass: Quantity
    name: str
    smile: str
    cas_experimental_properties: SectionList
    cas_property_citations: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.Substance",
        {"canonical_smile": Q("canonical_smile", "str", description="CAS canonical smile."),
        "cas_name": Q("cas_name", "str", description="CAS name."),
        "cas_number": Q("cas_number", "str", description="CAS number."),
        "cas_synonyms": Q("cas_synonyms", "str", shape=('*',), description="CAS synonyms."),
        "cas_uri": Q("cas_uri", "str", description="CAS uri"),
        "description": Q("description", "str", description="A field for adding additional information about the substance that is not captured by the other quantities and subsections."),
        "image": Q("image", "str", description="CAS image."),
        "inchi": Q("inchi", "str", description="CAS inchi."),
        "inchi_key": Q("inchi_key", "str", description="CAS inchi key."),
        "lab_id": Q("lab_id", "str", description="A human readable substance ID that is at least unique for the lab."),
        "molecular_formula": Q("molecular_formula", "str", description="CAS molecular formula."),
        "molecular_mass": Q("molecular_mass", "float", unit="dalton", description="CAS molecular mass."),
        "name": Q("name", "str", description="The name of the substance entry."),
        "smile": Q("smile", "str", description="CAS smile.")},
        {"cas_experimental_properties": S("cas_experimental_properties", "nomad.datamodel.metainfo.eln.CASExperimentalProperty", True),
        "cas_property_citations": S("cas_property_citations", "nomad.datamodel.metainfo.eln.CASPropertyCitation", True)},
        "A base section for any substance defined in the ELN.",
    )

Substance._m_definition.cls = Substance


class User(Section):
    """NOMAD section ``nomad.datamodel.metainfo.eln.User``."""

    __slots__ = ()
    user: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.eln.User",
        {"user": Q("user", "reference", description="The corresponding user for the activity.")},
        {},
        "",
    )

User._m_definition.cls = User
