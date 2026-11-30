"""Executable deployment and native-definition discovery examples."""

from nomad_python_api.data import Deployment, Entry, F


def test_deployment_catalog(client):
    # --8<-- [start:discover_deployment]
    deployment = Deployment(client=client)
    print(deployment.name, deployment.version)

    for parser in deployment.parsers:
        print(parser.name)
    # --8<-- [end:discover_deployment]

    assert deployment.version


def test_native_definition_discovery(client):
    # --8<-- [start:discover_definition]
    calculation = Entry("E_relax", client=client).run[0].calculation[-1]
    definition = calculation.m_def

    print(definition.qualified_name())
    print(sorted(definition.all_quantities)[:3])
    print(sorted(definition.all_sub_sections)[:3])
    # --8<-- [end:discover_definition]

    assert "energy" in definition.all_sub_sections


def test_search_field_definition():
    # --8<-- [start:discover_field]
    field = F.results.material.chemical_formula_hill
    print(field.path)
    print(field.definition.name)
    # --8<-- [end:discover_field]

    assert field.path == "results.material.chemical_formula_hill"
