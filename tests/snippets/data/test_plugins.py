"""Executable examples for installed Oasis schema packages."""

from nomad.metainfo import MSection
from runschema.calculation import Calculation

from nomad_python_api.data._plugins import PluginSchemas, python_source


def test_installed_plugin_class(client, capsys):
    # --8<-- [start:plugins_import]
    from runschema.calculation import Calculation

    calculation = Calculation(n_scf_iterations=8)
    print(isinstance(calculation, MSection))
    print(calculation.m_def.qualified_name())
    print(calculation.n_scf_iterations)
    # --8<-- [end:plugins_import]

    assert capsys.readouterr().out.splitlines()[-1] == "8"


def test_plugin_lookup_uses_installed_class(client):
    # --8<-- [start:plugins_lookup]
    schemas = PluginSchemas(client.data)
    cls = schemas.lookup("runschema.calculation.Calculation")

    assert cls is Calculation
    # --8<-- [end:plugins_lookup]


def test_plugin_import_source_is_safe():
    # --8<-- [start:plugins_import_source]
    source = python_source([Calculation], title="Installed schema imports")
    print(source)
    # --8<-- [end:plugins_import_source]

    assert "from runschema.calculation import Calculation" in source
    assert "class Calculation" not in source
