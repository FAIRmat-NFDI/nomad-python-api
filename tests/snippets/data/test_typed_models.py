"""CI-tested examples for "Typed data: NOMAD's data model"."""

import pytest

from nomad_python_api import units as u
from nomad_python_api.data import Entry

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:typed_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Entry
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:typed_setup]
    with client:
        yield client
    capsys.readouterr()


def test_classes(client, capsys):
    # --8<-- [start:typed_classes]
    entry = Entry("E_relax", client=client)
    for section in (entry.run[0], entry.run[0].system[-1].atoms, entry.workflow2, entry.results.material):
        print(f"{type(section).__name__:22} {section.m_definition.qualified_name}")
    # --8<-- [end:typed_classes]
    assert lines(capsys) == [
        "Run                    runschema.run.Run",
        "Atoms                  runschema.system.Atoms",
        "GeometryOptimization   simulationworkflowschema.geometry_optimization.GeometryOptimization",
        "Material               nomad.datamodel.results.Material",
    ]


def test_isinstance(client, capsys):
    # --8<-- [start:typed_isinstance]
    from nomad_python_api.models import basesections, eln, simulationworkflowschema, workflow

    analysis = Entry("E_analysis", client=client).data
    print(isinstance(analysis, eln.ELNAnalysis))           # exactly this definition
    print(isinstance(analysis, basesections.Analysis))     # its base section
    print(isinstance(analysis, basesections.Activity))     # every activity: analyses, processes, …
    print(isinstance(analysis, basesections.Entity))       # samples and instruments are entities
    relax = Entry("E_relax", client=client).workflow2
    print(isinstance(relax, simulationworkflowschema.GeometryOptimization), isinstance(relax, workflow.Workflow))
    # --8<-- [end:typed_isinstance]
    assert lines(capsys) == ["True", "True", "True", "False", "True True"]


def test_inheritance(client, capsys):
    # --8<-- [start:typed_mro]
    from nomad_python_api.models import eln

    print([cls.__name__ for cls in eln.ELNSample.__mro__[:6]])
    # --8<-- [end:typed_mro]
    assert lines(capsys) == ["['ELNSample', 'CompositeSystem', 'System', 'Entity', 'BaseSection', 'EntryData']"]


def test_definition(client, capsys):
    # --8<-- [start:typed_definition]
    atoms = Entry("E_relax", client=client).run[0].system[-1].atoms
    for name in ("labels", "positions", "lattice_vectors", "periodic"):
        q = atoms.m_definition.all_quantities[name]
        print(f"{name:16} {q.type:6} {q.unit or '-':8} shape={q.shape}")
    # --8<-- [end:typed_definition]
    assert lines(capsys) == [
        "labels           str    -        shape=('n_atoms',)",
        "positions        float  meter    shape=('n_atoms', 3)",
        "lattice_vectors  float  meter    shape=(3, 3)",
        "periodic         bool   -        shape=(3,)",
    ]


def test_describe(client, capsys):
    # --8<-- [start:typed_describe]
    identifiers = Entry("E_wafer", client=client).data.sample_identifiers
    print(identifiers.m_definition.description)
    print("institute:", identifiers.m_definition.all_quantities["institute"].description)
    # --8<-- [end:typed_describe]
    out = lines(capsys)
    assert out[0].startswith("A base section that can be used to generate readable IDs.")
    assert out[1] == "institute: Alias/short name of the home institute of the owner, i.e. *HZB*."


def test_unset_values(client, capsys):
    # --8<-- [start:typed_unset]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]
    print(calculation.stress)                 # a subsection the schema defines, not in this archive
    print(calculation.energy.fermi)           # a quantity the schema defines, not set
    print(len(calculation.eigenvalues))       # a repeating subsection: an empty list
    # --8<-- [end:typed_unset]
    assert lines(capsys) == ["None", "None", "0"]


def test_types(client, capsys):
    # --8<-- [start:typed_values]
    process = Entry("E_anneal", client=client).data
    print(type(process.datetime).__name__, process.datetime.isoformat())       # datetime
    print(process.end_time - process.datetime)                                 # timedelta
    print([f"{step.duration.to(u.min).magnitude:.0f} min" for step in process.steps])   # seconds → minutes
    # --8<-- [end:typed_values]
    assert lines(capsys) == ["datetime 2026-11-21T08:00:00+00:00", "2:30:00", "['10 min', '60 min', '80 min']"]


def test_get_class(client, capsys):
    # --8<-- [start:typed_get]
    from nomad_python_api import models

    cls = models.get("simulationworkflowschema.GeometryOptimization")    # the name archives use in m_def
    print(cls.__name__, cls.__module__.rsplit(".", 1)[-1], models.nomad_version())
    # --8<-- [end:typed_get]
    assert lines(capsys) == ["GeometryOptimization simulationworkflowschema 2.0.1"]


def test_unknown_definitions(client, capsys):
    # --8<-- [start:typed_custom]
    data = Entry("E_sample", client=client).data        # a custom schema from a YAML file in the project
    print(type(data).__name__, data.m_def)           # a class built from the project's schema
    print(data.mass, [cls.__name__ for cls in type(data).__mro__[1:3]])
    # --8<-- [end:typed_custom]
    assert lines(capsys) == ["LabSample ../upload/raw/schema.archive.yaml#/definitions/section_definitions/0",
                             "<Quantity 12.5 mg> ['EntryData', 'ArchiveSection']"]
