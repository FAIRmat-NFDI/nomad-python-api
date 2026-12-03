from typing import Any, TypeVar, assert_type

from runschema.calculation import Calculation

from nomad_python_api import NomadClient
from nomad_python_api.data import DataModelBinding, Entry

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
