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


def generated_rest_calls_are_typed(client: NomadClient) -> None:
    """The generated functions carry static types; ``client.rest.http_client`` sends them through the SDK."""
    from nomad_python_api.rest.generated.api.datasets import get_dataset, get_datasets
    from nomad_python_api.rest.generated.models import DatasetResponse, DatasetsResponse, HTTPExceptionModel, HTTPValidationError

    reply = get_dataset.sync("DS1", client=client.rest.http_client)
    assert_type(reply, DatasetResponse | HTTPExceptionModel | HTTPValidationError | None)
    page = get_datasets.sync_detailed(client=client.rest.http_client, page_size=5).parsed
    assert_type(page, DatasetsResponse | HTTPValidationError | None)
    get_dataset.sync("DS1", client=client.rest.http_client, colour="red")  # type: ignore[call-arg]
