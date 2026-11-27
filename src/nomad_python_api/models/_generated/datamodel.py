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


class Environment(Section):
    """Environments allow to manage many metainfo packages and quickly access all definitions. Environments provide a name-table for large-sets of metainfo definitions that span multiple packages. It provides various functions to resolve…"""

    __slots__ = ()
    packages: SectionList
    _m_definition = D(
        "nomad.datamodel.Environment",
        {},
        {"packages": S("packages", "nomad.metainfo.metainfo.Package", True)},
        "Environments allow to manage many metainfo packages and quickly access all definitions. Environments provide a name-table for large-sets of metainfo definitions that span multiple packages. It provides various functions to resolve…",
    )

Environment._m_definition.cls = Environment


class CompatibleSectionDef(Section):
    """A directly used section definition or one of its recursive base sections."""

    __slots__ = ()
    definition_id: str
    definition_qualified_name: str
    used_directly: bool
    _m_definition = D(
        "nomad.datamodel.datamodel.CompatibleSectionDef",
        {"definition_id": Q("definition_id", "str", description="The definition id of the compatible section."),
        "definition_qualified_name": Q("definition_qualified_name", "str", description="The qualified name of the compatible section."),
        "used_directly": Q("used_directly", "bool", description="If the compatible section is directly used as base section.")},
        {},
        "A directly used section definition or one of its recursive base sections.",
    )

CompatibleSectionDef._m_definition.cls = CompatibleSectionDef


class Dataset(Section):
    """A Dataset is attached to one or many entries to form a set of data."""

    __slots__ = ()
    dataset_create_time: datetime
    dataset_id: str
    dataset_modified_time: datetime
    dataset_name: str
    dataset_type: str
    doi: str
    entries: list[str]
    pid: str
    query: dict[str, Any]
    user_id: str
    _m_definition = D(
        "nomad.datamodel.datamodel.Dataset",
        {"dataset_create_time": Q("dataset_create_time", "datetime", description="The date when the dataset was first created."),
        "dataset_id": Q("dataset_id", "str", description="The unique identifier for this dataset as a string. It should be a randomly generated UUID, similar to other nomad ids."),
        "dataset_modified_time": Q("dataset_modified_time", "datetime", description="The date when the dataset was last modified. An owned dataset can only be extended after a DOI was assigned. A foreign dataset cannot be changed once a DOI was assigned."),
        "dataset_name": Q("dataset_name", "str", description="The human-readable name of the dataset as string. The dataset name must be unique for the user."),
        "dataset_type": Q("dataset_type", "enum", values=('foreign', 'owned'), description="The type determined if a dataset is owned, i.e. was created by the authors of the contained entries; or if a dataset is foreign, i.e. it was created by someone not necessarily related to the entries."),
        "doi": Q("doi", "str", description="The optional Document Object Identifier (DOI) associated with this dataset. Nomad can register DOIs that link back to the respective representation of the dataset in the nomad UI. This quantity holds the string representation of this…"),
        "entries": Q("entries", "str", shape=('*',)),
        "pid": Q("pid", "str", description="The original NOMAD CoE Repository dataset PID. Old DOIs still reference datasets based on this id. Is not used for new datasets."),
        "query": Q("query", "json"),
        "user_id": Q("user_id", "str", description="The unique user_id of the owner and creator of this dataset. The owner must not change after creation.")},
        {},
        "A Dataset is attached to one or many entries to form a set of data.",
    )

Dataset._m_definition.cls = Dataset


class EntryArchive(_data.ArchiveSection):
    """NOMAD section ``nomad.datamodel.datamodel.EntryArchive``."""

    __slots__ = ()
    entry_id: str
    processing_logs: list[Any]
    data: Section
    definitions: Section
    measurement: SectionList
    metadata: EntryMetadata
    results: Section
    run: SectionList
    tabular_tree: Section
    workflow: SectionList
    workflow2: Section
    _m_definition = D(
        "nomad.datamodel.datamodel.EntryArchive",
        {"entry_id": Q("entry_id", "str", description="The unique primary id for this entry."),
        "processing_logs": Q("processing_logs", "other", shape=('0..*',), description="The processing logs for this entry as a list of structlog entries.")},
        {"data": S("data", "nomad.datamodel.data.EntryData", False),
        "definitions": S("definitions", "nomad.metainfo.metainfo.Package", False),
        "measurement": S("measurement", "nomad.datamodel.metainfo.measurements.Measurement", True),
        "metadata": S("metadata", "nomad.datamodel.datamodel.EntryMetadata", False),
        "results": S("results", "nomad.datamodel.results.Results", False),
        "run": S("run", "runschema.run.Run", True),
        "tabular_tree": S("tabular_tree", "nomad.datamodel.metainfo.tabulartree.TabularTree", False),
        "workflow": S("workflow", "nomad.datamodel.metainfo.simulation.legacy_workflows.Workflow", True),
        "workflow2": S("workflow2", "nomad.datamodel.metainfo.workflow.Workflow", False)},
        "",
    )

EntryArchive._m_definition.cls = EntryArchive


class EntryArchiveReference(Section):
    """NOMAD section ``nomad.datamodel.datamodel.EntryArchiveReference``."""

    __slots__ = ()
    source_name: str
    source_path: str
    source_quantity: str
    target_entry_id: str
    target_mainfile: str
    target_name: str
    target_path: str
    target_reference: str
    target_upload_id: str
    _m_definition = D(
        "nomad.datamodel.datamodel.EntryArchiveReference",
        {"source_name": Q("source_name", "str", description="The name of the source (self) quantity/section in its archive."),
        "source_path": Q("source_path", "str", description="The path of the source (self) quantity/section in its archive."),
        "source_quantity": Q("source_quantity", "str", description="A reference to the quantity definition that defines the reference"),
        "target_entry_id": Q("target_entry_id", "str", description="The id of the entry containing the target."),
        "target_mainfile": Q("target_mainfile", "str", description="The mainfile of the entry containing the target."),
        "target_name": Q("target_name", "str", description="The name of the target quantity/section."),
        "target_path": Q("target_path", "str", description="The path of the target quantity/section in its archive."),
        "target_reference": Q("target_reference", "str", description="The full url like reference of the the target."),
        "target_upload_id": Q("target_upload_id", "str", description="The id of the upload containing the target.")},
        {},
        "",
    )

EntryArchiveReference._m_definition.cls = EntryArchiveReference


class EntryMetadata(Section):
    """NOMAD section ``nomad.datamodel.datamodel.EntryMetadata``."""

    __slots__ = ()
    authors: list[ArchiveReference]
    calc_id: str
    coauthor_groups: list[str]
    coauthors: list[ArchiveReference]
    comment: str
    datasets: list[ArchiveReference]
    description: str
    domain: str
    embargo_length: int
    entry_coauthors: list[ArchiveReference]
    entry_create_time: datetime
    entry_hash: str
    entry_id: str
    entry_name: str
    entry_type: str
    external_db: str
    external_id: str
    files: list[str]
    last_edit_time: datetime
    last_processing_time: datetime
    license: str
    main_author: ArchiveReference
    mainfile: str
    mainfile_key: str
    n_quantities: int
    nomad_commit: str
    nomad_distro_commit_url: str
    nomad_version: str
    origin: str
    parser_name: str
    pid: str
    process_status: str
    processed: bool
    processing_errors: list[str]
    publish_time: datetime
    published: bool
    quantities: list[str]
    raw_id: str
    readonly: bool
    references: list[str]
    reviewer_groups: list[str]
    reviewers: list[ArchiveReference]
    sections: list[str]
    text_search_contents: list[str]
    upload_create_time: datetime
    upload_id: str
    upload_name: str
    viewer_groups: list[str]
    viewers: list[ArchiveReference]
    with_embargo: bool
    writer_groups: list[str]
    writers: list[ArchiveReference]
    entry_references: SectionList
    entry_timestamp: RFC3161Timestamp
    optimade: OptimadeEntry
    search_quantities: SectionList
    section_defs: SectionList
    source_files: SectionList
    _m_definition = D(
        "nomad.datamodel.datamodel.EntryMetadata",
        {"authors": Q("authors", "reference", shape=('0..*',), description="All authors (main author and co-authors)"),
        "calc_id": Q("calc_id", "str", description="Legacy field name, use `entry_id` instead."),
        "coauthor_groups": Q("coauthor_groups", "str", shape=('0..*',), description="A list of co-author groups for the whole upload, cf. `coauthors`."),
        "coauthors": Q("coauthors", "reference", shape=('0..*',), description="A user provided list of co-authors for the whole upload. These can view and edit the upload when in staging, and view it also if it is embargoed."),
        "comment": Q("comment", "str", description="A user provided comment for this entry"),
        "datasets": Q("datasets", "reference", shape=('0..*',), description="A list of user curated datasets this entry belongs to."),
        "description": Q("description", "str", description="Further information about the upload."),
        "domain": Q("domain", "enum", values=('dft', 'ems', 'nexus'), description="The material science domain"),
        "embargo_length": Q("embargo_length", "int", description="The length of the requested embargo period, in months"),
        "entry_coauthors": Q("entry_coauthors", "reference", shape=('0..*',), description="A user provided list of co-authors specific for this entry. This is a legacy field, for new uploads, coauthors should be specified on the upload level only."),
        "entry_create_time": Q("entry_create_time", "datetime", description="The date and time when the entry was created in nomad"),
        "entry_hash": Q("entry_hash", "str", description="A raw file content based checksum/hash"),
        "entry_id": Q("entry_id", "str", description="A persistent and globally unique identifier for the entry"),
        "entry_name": Q("entry_name", "str", description="A brief human readable name for the entry."),
        "entry_type": Q("entry_type", "str", description="The main schema definition. This is the name of the section used for data."),
        "external_db": Q("external_db", "enum", values=('AFLOW', 'CatTestHub', 'Catalyst Acquisition by Data Sharing (CADS)', 'EELS Data Base', 'Kyoto Phonopy Database', 'Materials Project', 'OQMD', 'Open Catalyst Project', 'The Perovskite Database Project'), description="The repository or external database where the original data resides"),
        "external_id": Q("external_id", "str", description="A user provided external id. Usually the id for an entry in an external database where the data was imported from."),
        "files": Q("files", "str", shape=('0..*',), description="The paths to the files within the upload that belong to this entry. All files within the same directory as the entry's mainfile are considered the auxiliary files that belong to the entry."),
        "last_edit_time": Q("last_edit_time", "datetime", description="The date and time the user metadata was last edited."),
        "last_processing_time": Q("last_processing_time", "datetime", description="The date and time of the last processing."),
        "license": Q("license", "str", description="A short license description (e.g. CC BY 4.0), that refers to the license of this entry."),
        "main_author": Q("main_author", "reference", description="The main author of the entry"),
        "mainfile": Q("mainfile", "str", description="The path to the mainfile from the root directory of the uploaded files"),
        "mainfile_key": Q("mainfile_key", "str", description="Key used to differentiate between different *child entries* of an entry. For parent entries and entries that do not have any children, the value should be empty."),
        "n_quantities": Q("n_quantities", "int", description="Number of metainfo quantities parsed from the entry."),
        "nomad_commit": Q("nomad_commit", "str", description="The NOMAD commit used for the last processing"),
        "nomad_distro_commit_url": Q("nomad_distro_commit_url", "str", description="The NOMAD distro commit url used for the last processing"),
        "nomad_version": Q("nomad_version", "str", description="The NOMAD version used for the last processing"),
        "origin": Q("origin", "str", description="A short human readable description of the entries origin. Usually it is the handle of an external database/repository or the name of the main author."),
        "parser_name": Q("parser_name", "str", description="The NOMAD parser used for the last processing"),
        "pid": Q("pid", "str", description="The unique, sequentially enumerated, integer PID that was used in the legacy NOMAD CoE. It allows to resolve URLs of the old NOMAD CoE Repository."),
        "process_status": Q("process_status", "enum", values=('DELETED', 'FAILURE', 'PENDING', 'READY', 'RUNNING', 'SUCCESS', 'WAITING_FOR_RESULT'), description="The status of the current or last completed processing step."),
        "processed": Q("processed", "bool", description="Indicates that the entry is successfully processed."),
        "processing_errors": Q("processing_errors", "str", shape=('*',), description="Errors that occurred during processing"),
        "publish_time": Q("publish_time", "datetime", description="The date and time when the upload was published in nomad"),
        "published": Q("published", "bool", description="Indicates if the entry is published"),
        "quantities": Q("quantities", "str", shape=('0..*',), description="All quantities that are used by this entry."),
        "raw_id": Q("raw_id", "str", description="The code specific identifier extracted from the entry's raw files by the parser, if supported."),
        "readonly": Q("readonly", "bool", description="Indicates if the entry shall not be edited manually"),
        "references": Q("references", "str", shape=('0..*',), description="User provided references (URLs) for this entry"),
        "reviewer_groups": Q("reviewer_groups", "str", shape=('0..*',), description="A list of reviewer groups, cf. `reviewers`."),
        "reviewers": Q("reviewers", "reference", shape=('0..*',), description="A user provided list of reviewers. Reviewers can see the whole upload, also if it is unpublished or embargoed"),
        "sections": Q("sections", "str", shape=('*',), description="All sections that are present in this entry. This field is deprecated and will be removed."),
        "text_search_contents": Q("text_search_contents", "str", shape=('*',), description="Contains text contents that should be considered when doing free text queries for entries."),
        "upload_create_time": Q("upload_create_time", "datetime", description="The date and time when the upload was created in nomad"),
        "upload_id": Q("upload_id", "str", description="The persistent and globally unique identifier for the upload of the entry"),
        "upload_name": Q("upload_name", "str", description="The user provided upload name"),
        "viewer_groups": Q("viewer_groups", "str", shape=('0..*',), description="Groups with read access (= coauthor groups + reviewer groups)."),
        "viewers": Q("viewers", "reference", shape=('0..*',), description="All viewers (main author, upload coauthors, and reviewers)"),
        "with_embargo": Q("with_embargo", "bool", description="Indicated if this entry is under an embargo"),
        "writer_groups": Q("writer_groups", "str", shape=('0..*',), description="Groups with write access (= coauthor groups)."),
        "writers": Q("writers", "reference", shape=('0..*',), description="All writers (main author, upload coauthors)")},
        {"entry_references": S("entry_references", "nomad.datamodel.datamodel.EntryArchiveReference", True),
        "entry_timestamp": S("entry_timestamp", "nomad.datamodel.datamodel.RFC3161Timestamp", False),
        "optimade": S("optimade", "nomad.datamodel.optimade.OptimadeEntry", False),
        "search_quantities": S("search_quantities", "nomad.datamodel.datamodel.SearchableQuantity", True),
        "section_defs": S("section_defs", "nomad.datamodel.datamodel.CompatibleSectionDef", True),
        "source_files": S("source_files", "nomad.datamodel.datamodel.SourceFile", True)},
        "",
    )

EntryMetadata._m_definition.cls = EntryMetadata


class ParsedBlock(Section):
    """A half-open UTF-8 byte range consumed by a text parser in one raw file."""

    __slots__ = ()
    depth: int
    end: int
    quantity_name: str
    start: int
    _m_definition = D(
        "nomad.datamodel.datamodel.ParsedBlock",
        {"depth": Q("depth", "int", description="Optional nesting depth of this block."),
        "end": Q("end", "int", description="Exclusive UTF-8 byte offset in the source file."),
        "quantity_name": Q("quantity_name", "str", description="Optional stable parser quantity identifier."),
        "start": Q("start", "int", description="Inclusive, zero-based UTF-8 byte offset in the source file.")},
        {},
        "A half-open UTF-8 byte range consumed by a text parser in one raw file.",
    )

ParsedBlock._m_definition.cls = ParsedBlock


class RFC3161Timestamp(Section):
    """NOMAD section ``nomad.datamodel.datamodel.RFC3161Timestamp``."""

    __slots__ = ()
    timestamp: datetime
    token: str
    token_seed: str
    tsa_server: str
    _m_definition = D(
        "nomad.datamodel.datamodel.RFC3161Timestamp",
        {"timestamp": Q("timestamp", "datetime", description="The RFC3161 timestamp."),
        "token": Q("token", "str", description="The token returned by RFC3161 server."),
        "token_seed": Q("token_seed", "str", description="The entry hash used to get timestamp token."),
        "tsa_server": Q("tsa_server", "str", description="The address of RFC3161 server.")},
        {},
        "",
    )

RFC3161Timestamp._m_definition.cls = RFC3161Timestamp


class SearchableQuantity(Section):
    """NOMAD section ``nomad.datamodel.datamodel.SearchableQuantity``."""

    __slots__ = ()
    bool_value: bool
    datetime_value: datetime
    definition: str
    float_value: float
    id: str
    int_value: int
    path_archive: str
    segments: dict[str, Any]
    str_value: str
    _m_definition = D(
        "nomad.datamodel.datamodel.SearchableQuantity",
        {"bool_value": Q("bool_value", "bool", description="The value mapped as an ES boolean field."),
        "datetime_value": Q("datetime_value", "datetime", description="The value mapped as an ES date field."),
        "definition": Q("definition", "str", description="A reference to the quantity definition."),
        "float_value": Q("float_value", "float", description="The value mapped as an ES double number field."),
        "id": Q("id", "str", description="The full identifier for this quantity that contains the path in the schema + schema name."),
        "int_value": Q("int_value", "int", description="The value mapped as an ES long number field."),
        "path_archive": Q("path_archive", "str", description="Path of the value within the archive. This path also include list indices, e.g. data.section[0].value"),
        "segments": Q("segments", "json", description="Contains the definitions and path for each segment in the search quantity path. For example, if you have a path `data.subsection.value` defined in a custom schema, the stored segments would be:"),
        "str_value": Q("str_value", "str", description="The value mapped as an ES text and keyword field.")},
        {},
        "",
    )

SearchableQuantity._m_definition.cls = SearchableQuantity


class SourceFile(Section):
    """A raw file used by a parser to generate the entry."""

    __slots__ = ()
    file_name: str
    is_mainfile: bool
    parser: str
    parsed_blocks: SectionList
    _m_definition = D(
        "nomad.datamodel.datamodel.SourceFile",
        {"file_name": Q("file_name", "str", description="Path of the raw file, relative to the upload root."),
        "is_mainfile": Q("is_mainfile", "bool", description="Whether this is the entry mainfile."),
        "parser": Q("parser", "str", description="Optional parser identifier.")},
        {"parsed_blocks": S("parsed_blocks", "nomad.datamodel.datamodel.ParsedBlock", True)},
        "A raw file used by a parser to generate the entry.",
    )

SourceFile._m_definition.cls = SourceFile


class OptimadeEntry(Section):
    """NOMAD section ``nomad.datamodel.optimade.OptimadeEntry``."""

    __slots__ = ()
    cartesian_site_positions: Quantity
    chemical_formula_anonymous: str
    chemical_formula_descriptive: str
    chemical_formula_hill: str
    chemical_formula_reduced: str
    dimension_types: list[int]
    elements: list[str]
    elements_ratios: list[float]
    lattice_vectors: Quantity
    nelements: int
    nperiodic_dimensions: int
    nsites: int
    species_at_sites: list[str]
    structure_features: list[str]
    species: SectionList
    _m_definition = D(
        "nomad.datamodel.optimade.OptimadeEntry",
        {"cartesian_site_positions": Q("cartesian_site_positions", "float", unit="angstrom", shape=('nsites', 3), description="Cartesian positions of each site. A site is an atom, a site potentially occupied by an atom, or a placeholder for a virtual mixture of atoms (e.g., in a virtual crystal approximation)."),
        "chemical_formula_anonymous": Q("chemical_formula_anonymous", "str", description="The anonymous formula is the chemical_formula_reduced, but where the elements are instead first ordered by their chemical proportion number, and then, in order left to right, replaced by anonymous symbols A, B, C, ..., Z, Aa, Ba, ...,…"),
        "chemical_formula_descriptive": Q("chemical_formula_descriptive", "str", description="The chemical formula for a structure as a string in a form chosen by the API implementation."),
        "chemical_formula_hill": Q("chemical_formula_hill", "str", description="The chemical formula for a structure in Hill form with element symbols followed by integer chemical proportion numbers. The proportion number MUST be omitted if it is 1."),
        "chemical_formula_reduced": Q("chemical_formula_reduced", "str", description="The reduced chemical formula for a structure as a string with element symbols and integer chemical proportion numbers. The proportion number MUST be omitted if it is 1."),
        "dimension_types": Q("dimension_types", "int", shape=(3,), description="List of three integers. For each of the three directions indicated by the three lattice vectors (see property lattice_vectors). This list indicates if the direction is periodic (value 1) or non-periodic (value 0). Note: the elements in…"),
        "elements": Q("elements", "enum", shape=('1..*',), values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'X', 'Xe', 'Y', 'Yb', 'Zn', 'Zr'), description="Names of the different elements present in the structure."),
        "elements_ratios": Q("elements_ratios", "float", shape=('nelements',), description="Relative proportions of different elements in the structure."),
        "lattice_vectors": Q("lattice_vectors", "float", unit="angstrom", shape=(3, 3), description="The three lattice vectors in Cartesian coordinates, in ångström (Å)."),
        "nelements": Q("nelements", "int", description="Number of different elements in the structure as an integer."),
        "nperiodic_dimensions": Q("nperiodic_dimensions", "int", description="An integer specifying the number of periodic dimensions in the structure, equivalent to the number of non-zero entries in dimension_types."),
        "nsites": Q("nsites", "int", description="An integer specifying the length of the cartesian_site_positions property."),
        "species_at_sites": Q("species_at_sites", "str", shape=('nsites',), description="Name of the species at each site (where values for sites are specified with the same order of the cartesian_site_positions property). The properties of the species are found in the species property."),
        "structure_features": Q("structure_features", "enum", shape=('1..*',), values=('assemblies', 'disorder', 'unknown_positions'), description="A list of strings that flag which special features are used by the structure.")},
        {"species": S("species", "nomad.datamodel.optimade.Species", True)},
        "",
    )

OptimadeEntry._m_definition.cls = OptimadeEntry


class Species(Section):
    """Used to describe the species of the sites of this structure. Species can be pure chemical elements, or virtual-crystal atoms representing a statistical occupation of a given site by multiple chemical elements."""

    __slots__ = ()
    chemical_symbols: list[str]
    concentration: list[float]
    mass: Quantity
    name: str
    original_name: str
    _m_definition = D(
        "nomad.datamodel.optimade.Species",
        {"chemical_symbols": Q("chemical_symbols", "enum", shape=('1..*',), values=('Ac', 'Ag', 'Al', 'Am', 'Ar', 'As', 'At', 'Au', 'B', 'Ba', 'Be', 'Bh', 'Bi', 'Bk', 'Br', 'C', 'Ca', 'Cd', 'Ce', 'Cf', 'Cl', 'Cm', 'Cn', 'Co', 'Cr', 'Cs', 'Cu', 'Db', 'Ds', 'Dy', 'Er', 'Es', 'Eu', 'F', 'Fe', 'Fl', 'Fm', 'Fr', 'Ga', 'Gd', 'Ge', 'H', 'He', 'Hf', 'Hg', 'Ho', 'Hs', 'I', 'In', 'Ir', 'K', 'Kr', 'La', 'Li', 'Lr', 'Lu', 'Lv', 'Mc', 'Md', 'Mg', 'Mn', 'Mo', 'Mt', 'N', 'Na', 'Nb', 'Nd', 'Ne', 'Nh', 'Ni', 'No', 'Np', 'O', 'Og', 'Os', 'P', 'Pa', 'Pb', 'Pd', 'Pm', 'Po', 'Pr', 'Pt', 'Pu', 'Ra', 'Rb', 'Re', 'Rf', 'Rg', 'Rh', 'Rn', 'Ru', 'S', 'Sb', 'Sc', 'Se', 'Sg', 'Si', 'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Tc', 'Te', 'Th', 'Ti', 'Tl', 'Tm', 'Ts', 'U', 'V', 'W', 'X', 'Xe', 'Y', 'Yb', 'Zn', 'Zr', 'vacancy', 'x'), description="A list of strings of all chemical elements composing this species."),
        "concentration": Q("concentration", "float", shape=('1..*',), description="A list of floats, with same length as chemical_symbols. The numbers represent the relative concentration of the corresponding chemical symbol in this species. The numbers SHOULD sum to one. Cases in which the numbers do not sum to one…"),
        "mass": Q("mass", "float", unit="unified_atomic_mass_unit"),
        "name": Q("name", "str", description="The name of the species; the name value MUST be unique in the species list."),
        "original_name": Q("original_name", "str", description="Can be any valid Unicode string, and SHOULD contain (if specified) the name of the species that is used internally in the source database.")},
        {},
        "Used to describe the species of the sites of this structure. Species can be pure chemical elements, or virtual-crystal atoms representing a statistical occupation of a given site by multiple chemical elements.",
    )

Species._m_definition.cls = Species
