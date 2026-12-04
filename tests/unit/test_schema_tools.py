import ast
import importlib.util
import sys
from pathlib import Path

import pytest

from nomad_python_api.cli import main
from nomad_python_api.schema_tools import generate_schema_bundle


SCHEMA = Path(__file__).parents[1] / "snippets/data/fixtures/si_eln/schema.archive.yaml"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location("generated_test_schema", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_generate_combines_exact_plugin_import_and_custom_schema(tmp_path):
    from runschema.calculation import Calculation

    output = tmp_path / "schema.py"
    written = generate_schema_bundle(
        output,
        plugins=["runschema.calculation"],
        schema_files=[SCHEMA],
        stubs=True,
        root_model="LabSample",
        binding_name="UP1",
    )

    assert written == (output, output.with_suffix(".pyi"))
    source = output.read_text(encoding="utf-8")
    ast.parse(source)
    assert "Calculation = getattr(_import_module('runschema.calculation'), 'Calculation')" in source
    generated = _load(output)
    assert generated.Calculation is Calculation
    assert generated.MODELS["runschema.calculation.Calculation"] is Calculation
    assert generated.LabSample.m_def.name == "LabSample"
    assert generated.XRDScan.m_def.all_sub_sections["peaks"].repeats
    assert generated.UP1_Data.model is generated.LabSample
    assert not hasattr(generated, "UP1_Archive")                  # only the data binding is generated
    assert "theta_x" not in generated.LabSample.m_def.all_quantities
    stub = output.with_suffix(".pyi").read_text(encoding="utf-8")
    ast.parse(stub)
    assert "UP1_Data: DataModelBinding[LabSample]" in stub
    assert "ArchiveModelBinding" not in stub and "UP1_Archive" not in stub
    assert "peaks: Sequence[Peak] | None" in stub
    assert "sample: ReferenceTo[LabSample] | None" in stub


def test_generate_rejects_overwrite_and_invalid_sources(tmp_path):
    output = tmp_path / "schema.py"
    generate_schema_bundle(output, plugins=["runschema.calculation"])
    with pytest.raises(FileExistsError):
        generate_schema_bundle(output, plugins=["runschema.calculation"])
    with pytest.raises(ValueError, match="No schema models"):
        generate_schema_bundle(tmp_path / "empty.py")
    with pytest.raises(ValueError, match="JSON or YAML"):
        generate_schema_bundle(tmp_path / "bad.py", schema_files=[__file__])
    with pytest.raises(ValueError, match="requires root_model"):
        generate_schema_bundle(
            tmp_path / "bad_binding.py",
            plugins=["runschema.calculation"],
            binding_name="UP1",
        )


def test_cli_reads_toml_configuration(tmp_path, capsys):
    output = tmp_path / "models.py"
    config = tmp_path / "pyproject.toml"
    config.write_text(
        "[tool.nomad_api.schema]\n"
        f'output = "{output.as_posix()}"\n'
        'plugins = ["runschema.calculation"]\n'
        'root_model = "Calculation"\n'
        'binding_name = "Central"\n'
        "stubs = true\n",
        encoding="utf-8",
    )

    assert main(["schema", "generate", "--config", str(config)]) == 0
    assert output.exists() and output.with_suffix(".pyi").exists()
    assert _load(output).Central_Data.model.__name__ == "Calculation"
    assert str(output) in capsys.readouterr().out


def test_local_plugin_path_remains_loadable_from_generated_module(tmp_path):
    plugin = tmp_path / "local_lab_plugin"
    plugin.mkdir()
    (plugin / "__init__.py").write_text(
        "from nomad.metainfo import MSection, Quantity, Section\n"
        "class LocalMeasurement(MSection):\n"
        "    m_def = Section()\n"
        "    theta_x = Quantity(type=float)\n",
        encoding="utf-8",
    )
    output = tmp_path / "generated.py"

    generate_schema_bundle(output, plugin_paths=[plugin])
    sys.modules.pop("local_lab_plugin", None)
    generated = _load(output)

    model = next(cls for name, cls in generated.MODELS.items() if name.endswith("LocalMeasurement"))
    assert model(theta_x=12.5).theta_x == 12.5


def test_in_memory_definitions_with_enum_annotations_write_valid_python(tmp_path):
    """Definitions read from an archive can hold enum objects (tabular parser annotations)."""
    import enum
    import importlib.util

    class Mode(enum.Enum):
        row = "row"

    document = {"name": "tabular", "section_definitions": [{
        "name": "Table", "base_sections": ["nomad.datamodel.data.EntryData"],
        "quantities": [{"name": "data_file", "type": {"type_kind": "python", "type_data": "str"},
                        "m_annotations": {"tabular_parser": [{"mapping_options": [{"mapping_mode": Mode.row}]}]}}]}]}
    output = tmp_path / "tabular_schema.py"
    generate_schema_bundle(output, schema_documents=[document])
    spec = importlib.util.spec_from_file_location("tabular_schema", output)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.Table.m_def.name == "Table"
    assert "'mapping_mode': 'row'" in output.read_text(encoding="utf-8")


def test_schema_cache_pth_is_written_once_and_reported(tmp_path, monkeypatch):
    """enable_schema_cache(permanent=True) writes nomad_schemas.pth only when it is missing or stale."""
    import sys

    from nomad_python_api import schema_tools

    pth = tmp_path / "site-packages" / "nomad_schemas.pth"
    pth.parent.mkdir()
    monkeypatch.setattr(schema_tools, "schema_cache_pth", lambda: pth)
    monkeypatch.setattr(schema_tools, "schema_cache_dir", lambda: tmp_path / "cache")
    monkeypatch.setattr(sys, "path", list(sys.path))
    assert not schema_tools.schema_cache_is_permanent()
    schema_tools.enable_schema_cache()                                   # this process only
    assert not pth.exists()
    schema_tools.enable_schema_cache(permanent=True)
    assert pth.read_text(encoding="utf-8").strip() == str(tmp_path / "cache")
    assert schema_tools.schema_cache_is_permanent()
    written = pth.stat().st_mtime_ns
    schema_tools.enable_schema_cache(permanent=True)                     # already in place: not rewritten
    assert pth.stat().st_mtime_ns == written
