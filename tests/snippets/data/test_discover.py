"""CI-tested examples for "Discover what a deployment offers"."""

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:discover_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import A, Dataset, Deployment, Entry, F, Project
    from nomad_python_api.identity import BearerTokenCredential
    from nomad_python_api.models import eln

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:discover_setup]
    with client:
        yield client, A, Dataset, Deployment, Entry, F, Project, eln
    capsys.readouterr()


# ── the deployment ─────────────────────────────────────────────────────────────
def test_deployment(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_deployment]
    deployment = Deployment(client=client)
    print(deployment.describe())
    # --8<-- [end:discover_deployment]
    assert lines(capsys) == [
        'nomad-prod (deployment)',
        '  endpoint  https://nomad-lab.eu/prod/v1/api/v1',
        '  NOMAD     2.0.1',
        '  Oasis     no',
        '  name      nomad-prod',
        '  has       5 parsers, 6 plugins, 3 schema packages, 1 app, 1 code',
        '  Plugins (6)',
        '    electronicparsers                1.1.1   Collection of NOMAD parsers for electronic structure c…',
        '    nomad_external_eln_integrations  0.1.0   3rd Party Integration packages',
        '    runschema                        1.0.5   Run schema plugin for NOMAD.',
        '    simulationworkflowschema         1.0.12  Simulation workflow schema plugin for NOMAD.',
        '    nomad_simulations                0.10.0  A NOMAD plugin for FAIR schemas for simulation data.',
        '    dosnormalizer                    1.0.7   DOS normalizer plugin for NOMAD.',
    ]


def test_deployment_chained(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_deployment_chained]
    deployment = client.data.deployment
    print(deployment.version, deployment.oasis, deployment is Deployment(client=client))
    # --8<-- [end:discover_deployment_chained]
    assert lines(capsys) == [
        '2.0.1 False True',
    ]


def test_deployment_operation(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_deployment_operation]
    info = client.info.get()                     # GET /info, a typed DeploymentInfo
    print(info.version, info.deployment, len(info.plugin_packages), len(info.plugin_entry_points))
    # --8<-- [end:discover_deployment_operation]
    assert lines(capsys) == [
        '2.0.1 nomad-prod 6 8',
    ]


# ── parsers ────────────────────────────────────────────────────────────────────
def test_parsers(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_parsers]
    print(Deployment(client=client).parsers.describe())
    # --8<-- [end:discover_parsers]
    assert lines(capsys) == [
        'Parsers (catalog)',
        '  Parsers (5)',
        '    vasp             electronicparsers                NOMAD parser for VASP.',
        '    quantumespresso  electronicparsers                NOMAD parser for QUANTUMESPRESSO.',
        '    eln              nomad_external_eln_integrations  Generic NOMAD parser for consortium .eln (RO-…',
        '    archive          built in',
        '    tabular          built in',
    ]


def test_parser(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_parser]
    vasp = Deployment(client=client).parsers["vasp"]
    print(vasp.describe())
    # --8<-- [end:discover_parser]
    assert lines(capsys) == [
        'vasp (parser)',
        '  NOMAD parser for VASP.',
        '  full name   parsers/vasp',
        '  id          electronicparsers:vasp_parser_entry_point',
        '  plugin      electronicparsers',
        '  file name   .*[^/]*xml[^/]*',
        '  mime type   (application/.*)|(text/.*)',
        '  contents    ^\\s*<\\?xml version="1\\.0" encoding="ISO-8859-1"\\?>\\s*?\\s*<modeling>?\\…',
        '  compressed  gz, bz2, xz',
    ]


def test_for_file(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_for_file]
    from pathlib import Path

    parsers = Deployment(client=client).parsers
    print(parsers.for_file("relax/vasprun.xml"))
    start = Path("relax/vasprun.xml").read_text(encoding="utf-8")[:2048]
    print(parsers.for_file("relax/vasprun.xml", contents=start))
    # --8<-- [end:discover_for_file]
    assert lines(capsys) == [
        '[<Parser vasp>, <Parser quantumespresso>]',
        '[<Parser vasp>]',
    ]


# ── plugins, schema packages, apps ─────────────────────────────────────────────
def test_plugins(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_plugins]
    plugins = Deployment(client=client).plugins
    print(plugins)
    print(plugins["electronicparsers"].describe())
    # --8<-- [end:discover_plugins]
    assert lines(capsys) == [
        '<Plugins: 6 (electronicparsers, nomad_external_eln_integrations, runschema, simulationworkflowschema, nomad_simulations, …)>',
        'electronicparsers (plugin)',
        '  Collection of NOMAD parsers for electronic structure codes.',
        '  version   1.1.1',
        '  homepage  https://github.com/nomad-coe/electronic-parsers',
        '  Entry points (2)',
        '    vasp             parser  NOMAD parser for VASP.',
        '    quantumespresso  parser  NOMAD parser for QUANTUMESPRESSO.',
    ]


def test_schema_packages(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_schema_packages]
    print(Deployment(client=client).schema_packages.describe())
    # --8<-- [end:discover_schema_packages]
    assert lines(capsys) == [
        'Schema packages (catalog)',
        '  Schema packages (3)',
        '    RunSchema                 runschema                          Schema for the nomad run section.',
        '    SimulationWorkflowSchema  simulationworkflowschema           Schema for the nomad simulation workflo…',
        '    NOMADSimulations          nomad_simulations.schema_packages  A NOMAD plugin for FAIR schemas for sim…',
    ]


def test_apps_and_codes(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_apps_codes]
    deployment = Deployment(client=client)
    print([app.label for app in deployment.apps], deployment.normalizers.names, deployment.codes)
    # --8<-- [end:discover_apps_codes]
    assert lines(capsys) == [
        "['Entries'] ['DosNormalizer', 'MetainfoNormalizer', 'SystemNormalizer', 'ResultsNormalizer'] {'VASP': 'https://www.vasp.at/'}",
    ]


# ── describe() on models, data, metadata, and fields ──────────────────────────
def test_describe_class(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_class]
    print(eln.ELNSample.describe())
    # --8<-- [end:describe_class]
    assert lines(capsys) == [
        'ELNSample (section) nomad.datamodel.metainfo.eln.ELNSample',
        '  A basic electronic lab notebook for a generic sample.',
        '  extends  CompositeSystem, System, Entity, BaseSection, EntryData, ArchiveSection',
        '  Quantities (5)',
        '    datetime     datetime  The date and time associated with this section.',
        '    description  str       Any information that cannot be captured in the other fields.',
        '    lab_id       str       An ID string that is unique at least for the lab that produced this data.',
        '    name         str       A short human readable and descriptive name.',
        '    tags         str[*]    Add a tag that can be used for search.',
        '  Subsections (3)',
        '    elemental_composition  ElementalComposition[]  A section for describing the elemental compositi…',
        '    components             Component[]             A section for describing a component and its rol…',
        '    sample_identifiers     ReadableIdentifiers     A base section that can be used to generate read…',
    ]


def test_describe_class_depth(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_class_depth]
    deep = eln.ELNSample.describe(depth=1)
    print([child.title for child in deep.children])
    print(deep.children[2])
    # --8<-- [end:describe_class_depth]
    assert lines(capsys) == [
        "['ElementalComposition', 'Component', 'ReadableIdentifiers']",
        'ReadableIdentifiers (section) nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers',
        '  A base section that can be used to generate readable IDs.',
        '  extends  ArchiveSection',
        '  Quantities (5)',
        '    datetime    datetime  A datetime associated with the identified thing.',
        '    institute   str       Alias/short name of the home institute of the owner, i.e. *HZB*.',
        '    lab_id      str       Full readable id.',
        '    owner       str       Alias for the owner of the identified thing.',
        '    short_name  str       A short name of the the identified thing (e.g. the identifier scribed on…',
    ]


def test_describe_custom_class(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_custom_class]
    sample = Entry("E_sample3", client=client)
    print(type(sample.data).describe())          # the project's own LabSample schema
    # --8<-- [end:describe_custom_class]
    assert lines(capsys) == [
        'LabSample (section)',
        '  extends  EntryData, ArchiveSection',
        '  Quantities (5)',
        '    sample_id   str',
        "    lab_id      str                 The ID on the sample's label.",
        '    mass        float [milligram]',
        '    anneal_T    float [kelvin]',
        '    simulation  reference → System  The simulated structure this sample is compared with.',
    ]


def test_describe_data(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_data]
    print(Entry("E_sample3", client=client).data.describe())
    # --8<-- [end:describe_data]
    assert lines(capsys) == [
        'LabSample (data) /data of E_sample3',
        '  extends  EntryData, ArchiveSection',
        '  Values (5)',
        "    sample_id   str                 'Si-W-03'",
        "    lab_id      str                 'HU-hd-20261126-W-03'                     The ID on the sample's label.",
        '    mass        float [milligram]   11.8 mg',
        '    anneal_T    float [kelvin]      1223.15 K',
        "    simulation  reference → System  '../uploads/UP1/archive/E_relax#/run/0/…  The simulated structure this sample is…",
    ]


def test_describe_list(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_list]
    print(Entry("E_relax", client=client).run.describe(depth=1))
    # --8<-- [end:describe_list]
    assert lines(capsys) == [
        'run (list) /run',
        '  Every section run represents a single call of a program.',
        '  sections  1',
        '  type      Run',
        '  Items (1)',
        '    [0]  Run  program, method, system, calculation',
        '',
        '  Run (data) /run/0 of E_relax',
        '    Every section run represents a single call of a program.',
        '    extends  ArchiveSection',
        '    empty    calculation_file_uri, clean_end, n_references, raw_id, runs_ref, starting_run_ref, message, time_run',
        '    Subsections (4)',
        '      program      Program        1 section',
        '      method       Method[]       1 section',
        '      system       System[]       2 sections',
        '      calculation  Calculation[]  2 sections',
    ]


def test_describe_metadata(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_metadata]
    print(Entry("E_sample3", client=client).metadata.describe())
    # --8<-- [end:describe_metadata]
    assert lines(capsys) == [
        'EntryMetadata (metadata) E_sample3',
        '  Fields (12)',
        "    entry_id            str                      'E_sample3'                A persistent and globally unique identi…",
        "    upload_id           str                      'UPL'                      The persistent and globally unique iden…",
        "    mainfile            str                      'sample_03.archive.yaml'   The path to the mainfile from the root…",
        "    parser_name         str                      'parsers/archive'          The NOMAD parser used for the last proc…",
        "    entry_type          str                      'LabSample'                The main schema definition.",
        '    comment             str                                                 A user provided comment for this entry',
        '    published           bool                     True                       Indicates if the entry is published',
        '    results             Results                  eln',
        '    upload_create_time  datetime                 2026-11-20T09:00:00+00:00  The date and time when the upload was c…',
        '    entry_create_time   datetime                 2026-11-20T10:06:00+00:00  The date and time when the entry was cr…',
        '    section_defs        CompatibleSectionDef[]   2 sections',
        '    entry_references    EntryArchiveReference[]  1 section',
    ]


def test_describe_entry(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_entry]
    print(Entry("E_relax", client=client).describe())
    # --8<-- [end:describe_entry]
    assert lines(capsys) == [
        'E_relax (entry)',
        '  project   UP1',
        '  mainfile  relax/vasprun.xml',
        '  type      GeometryOptimization',
        '  parser    parsers/vasp',
        '  created   2026-11-18T10:00:00+00:00',
        '  state     unpublished',
        '  Definitions (2)',
        '    Run                   runschema.run.Run',
        '    GeometryOptimization  simulationworkflowschema.geometry_optimization.GeometryOptimization',
    ]


def test_describe_project(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_project]
    print(Project("UPL", client=client).describe())
    # --8<-- [end:describe_project]
    assert lines(capsys) == [
        'UPL (project)',
        '  name         Si wafer samples',
        '  state        published',
        '  entries      7',
        '  processing   SUCCESS',
        '  main author  alice-id',
        '  Entry types (6)',
        '    LabSample    2',
        '    ELNAnalysis  1',
        '    ELNProcess   1',
        '    ELNSample    1',
        '    Schema       1',
        '    XRDScan      1',
    ]


def test_describe_dataset(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    Dataset.create(client=client, name="Si wafer W-03", entries=[Entry("E_sample3", client=client),
                                                                 Entry("E_relax", client=client)])
    # --8<-- [start:describe_dataset]
    print(Dataset("DS1", client=client).describe())
    # --8<-- [end:describe_dataset]
    assert lines(capsys) == [
        'DS1 (dataset)',
        '  name     Si wafer W-03',
        '  DOI      none',
        '  type     owned',
        '  owner    alice-id',
        '  created  2026-11-27T10:00:00+00:00',
        '  entries  2',
        '  Projects (2)',
        '    UP1',
        '    UPL',
    ]


def test_describe_fields(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_fields]
    print(F.results.eln.lab_ids.describe())
    print(F.results.material.elements.describe())
    # --8<-- [end:describe_fields]
    assert lines(capsys) == [
        'results.eln.lab_ids (search field)',
        '  The laboratory specific id for any item, e.g. sample, chemical, instrument.',
        '  type   str',
        '  shape  [*]',
        'results.material.elements (search field)',
        '  Names of the different elements present in the structure.',
        '  type     enum',
        '  shape    [0..*]',
        '  allowed  Ac, Ag, Al, Am, Ar, As, At, Au, B, Ba, Be, Bh, … (119 values)',
    ]


def test_describe_field_section(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_field_section]
    print(F.results.eln.describe())
    # --8<-- [end:describe_field_section]
    assert lines(capsys) == [
        'results.eln (search fields) nomad.datamodel.results.ELN',
        '  Quantities (7)',
        "    descriptions  str[*]  'Human descriptions that appear in ELN entries.",
        '    instruments   str[*]  The name or type of instrument used in an activity, e.g. process or measu…',
        '    lab_ids       str[*]  The laboratory specific id for any item, e.g. sample, chemical, instrumen…',
        '    methods       str[*]  The name or the applied method in an activity, e.g. process or measurement',
        '    names         str[*]  Short human readable and descriptive names that appear in ELN entries.',
        '    sections      str[*]  The type of sections used in entries to search for.',
        '    tags          str[*]  Short tags that are useful to quickly search based on various user define…',
    ]


def test_describe_paths(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:describe_paths]
    print(A.run.calculation.energy.total.value.describe())
    print(A.workflow2.describe())
    # --8<-- [end:describe_paths]
    assert lines(capsys) == [
        'run.calculation.energy.total.value (archive path)',
        '  Value of the energy of the unit cell.',
        '  type  float',
        '  unit  joule',
        'workflow2 (archive path) nomad.datamodel.metainfo.workflow.Workflow',
        '  Instances of Workflow are used to represent a set of Tasks that connect input and output data objec…',
        '  may also be  BeyondDFT, BeyondDFTWorkflow, BeyondHFWorkflow, ChemicalReaction, DFTGWWorkflow, DFTLocalCCWorkflow, DFTPlusGW, DFTPlusTBPlusDMFT, … (37 in all)',
        '  extends      Task, EntryData, ArchiveSection',
        '  Quantities (2)',
        '    name     str        A name of the task.',
        '    section  reference  A reference to the section this task is composed of.',
        '  Subsections (3)',
        '    inputs   Link[]  Instances of Link are used to represent either a single input or single output…',
        '    outputs  Link[]  Instances of Link are used to represent either a single input or single output…',
        '    tasks    Task[]  Instances of Task are used to represent an activity that happened during workf…',
    ]


def test_search_quantities(client, capsys):
    client, A, Dataset, Deployment, Entry, F, Project, eln = client
    # --8<-- [start:discover_search_quantities]
    print(Deployment(client=client).search_quantities().describe())
    # --8<-- [end:discover_search_quantities]
    assert lines(capsys) == [
        'Search quantities (catalog)',
        '  Search quantities (3)',
        '    entry_type                 string  The main schema definition.',
        '    results.material.elements  enum    Names of the different elements present in the structure.',
        '    results.eln.lab_ids        string  The laboratory specific id for any item.',
    ]
