from typing import Any, TypeVar, assert_type

from runschema.calculation import Calculation

from nomad_python_api import NomadClient
from nomad_python_api.data import DataModelBinding, Entry, Project, SchemaInput, SchemaPackage

T = TypeVar("T")


def inspect_calculation(entry: Entry[Any]) -> None:
    calculation = entry.data_as_model(Calculation)
    assert_type(calculation, Calculation)
    assert_type(calculation.n_scf_iterations, int | None)


def injected_schema(client: NomadClient) -> None:
    entry = Entry.get("E1", client=client, schema=Calculation)
    assert_type(entry, Entry[Calculation])
    assert_type(entry.data, Calculation)
    assert_type(entry.data.n_scf_iterations, int | None)

    bound = Entry.get("E1", client=client, schema=DataModelBinding(Calculation))
    assert_type(bound.data, Calculation)


def analyse(entry_id: str, client: NomadClient, schema: type[T]) -> T:
    """Dependency injection: the caller decides the schema; the result is typed by it."""
    return Entry.get(entry_id, client=client, schema=schema).data


def use_analyse(client: NomadClient) -> None:
    assert_type(analyse("E1", client, Calculation), Calculation)


def any_schema_form(client: NomadClient, definition_id: str) -> None:
    """Strings, entries, packages, and plugin scopes name a model too; they give Entry[Any]."""
    by_id = Entry.get("E1", client=client, schema=definition_id)
    assert_type(by_id, Entry[Any])
    scoped = Entry.get("E1", client=client, schema=client.data.plugins.runschema)
    assert_type(scoped, Entry[Any])
    assert_type(Entry.get("E1", client=client), Entry[Any])


def schema_input_forms(client: NomadClient, project: Project, package: SchemaPackage) -> None:
    """Every schema= form type-checks; a value that names no schema does not."""
    forms: list[SchemaInput] = [Calculation, DataModelBinding(Calculation), package, Entry.get("E1", client=client),
                                client.data.plugins.runschema, "embed", "entry_id:E1.HisPy", "a" * 40]
    for form in forms:
        assert_type(Entry.get("E1", client=client, schema=form), Entry[Any])
    Entry.create(project=project, data={"x": 1}, file_name="x", schema="embed")
    Entry.get("E1", client=client, schema=3)  # type: ignore[call-overload]
    client.data.check_schema(Calculation, 3.5)  # type: ignore[arg-type]


def rest_calls_return_nomads_models(client: NomadClient) -> None:
    """``client.rest`` is typed from the generated stub with NOMAD's own classes."""
    from nomad.app.v1.routers.datasets import DatasetResponse, DatasetsResponse

    assert_type(client.rest.datasets.get_dataset("DS1"), DatasetResponse)
    assert_type(client.rest.datasets.get_datasets(page_size=5), DatasetsResponse)
    assert_type(client.rest.uploads.get_upload_raw_path("UP1", "a.txt", sink=print), int)
    client.rest.datasets.get_dataset("DS1", colour="red")  # type: ignore[call-arg]
