from nomad_python_api import NomadClient
from nomad_python_api.data._metainfo import installed_class, python_source, split_schema_url
from nomad_python_api.identity import BearerTokenCredential
from runschema.calculation import Calculation


def test_installed_plugin_returns_its_real_class():
    import runschema.calculation

    cls = Calculation
    assert installed_class(cls.m_def.qualified_name()) is cls
    assert installed_class("https://x.test/api/v1/schemas/runschema.calculation.Calculation@" + "a" * 40) is cls
    assert installed_class("institute.plugin.NotInstalled") is None


def test_plugin_imported_later_is_found():
    import sys
    import textwrap
    import types

    name = "late_plugin_probe.schema"
    assert installed_class(f"{name}.LateSection") is None            # not installed yet
    module = types.ModuleType(name)
    sys.modules[name] = module
    try:
        source = textwrap.dedent("""
            from nomad.metainfo import MSection, Quantity, SchemaPackage
            m_package = SchemaPackage()
            class LateSection(MSection):
                x = Quantity(type=int)
            m_package.__init_metainfo__()
        """)
        exec(source, module.__dict__)
        assert installed_class(f"{name}.LateSection") is module.LateSection
        with NomadClient(credential=BearerTokenCredential("token")) as client:
            from nomad_python_api.data import Schema

            assert Schema(f"{name}.LateSection", client=client).section is module.LateSection
    finally:
        sys.modules.pop(name, None)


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
