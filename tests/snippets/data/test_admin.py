"""CI-tested examples for "Administer projects and datasets"."""

import zipfile

import pytest

from nomad_python_api.data import Data, Dataset, Datasets, Entries, Entry, F, Project
from nomad_python_api.models import simulationworkflowschema

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:admin_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Data, Dataset, Datasets, Entries, Entry, F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    project = Project("UP1", client=client)       # "Si PBE relaxation", unpublished
    # --8<-- [end:admin_setup]
    with client:
        yield client, project
    capsys.readouterr()


# ── members ────────────────────────────────────────────────────────────────────
def test_members(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_members]
    members = project.members
    print(members.main_author, members.coauthors, members.reviewers)
    print(members.role_of("alice-id"))
    # --8<-- [end:admin_members]
    assert lines(capsys) == ["alice-id () ()", "main_author"]


def test_add_members(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_add_user]
    bob = client.identity.users.get_by_id("bob-id")            # a User from the directory
    project.add_member(bob, role="coauthor")                   # can edit
    project.add_member("carol-id", role="reviewer")            # can read, by user ID
    print(project.members.coauthors, project.members.reviewers)
    # --8<-- [end:admin_add_user]
    # --8<-- [start:admin_member_users]
    for role, users in project.member_users().items():
        print(f"{role:12} {[user.name for user in users]}")
    # --8<-- [end:admin_member_users]
    assert lines(capsys) == ["('bob-id',) ('carol-id',)", "main_author  ['Alice Example']",
                             "coauthor     ['Bob Example']", "reviewer     ['Carol Example']"]


def test_add_group(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_add_group]
    project.add_member({"group_id": "si-lab"}, role="reviewer")     # a whole group
    print(project.members.reviewer_groups, project.members.role_of({"group_id": "si-lab"}))
    # --8<-- [end:admin_add_group]
    assert lines(capsys) == ["('si-lab',) reviewer"]


def test_remove_member(setup, capsys):
    client, project = setup
    project.add_member("bob-id", role="coauthor").add_member("bob-id", role="reviewer")
    # --8<-- [start:admin_remove]
    project.remove_member("bob-id", role="reviewer")           # one role
    print(project.members.coauthors, project.members.reviewers)
    project.remove_member("bob-id")                            # every role
    print(project.members.role_of("bob-id"))
    # --8<-- [end:admin_remove]
    assert lines(capsys) == ["('bob-id',) ()", "None"]


def test_member_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_members_operation_rest_json]
    upload = client.uploads.edit(upload="UP1", metadata={"coauthors": {"add": ["bob-id"]}})
    print(upload.coauthors)
    # --8<-- [end:admin_members_operation_rest_json]
    assert lines(capsys) == ["('bob-id',)"]


def test_member_errors(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_member_errors]
    for call in (lambda: project.add_member("bob-id", role="owner"),
                 lambda: project.add_member("alice-id")):
        try:
            call()
        except ValueError as error:
            print(error)
    # --8<-- [end:admin_member_errors]
    assert lines(capsys) == [
        "role must be one of coauthor, reviewer; the main author changes with transfer_ownership().",
        "alice-id is the main author of UP1 already."]


# ── ownership, embargo, publication ────────────────────────────────────────────
def test_transfer(setup, nomad_data, capsys):
    client, project = setup
    # --8<-- [start:admin_transfer]
    bob = client.identity.users.get_by_id("bob-id")
    transfer = project.transfer_ownership(to=bob)
    print(transfer.transfer_id, transfer.resource_id, transfer.target_user_id)
    # --8<-- [end:admin_transfer]
    assert lines(capsys) == ["T1 UP1 bob-id"]
    assert nomad_data.transfers == [{"resource_type": "upload", "resource_id": "UP1", "target_user": "bob-id",
                                     "target_user_type": "user_id"}]


def test_embargo(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_embargo]
    project.set_embargo(12)                                     # applied when published
    print(project.metadata.embargo_length)
    # --8<-- [end:admin_embargo]
    assert lines(capsys) == ["12"]


def test_publish_lifecycle(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_publish]
    project.publish(embargo_months=6, confirm=True)
    print(project.metadata.published, project.metadata.with_embargo)
    project.lift_embargo(confirm=True)
    print(project.metadata.with_embargo)
    try:
        project.set_embargo(3)
    except ValueError as error:
        print(error)
    # --8<-- [end:admin_publish]
    assert lines(capsys) == ["True True", "False", "UP1 is published; an embargo can only be lifted now (lift_embargo)."]


# ── datasets ───────────────────────────────────────────────────────────────────
def test_dataset_create(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_dataset_create]
    dataset = Dataset.create(client=client, name="Si PBE benchmark", entries=[Entry("E_relax", client=client)])
    print(dataset, dataset.id)
    gaps = Dataset.create(client=client, name="Si band gaps", query=Entries(client=client).filter(
        F.results.properties.electronic.band_gap.value > 0))
    print(gaps.name, [entry.id for entry in gaps.entries])
    # --8<-- [end:admin_dataset_create]
    assert lines(capsys) == ["<Dataset 'Si PBE benchmark' DS1> DS1", "Si band gaps ['E_dos']"]


def test_dataset_entries(setup, capsys):
    client, project = setup
    Dataset.create(client=client, name="Si PBE benchmark")
    # --8<-- [start:admin_dataset_entries]
    from nomad_python_api.models import simulationworkflowschema

    dataset = Dataset("DS1", client=client)
    dataset.add_entries(Entry("E_relax", client=client))                    # Entry objects or IDs
    dataset.add_entries(query=Entries(client=client).of_type(simulationworkflowschema.SinglePoint))
    print([entry.id for entry in dataset.entries])                       # a query: filter, to_table, …
    print(dataset.entries.to_table(F.entry_type))
    dataset.remove_entries("E_dos")
    print([entry.id for entry in dataset.entries])
    print(Entry("E_relax", client=client).datasets)
    # --8<-- [end:admin_dataset_entries]
    assert lines(capsys) == ["['E_relax', 'E_dos']", "entry_id  entry_type", "--------  --------------------",
                             "E_relax   GeometryOptimization", "E_dos     SinglePoint", "['E_relax']",
                             "[<Dataset DS1>]"]


def test_dataset_list(setup, capsys):
    client, project = setup
    Dataset.create(client=client, name="Si PBE benchmark")
    # --8<-- [start:admin_dataset_list]
    for dataset in Datasets(client=client):                        # your datasets
        print(dataset.id, dataset.name, dataset.doi)
    print([d.id for d in Datasets(client=client).find(prefix="Si")])
    # --8<-- [end:admin_dataset_list]
    assert lines(capsys) == ["DS1 Si PBE benchmark None", "['DS1']"]


def test_dataset_doi_delete(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_dataset_doi]
    from nomad_python_api.exceptions import DatasetRequestError

    final = Dataset.create(client=client, name="Si PBE benchmark", entries=["E_relax"])
    final.assign_doi(confirm=True)
    print(final.doi)
    draft = Dataset.create(client=client, name="scratch selection")
    draft.delete(confirm=True)
    try:
        final.delete(confirm=True)                              # has a DOI
    except DatasetRequestError as error:
        print(error.status_code)
    # --8<-- [end:admin_dataset_doi]
    assert lines(capsys) == ["10.17172/NOMAD/2026.11.27-1", "400"]


def test_dataset_confirm(setup, capsys):
    client, project = setup
    dataset = Dataset.create(client=client, name="Si PBE benchmark", entries=["E_relax"])
    # --8<-- [start:admin_dataset_confirm]
    try:
        dataset.assign_doi()
    except ValueError as error:
        print(error)
    # --8<-- [end:admin_dataset_confirm]
    assert lines(capsys) == ["A DOI for DS1 is permanent and public, and the dataset cannot be deleted afterwards. "
                             "Pass confirm=True."]


# ── bundles ────────────────────────────────────────────────────────────────────
def test_bundle(setup, capsys):
    client, project = setup
    # --8<-- [start:admin_bundle_export]
    saved = project.download_bundle(destination="out/UP1.bundle.zip", include_schemas=True)
    print(sorted(zipfile.ZipFile(saved).namelist())[:2])
    # --8<-- [end:admin_bundle_export]
    # --8<-- [start:admin_bundle_import]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_ADMIN_PAT"])) as admin:
        imported = Data(client=admin).import_bundle(file="out/UP1.bundle.zip", embargo_months=0)
        print(imported)
    # --8<-- [end:admin_bundle_import]
    assert lines(capsys) == ["['bundle_info.json', 'raw/relax/INCAR']",
                             "<Project 'Si PBE relaxation (imported)' UP2 · 0 entries · SUCCESS · unpublished>"]


def test_project_dataset_links(setup, capsys):
    client, project = setup
    Dataset.create(client=client, name="Si PBE benchmark", entries=["E_relax", "E_dos"])
    # --8<-- [start:admin_project_datasets]
    datasets = project.datasets                        # datasets with entries of this project
    print([dataset.name for dataset in datasets])
    print(datasets[0].projects)                        # projects the dataset's entries come from
    # --8<-- [end:admin_project_datasets]
    assert lines(capsys) == ["['Si PBE benchmark']", "[<Project UP1>, <Project UPW>]"]
