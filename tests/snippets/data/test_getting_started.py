"""CI-tested walkthrough for "Getting started with data": one script in steps."""

import pytest

from nomad_python_api.data import Project

pytestmark = pytest.mark.snippet


def test_walkthrough(nomad_data, capsys):
    # --8<-- [start:gs_connect]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:gs_connect]
    with client:
        # --8<-- [start:gs_create]
        project = Project.create(
            client=client,
            name="Si PBE relaxation",
            files=["relax/INCAR", "relax/KPOINTS", "relax/POSCAR", "relax/vasprun.xml"],
        )
        print(project)
        # --8<-- [end:gs_create]
        # --8<-- [start:gs_files]
        for file in project.files:
            print(file.name, file.size, "B")
        # --8<-- [end:gs_files]
        # --8<-- [start:gs_entries]
        entry = project["vasprun.xml"].entry       # the entry NOMAD parsed from the mainfile
        print(entry, "|", entry.metadata.entry_type)
        # --8<-- [end:gs_entries]
        # --8<-- [start:gs_values]
        from nomad_python_api import units as u

        final = entry.run[0].calculation[-1]
        atoms = final.system_ref.m_proxy_resolve().atoms
        print(f"E = {final.energy.total.value.to(u.eV).magnitude:.4f} eV")
        print("relaxed a1 =", atoms.lattice_vectors.to(u.angstrom).magnitude[0].tolist(), "Å")
        print("converged:", entry.workflow2.results.is_converged_geometry)
        # --8<-- [end:gs_values]
        # --8<-- [start:gs_edit]
        entry.metadata.comment = "PBE reference for the Si wafer study"
        entry.metadata.save_changes()
        project.rename("Si PBE relaxation (520 eV)")
        print(project.name, "|", entry.metadata.comment)
        # --8<-- [end:gs_edit]
        # --8<-- [start:gs_reference]
        print(f"nomad:/uploads/{project.id}/archive/{entry.id}#{final.m_path()}")
        # --8<-- [end:gs_reference]
        # --8<-- [start:gs_publish]
        project.publish(embargo_months=6, confirm=True)
        print(project)
        # --8<-- [end:gs_publish]
    out = capsys.readouterr().out.splitlines()
    assert out == [
        "<Project 'Si PBE relaxation' UP2 · 1 entries · SUCCESS · unpublished>",
        "INCAR 153 B", "KPOINTS 48 B", "POSCAR 135 B", "vasprun.xml 514 B",
        "<Entry E_UP2 vasprun.xml> | GeometryOptimization",
        "E = -10.8003 eV", "relaxed a1 = [0.0, 2.715, 2.715] Å", "converged: True",
        "Si PBE relaxation (520 eV) | PBE reference for the Si wafer study",
        "nomad:/uploads/UP2/archive/E_UP2#/run/0/calculation/1",
        "<Project 'Si PBE relaxation (520 eV)' UP2 · 1 entries · SUCCESS · published>",
    ]
