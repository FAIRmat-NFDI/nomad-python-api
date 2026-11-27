"""The committed generated models match the committed metainfo snapshot."""

import gzip
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_generator():
    spec = importlib.util.spec_from_file_location("codegen_generate", ROOT / "tools/codegen/generate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generated_code_matches_snapshot():
    generator = load_generator()
    snapshot_path = sorted((ROOT / "tools/codegen/snapshot").glob("metainfo-*.json.gz"))[-1]
    snapshot = json.loads(gzip.decompress(snapshot_path.read_bytes()))
    files = generator.generate(snapshot)
    out = ROOT / "src/nomad_python_api/models/_generated"
    committed = {p.name: p.read_text(encoding="utf-8") for p in out.glob("*.py")}
    assert set(files) == set(committed)
    stale = [name for name, text in files.items() if committed[name] != text]
    assert not stale, f"Regenerate with tools/codegen/generate.py: {stale}"


def test_snapshot_records_its_inputs():
    snapshot_path = sorted((ROOT / "tools/codegen/snapshot").glob("metainfo-*.json.gz"))[-1]
    snapshot = json.loads(gzip.decompress(snapshot_path.read_bytes()))
    pins = dict(line.split("==") for line in (ROOT / "tools/codegen/requirements.txt").read_text().splitlines()
                if "==" in line and not line.startswith("#"))
    assert snapshot["distributions"] == pins
    assert snapshot_path.name == f"metainfo-{snapshot['nomad_version']}.json.gz"
