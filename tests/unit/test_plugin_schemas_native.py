from nomad_python_api import NomadClient
from nomad_python_api.data._plugins import PluginSchemas, python_source, split_schema_url
from nomad_python_api.identity import BearerTokenCredential
from runschema.calculation import Calculation


def test_installed_plugin_returns_its_real_class():
    import runschema.calculation

    with NomadClient(credential=BearerTokenCredential("token")) as client:
        schemas = PluginSchemas(client.data)
        cls = Calculation
        assert schemas.lookup(cls.m_def.qualified_name()) is cls
        assert schemas.lookup("institute.plugin.NotInstalled") is None


def test_plugin_source_is_imports_not_generated_classes():
    source = python_source([Calculation], title="Installed schema imports")
    assert "from runschema.calculation import Calculation" in source
    assert "class Calculation" not in source
    compile(source, "schema_imports.py", "exec")


def test_schema_url_split():
    name, definition_id = split_schema_url(
        "https://example.test/api/v1/schemas/runschema.calculation.Calculation@" + "a" * 40
    )
    assert name == "runschema.calculation.Calculation"
    assert definition_id == "a" * 40
