import numpy as np
import pint
import pytest

from nomad_python_api import Scope, units as u
from nomad_python_api._core._files import write_file

# Scope names declared on NOMAD 2.0.1 routes (nomad/auth/scopes.py).
NOMAD_2_0_1_SCOPES = {
    "actions:read", "actions:run", "apps:read", "tokens:create", "tokens:read", "tokens:delete",
    "datasets:read", "datasets:write", "datasets:delete", "datasets:assign_doi",
    "entries:read", "entries:write", "graph:read", "groups:read", "groups:write", "groups:delete",
    "info:read", "materials:read", "metainfo:read", "north:read", "north:run", "schemas:read",
    "suggestions:read", "systems:read", "uploads:read", "uploads:write", "uploads:publish",
    "uploads:process", "uploads:assign_doi", "uploads:export", "uploads:import",
    "users:read", "users:invite", "external_optimade:read", "external_dcat:read", "external_h5grove:read",
}


def test_scopes_match_the_server_catalog():
    assert {scope.value for scope in Scope} <= NOMAD_2_0_1_SCOPES
    assert Scope.UPLOADS_PUBLISH.resource == "uploads" and Scope.UPLOADS_PUBLISH.action == "publish"


def test_write_file_is_atomic_and_keeps_existing(tmp_path):
    target = tmp_path / "out" / "OUTCAR"
    path, size = write_file(target, lambda write: write(b"data") and 4, replace_existing=False)
    assert path == target and target.read_bytes() == b"data" and size == 4
    with pytest.raises(FileExistsError, match="replace_existing=True"):
        write_file(target, lambda write: write(b"new"), replace_existing=False)
    assert target.read_bytes() == b"data"
    write_file(target, lambda write: write(b"new"), replace_existing=True)
    assert target.read_bytes() == b"new"
    assert not list(target.parent.glob("*.part"))


def test_write_file_removes_partial_data(tmp_path):
    def failing(write):
        write(b"half")
        raise OSError("disk full")

    with pytest.raises(OSError, match="disk full"):
        write_file(tmp_path / "f.bin", failing, replace_existing=False)
    assert list(tmp_path.iterdir()) == []


def test_write_file_rejects_folder_targets(tmp_path):
    with pytest.raises(IsADirectoryError):
        write_file(tmp_path, lambda write: None, replace_existing=True)


def test_quantity_unit_attributes_follow_dimension():
    energy = u.Quantity(-1.7304e-18, "joule")
    assert energy.to("eV").magnitude == pytest.approx(-10.8003, abs=1e-4)
    assert energy.magnitude == -1.7304e-18
    assert isinstance(energy, pint.Quantity)


def test_quantity_converts_lists_offsets_and_compound_units():
    assert np.allclose(u.Quantity([[0, 2.715e-10]], "meter").to("angstrom").magnitude, [[0.0, 2.715]])
    assert np.allclose(u.Quantity([723.0], u.kelvin).to("degC").magnitude, [449.85])
    force = u.Quantity(1.602176634e-9, "newton").to(u.eV / u.angstrom)
    assert force.magnitude == pytest.approx(1.0)          # 1 eV/Å = 1.602e-9 N
    with pytest.raises(pint.DimensionalityError):
        u.Quantity(1, "joule").to(u.meter)


def test_quantity_compares_and_combines_with_units():
    energy = u.Quantity(-1.7304e-18, "joule")
    assert energy < -10 * u.eV and energy > -11 * u.eV
    assert (energy + 0.002 * u.eV).to(u.eV).magnitude == pytest.approx(-10.7983, abs=1e-4)
    assert (energy / 2).to(u.eV).magnitude == pytest.approx(-5.4002, abs=1e-4)
    with pytest.raises(ValueError):
        energy < -10


def test_unit_lookup_and_suggestions():
    assert u.unit("eV / angstrom") == u.eV / u.angstrom
    with pytest.raises(ValueError, match="Unknown unit"):
        u.unit("parsec_per_banana")
    with pytest.raises(AttributeError):
        u.eVv
