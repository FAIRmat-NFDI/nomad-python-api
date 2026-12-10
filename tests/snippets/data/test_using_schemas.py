"""Executable examples for "Using schemas: every case" (docs/user/data/using-schemas.md)."""

import sys
import warnings
from pathlib import Path

import pytest
from nomad.datamodel.data import EntryData
from nomad.metainfo import Quantity

from nomad_python_api.data import Entry, Project

sys.path.insert(0, str(Path(__file__).parent / "fixtures" / "oasis_plugins"))   # stand-in plugins

pytestmark = pytest.mark.snippet


class HisPy(EntryData):
    """User 1's sample, written in a notebook."""

    sample_id = Quantity(type=str)
    thickness = Quantity(type=float, unit="nm")


@pytest.fixture
def plugins_installed(monkeypatch):
    """Treat the stand-in plugins as pip-installed (NOMAD imports them by name)."""
    from nomad_python_api.data import _schemas

    real = _schemas._importable
    monkeypatch.setattr(_schemas, "_importable",
                        lambda cls: cls.__module__.split(".")[0] in ("zeiss_lab", "sim_lab", "wk_lab") or real(cls))


@pytest.fixture
def cache(tmp_path, monkeypatch):
    """A per-user schema cache in a temporary folder."""
    import sys

    from nomad_python_api import schema_tools

    monkeypatch.setattr(schema_tools, "schema_cache_dir", lambda: tmp_path / "cache" / "schemas")
    monkeypatch.setattr(sys, "path", list(sys.path))     # enable_schema_cache() adds this test's folder
    yield tmp_path / "cache" / "schemas"
    for name in [m for m in sys.modules if m == "nomad_schemas" or m.startswith("nomad_schemas.")]:
        sys.modules.pop(name)


def _stored(client):
    project = Project("UP1", client=client)
    project.schemas.create(HisPy, file_name="his_py")
    entry = Entry.create(project=project, data=HisPy(sample_id="S-1", thickness=120.0), file_name="s_1")
    return project, entry


def test_own_class(client, capsys):
    # --8<-- [start:using_own]
    from nomad_python_api.data import Entry, Project

    project = Project("UP1", client=client)
    project.schemas.create(HisPy, file_name="his_py")       # store your class once

    entry = Entry.create(project=project, data=HisPy(sample_id="S-1", thickness=120.0),
                         schema=HisPy, file_name="s_1")      # schema= is optional here
    typed = Entry.get(entry.id, client=client, schema=HisPy)  # Entry[HisPy] for the editor
    print(typed.data.sample_id, typed.data.thickness)
    # --8<-- [end:using_own]

    assert capsys.readouterr().out.splitlines() == ["S-1 120.0 nanometer"]


def test_unknown_class(client, capsys):
    class Draft(EntryData):
        note = Quantity(type=str)

    # --8<-- [start:using_unknown]
    from nomad_python_api.exceptions import SchemaNotStoredError

    try:
        Entry.create(project=Project("UP1", client=client), data=Draft(note="x"), file_name="draft")
    except SchemaNotStoredError as error:
        print(error)
    # --8<-- [end:using_unknown]

    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("Draft: NOMAD cannot find")
    assert [line.strip()[:20] for line in out[1:]] == [
        "- store it once, the", "- use a stored schem", "- put the definition"]


def test_someone_elses_schema_without_files(client, capsys):
    _, used = _stored(client)
    schema_entry = Project("UP1", client=client)["his_py.archive.json"].entry
    definition_id = next(d["definition_id"] for d in client.entries.get(used.id).data["section_defs"]
                         if d["definition_qualified_name"].endswith(".HisPy"))
    # --8<-- [start:using_no_files]
    mine = Project("UPL", client=client)                       # your project, user 1's schema
    values = {"sample_id": "S-7", "thickness": 95.0}           # no class needed: a dict is checked

    a = Entry.create(project=mine, data=values, schema=definition_id, file_name="s_7")
    b = Entry.create(project=mine, data=values, schema=f"entry_id:{schema_entry.id}.HisPy", file_name="s_8")
    c = Entry.create(project=mine, data=values, schema=schema_entry, file_name="s_9")
    for entry in (a, b, c):
        print(client.data.schema_package(entry).path, entry.data.thickness)
    # --8<-- [end:using_no_files]

    assert capsys.readouterr().out.splitlines() == ["his_py.archive.json 95.0 nanometer"] * 3


def test_read_with_any_schema_form(client, capsys):
    _, entry = _stored(client)
    schema_entry = Project("UP1", client=client)["his_py.archive.json"].entry
    definition_id = next(d["definition_id"] for d in client.entries.get(entry.id).data["section_defs"]
                         if d["definition_qualified_name"].endswith(".HisPy"))
    # --8<-- [start:using_read_forms]
    forms = [
        None,                                            # nothing: typed from the stored schema
        HisPy,                                           # a class (Entry[HisPy] for the editor)
        definition_id,                                   # NOMAD's definition ID
        f"entry_id:{schema_entry.id}.HisPy",             # NOMAD's qualified name
        schema_entry,                                    # the schema file's entry
        client.data.schema_package(schema_entry),        # the schema package
        "../uploads/UP1/raw/his_py.archive.json#/definitions/section_definitions/0",
        "nomad.datamodel.data.EntryData",                # a base class by name
    ]
    for form in forms:
        print(Entry.get(entry.id, client=client, schema=form).data.sample_id, end=" ")
    # --8<-- [end:using_read_forms]

    assert capsys.readouterr().out.split() == ["S-1"] * 8


def test_class_handed_over(client, capsys):
    _, entry = _stored(client)
    entry_id = entry.id
    # --8<-- [start:using_handed_over]
    # User 2 got user 1's class as code (same name and fields), not generated by the SDK.
    class HisPy(EntryData):
        sample_id = Quantity(type=str)
        thickness = Quantity(type=float, unit="nm")

    entry = Entry.get(entry_id, client=client, schema=HisPy)     # same fields: accepted
    print(entry.data.sample_id)
    print(client.data.check_schema(HisPy, entry))                # check without raising
    # --8<-- [end:using_handed_over]

    # --8<-- [start:using_handed_over_changed]
    from nomad_python_api.exceptions import SchemaMismatchError

    class HisPy(EntryData):                                       # an older copy
        sample_id = Quantity(type=str)
        operator = Quantity(type=str)

    check = client.data.check_schema(HisPy, entry)
    print(check.ok, check.differences)
    try:
        Entry.get(entry_id, client=client, schema=HisPy)
    except SchemaMismatchError as error:
        print(type(error).__name__)
    # --8<-- [end:using_handed_over_changed]

    out = capsys.readouterr().out.splitlines()
    assert out[0] == "S-1"
    assert out[1] == "matches his_py.archive.json in project UP1"
    assert out[2] == ("False ('HisPy.operator: only in your class', 'HisPy.thickness: only in the stored schema')")
    assert out[3] == "SchemaMismatchError"


def test_plugins(client, plugins_installed, nomad_data, capsys):
    # --8<-- [start:using_plugins]
    plugins = client.data.plugins
    ZeissSample = plugins.zeiss_lab.ZeissSample             # the installed plugin's own class

    project = Project("UP1", client=client)
    entry = Entry.create(project=project, data=ZeissSample(name="Wafer W-03", thickness=120.0),
                         file_name="wafer_w03")              # fields compared with the deployment's first
    read = Entry.get(entry.id, client=client, schema=plugins.zeiss_lab)   # "data from this plugin"
    print(type(read.data).__name__, read.data.thickness)
    # --8<-- [end:using_plugins]

    from zeiss_lab.schema import ZeissSample as Imported

    assert ZeissSample is Imported
    assert capsys.readouterr().out.splitlines() == ["ZeissSample 120.0 nanometer"]


def test_plugin_differs_from_the_deployment(client, plugins_installed, nomad_data, capsys):
    from zeiss_lab.schema import ZeissSample

    nomad_data.plugin_fields["zeiss_lab.schema.ZeissSample"] = {"thickness", "substrate", "orientation"}
    project = Project("UP1", client=client)
    # --8<-- [start:using_plugin_differs]
    from nomad_python_api.exceptions import SchemaMismatchError

    try:
        Entry.create(project=project, data=ZeissSample(name="W-04"), file_name="wafer_w04")
    except SchemaMismatchError as error:
        print(error)
    print(client.data.check_schema(ZeissSample).ok)
    # --8<-- [end:using_plugin_differs]

    out = capsys.readouterr().out.splitlines()
    assert "ZeissSample.orientation: only in the deployment's zeiss_lab" in out[0]
    assert "nomad-api plugins sync --url" in out[0] and "--only zeiss_lab" in out[0]
    assert out[1] == "False"
    entry = Entry.create(project=project, data=ZeissSample(name="W-04"), file_name="wafer_w04",
                         check_deployment=False)
    assert entry.data.name == "W-04"


def test_plugin_missing(client, plugins_installed, nomad_data):
    from zeiss_lab.schema import ZeissSample

    from nomad_python_api.exceptions import PluginNotInstalledError, SchemaNotStoredError

    nomad_data.missing_plugins.add("zeiss_lab")
    with pytest.raises(SchemaNotStoredError, match="does not have this class"):
        Entry.create(project=Project("UP1", client=client), data=ZeissSample(name="W"), file_name="w")
    with pytest.raises(PluginNotInstalledError, match="nomad-api plugins sync --url .* --only hu_lab"):
        client.data.plugins.hu_lab
    assert not hasattr(client.data.plugins, "hu_lab")


def test_custom_schemas_namespace(client, cache, capsys):
    project_a, _ = _stored(client)
    project_b = Project("UPL", client=client)
    project_b.schemas.create(HisPy, file_name="his_py")
    for project in (project_a, project_b):
        client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True)
    a_entry = project_a["his_py.archive.json"].entry.id
    # --8<-- [start:using_namespace]
    custom = client.data.custom_schemas                   # this deployment's cached schemas
    for item in custom.list():
        print(item.module, item.key)
    try:
        custom.HisPy                                      # two cached schemas define HisPy
    except LookupError as error:
        print(error.args[0].splitlines()[0])
    exact = custom[f"entry_id:{a_entry}.HisPy"]           # exact, always unique
    print(exact.__name__, client.data.check_schema(exact).ok)
    # --8<-- [end:using_namespace]

    out = capsys.readouterr().out.splitlines()
    modules = sorted(line.split()[0] for line in out[:2])
    assert all(m.startswith("his_py_") for m in modules) and modules[0] != modules[1]
    assert all(line.split()[1].startswith("entry_id:") and line.endswith(".HisPy") for line in out[:2])
    assert out[2] == "2 cached schemas define 'HisPy'; name one exactly:"
    assert out[3] == "HisPy True"
    module = next(item.module for item in custom.list() if item.origin.upload_id == "UP1")
    assert getattr(custom, module).HisPy is custom[f"entry_id:{a_entry}.HisPy"]
    assert custom.find(project="UPL")[0] is not custom[f"entry_id:{a_entry}.HisPy"]


def test_cached_module_types_reads(client, cache, capsys):
    project, entry = _stored(client)
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    # --8<-- [start:using_cached]
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()                       # or once: nomad-api schema generate ... --cache --yes
    from nomad_schemas.lab import HisPy         # static types for the editor

    typed = Entry.get(entry.id, client=client, schema=HisPy)
    print(typed.data.sample_id, client.data.custom_schemas.HisPy is HisPy)
    # --8<-- [end:using_cached]

    assert capsys.readouterr().out.splitlines() == ["S-1 True"]


def test_cached_class_is_the_runtime_class(client, cache, capsys):
    project, entry = _stored(client)
    client.data._origins.clear()                # a fresh session: HisPy only in the cached module
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    # --8<-- [start:using_isinstance]
    from nomad_schemas.lab import HisPy

    data = Entry.get(entry.id, client=client).data        # no schema=
    print(isinstance(data, HisPy), data.sample_id)
    match data:
        case HisPy(sample_id=sample):
            print("a HisPy sample:", sample)
    # --8<-- [end:using_isinstance]

    assert capsys.readouterr().out.splitlines() == ["True S-1", "a HisPy sample: S-1"]
    data.sample_id = "S-9"
    Entry(entry.id, client=client).save_changes()
    saved = Entry(entry.id, client=client).refresh().data
    assert isinstance(saved, HisPy) and saved.sample_id == "S-9"
    assert client.data.check_schema(HisPy).ok


def test_several_local_classes_need_schema(client, cache):
    project, entry = _stored(client)                    # HisPy stored here, in this session
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.lab import HisPy as CachedHisPy

    plain = Entry.get(entry.id, client=client).data     # two local classes: no guess, NOMAD's class
    assert not isinstance(plain, (HisPy, CachedHisPy)) and plain.sample_id == "S-1"
    # NOMAD's class, unchanged → read again as the class schema= names
    assert isinstance(Entry.get(entry.id, client=client, schema=CachedHisPy).data, CachedHisPy)


def test_rebinding_to_another_class_is_refused(client, cache, capsys):
    from nomad_python_api.exceptions import SchemaBindingConflictError

    project, entry = _stored(client)                    # HisPy stored here, in this session
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.lab import HisPy as CachedHisPy

    held = Entry.get(entry.id, client=client, schema=CachedHisPy).data
    # --8<-- [start:using_binding_conflict]
    try:
        Entry.get(entry.id, client=client, schema=HisPy)   # the same stored schema, another class
    except SchemaBindingConflictError as error:
        print(error.bound.rsplit(".", 1)[-1], "->", error.requested.rsplit(".", 1)[-1], error.unsaved)
    Entry(entry.id, client=client).refresh()                # forget the loaded data, then choose again
    print(type(Entry.get(entry.id, client=client, schema=HisPy).data).__module__)
    # --8<-- [end:using_binding_conflict]

    assert capsys.readouterr().out.splitlines() == ["HisPy -> HisPy False", "test_using_schemas"]
    assert isinstance(held, CachedHisPy)


def test_rebinding_with_unsaved_changes_is_refused(client, cache):
    from nomad_python_api.exceptions import SchemaBindingConflictError

    project, entry = _stored(client)
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.lab import HisPy as CachedHisPy

    plain = Entry.get(entry.id, client=client).data     # NOMAD's class (two local classes, no schema=)
    plain.sample_id = "edited"
    with pytest.raises(SchemaBindingConflictError) as caught:
        Entry.get(entry.id, client=client, schema=CachedHisPy)
    assert caught.value.unsaved and "entry.save_changes()" in str(caught.value)
    assert Entry(entry.id, client=client).data.sample_id == "edited"     # nothing lost
    assert isinstance(caught.value, TypeError)


def test_changed_schema_is_not_read_as_the_cached_class(client, cache):
    project, _ = _stored(client)
    client.data._origins.clear()
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="old_lab")

    class HisPyV2(EntryData):
        sample_id = Quantity(type=str)
        operator = Quantity(type=str)

    HisPyV2.m_def.name = "HisPy"
    project.schemas.create(HisPyV2, file_name="his_py", replace_existing=True)
    client.data._origins.clear()
    client.data.refresh()
    newer = Entry.create(project=project, data={"sample_id": "S-2", "operator": "ann"},
                         schema=project.schemas.packages[0], file_name="s_2")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.old_lab import HisPy as Old

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        data = Entry(newer.id, client=client).refresh().data
    assert not isinstance(data, Old) and data.operator == "ann"


def test_stale_cached_module_warns(client, cache):
    project, _ = _stored(client)
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="old_lab")

    class HisPyV2(EntryData):
        sample_id = Quantity(type=str)
        thickness = Quantity(type=float, unit="nm")
        operator = Quantity(type=str)

    HisPyV2.m_def.name = "HisPy"
    project.schemas.create(HisPyV2, file_name="his_py", replace_existing=True)
    client.data.refresh()
    newer = Entry.create(project=project, data={"sample_id": "S-2", "operator": "ann"},
                         schema=project.schemas.packages[0], file_name="s_2")
    client.data.custom_schemas.list()                       # imports the cached modules
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        Entry(newer.id, client=client).refresh().data
    assert any("old_lab.HisPy differs" in str(w.message) and "--cache --force" in str(w.message) for w in caught)


def test_of_type_by_id_and_name(client):
    _, entry = _stored(client)
    definition_id = next(d["definition_id"] for d in client.entries.get(entry.id).data["section_defs"]
                         if d["definition_qualified_name"].endswith(".HisPy"))
    qualified = next(d["definition_qualified_name"] for d in client.entries.get(entry.id).data["section_defs"]
                     if d["definition_qualified_name"].endswith(".HisPy"))
    assert [e.id for e in client.data.entries.of_type(definition_id)] == [entry.id]
    assert [e.id for e in client.data.entries.of_type(qualified)] == [entry.id]


def test_wrong_schema_forms(client):
    from nomad_python_api.exceptions import DataModelMismatchError

    _, entry = _stored(client)
    with pytest.raises(DataModelMismatchError):
        Entry.get(entry.id, client=client, schema="entry_id:OTHER.HisPy")
    with pytest.raises(DataModelMismatchError):
        Entry.get(entry.id, client=client, schema="nomad.datamodel.metainfo.eln.ELNSample")
    with pytest.raises(ValueError, match="'embed' is for writing"):
        Entry.get(entry.id, client=client, schema="embed")
    with pytest.raises(ValueError, match="schema='nonsense'"):
        Entry.create(project=Project("UP1", client=client), data={"x": 1}, schema="nonsense", file_name="n")
    with pytest.raises(ValueError, match="section inside"):
        Entry.create(project=Project("UP1", client=client), data={"x": 1}, schema="entry_id:E.A.B",
                     file_name="n")


@pytest.mark.parametrize(("spec", "expected"), [
    ({"nomad_type": "float64", "type": "number", "unit": "micrometer"},
     "ZeissSample.thickness: the unit is nanometer in your installed zeiss_lab, micrometer on the deployment"),
    ({"nomad_type": "int32", "type": "integer", "unit": "nanometer"},
     "ZeissSample.thickness: the type is float64 in your installed zeiss_lab, int32 on the deployment"),
    ({"nomad_type": "float64", "type": "array", "minItems": 3, "maxItems": 3,
      "items": {"type": "number", "unit": "nanometer"}},
     "ZeissSample.thickness: the shape is scalar in your installed zeiss_lab, [3] on the deployment"),
])
def test_plugin_type_unit_and_shape_are_compared(client, plugins_installed, nomad_data, spec, expected):
    from zeiss_lab.schema import ZeissSample

    from nomad_python_api.exceptions import SchemaMismatchError

    nomad_data.plugin_properties["zeiss_lab.schema.ZeissSample"] = {"thickness": spec}
    check = client.data.check_schema(ZeissSample)
    assert not check.ok and list(check.differences) == [expected]
    with pytest.raises(SchemaMismatchError, match=expected.split(":")[1].strip()[:20]):
        Entry.create(project=Project("UP1", client=client), data=ZeissSample(name="W"), file_name="w")


def test_equivalent_units_are_not_a_difference(client, plugins_installed, nomad_data):
    from zeiss_lab.schema import ZeissSample

    nomad_data.plugin_properties["zeiss_lab.schema.ZeissSample"] = {
        "thickness": {"nomad_type": "float64", "type": "number", "unit": "nm"}}   # nanometer, spelled short
    assert client.data.check_schema(ZeissSample).ok


@pytest.mark.parametrize("round_", range(5))
def test_concurrent_binding_binds_one_class(client, cache, monkeypatch, round_):
    """Two threads bind one entry to two classes at once: one wins, the other gets the conflict."""
    import threading
    import time

    from nomad_python_api.exceptions import SchemaBindingConflictError

    project, entry = _stored(client)                    # HisPy stored here, in this session
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.lab import HisPy as CachedHisPy

    operations = type(client.entries)
    slow = operations.get_archive

    def get_archive(self, *args, **kwargs):             # keep both threads in flight
        time.sleep(0.05)
        return slow(self, *args, **kwargs)

    monkeypatch.setattr(operations, "get_archive", get_archive)
    Entry(entry.id, client=client)._archive = None      # a fresh entry: nothing loaded or chosen
    start = threading.Barrier(2)
    results: dict[str, object] = {}

    def bind(model):
        start.wait()
        try:
            data = Entry.get(entry.id, client=client, schema=model).data
            results[model.__module__] = ("ok", data, model)
        except SchemaBindingConflictError as error:
            results[model.__module__] = ("conflict", error, model)

    threads = [threading.Thread(target=bind, args=(model,)) for model in (HisPy, CachedHisPy)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    outcomes = sorted(kind for kind, _, _ in results.values())
    assert outcomes == ["conflict", "ok"], results
    kind, data, model = next(r for r in results.values() if r[0] == "ok")
    assert isinstance(data, model)                                      # the winner got its class
    assert isinstance(Entry(entry.id, client=client).data, model)       # and it is the one bound
    assert Entry(entry.id, client=client).data is data


def test_enum_change_is_not_read_as_the_cached_class(client, cache):
    """Same field names and types, other enum values: not the same schema version."""
    from nomad.metainfo import MEnum

    class Coated(EntryData):
        sample_id = Quantity(type=str)
        coating = Quantity(type=MEnum("gold", "silver"))

    project = Project("UP1", client=client)
    project.schemas.create(Coated, file_name="coated")
    client.data._origins.clear()
    client.data.schema_package(project, path="coated.archive.json").to_module(cache=True, name="coated_v1")

    class CoatedV2(EntryData):
        sample_id = Quantity(type=str)
        coating = Quantity(type=MEnum("gold", "silver", "carbon"))

    CoatedV2.m_def.name = "Coated"
    project.schemas.create(CoatedV2, file_name="coated", replace_existing=True)
    client.data._origins.clear()
    client.data.refresh()
    entry = Entry.create(project=project, data={"sample_id": "C-1", "coating": "carbon"},
                         schema=project.schemas.packages[0], file_name="c_1")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.coated_v1 import Coated as CachedV1

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        data = Entry(entry.id, client=client).refresh().data
    assert not isinstance(data, CachedV1) and data.coating == "carbon"
    assert any("coated_v1.Coated differs" in str(w.message) and "carbon" in str(w.message) for w in caught)


def test_cached_class_without_deployment_needs_schema(client, cache):
    from nomad_python_api.data._schema_arg import origin_of, register_schema_origin

    project, entry = _stored(client)
    client.data._origins.clear()
    client.data.schema_package(project, path="his_py.archive.json").to_module(cache=True, name="lab")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.lab import HisPy as CachedHisPy

    register_schema_origin(CachedHisPy, **{**origin_of(CachedHisPy).__dict__, "endpoint": None})
    assert not isinstance(Entry.get(entry.id, client=client).data, CachedHisPy)     # not picked by itself
    assert isinstance(Entry.get(entry.id, client=client, schema=CachedHisPy).data, CachedHisPy)


def test_stored_lab_package_class_is_recorded(client, tmp_path, monkeypatch):
    """A lab package installed here (not on the deployment), stored in a project: data refers to the stored file."""
    import importlib
    import json

    from nomad_python_api.data import _schemas
    from nomad_python_api.data._schema_arg import origin_for

    (tmp_path / "my_lab").mkdir()
    (tmp_path / "my_lab" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "my_lab" / "schema.py").write_text(
        "from nomad.datamodel.data import EntryData\n"
        "from nomad.metainfo import MSection, Quantity, SubSection\n"
        "class LabBase(EntryData):\n    operator = Quantity(type=str)\n"
        "class Layer(MSection):\n    thickness = Quantity(type=float, unit='nm')\n"
        "class LabSample(LabBase):\n    sample_id = Quantity(type=str)\n"
        "    layers = SubSection(sub_section=Layer, repeats=True)\n", encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    real = _schemas._importable
    monkeypatch.setattr(_schemas, "_importable",            # as if pip-installed here
                        lambda cls: cls.m_def.qualified_name().startswith("my_lab.") or real(cls))
    schema = importlib.import_module("my_lab.schema")
    try:
        project = Project("UP1", client=client)
        project.schemas.create(schema.LabBase, schema.Layer, schema.LabSample, file_name="my_lab")
        assert origin_for(client.data, schema.LabSample).path == "my_lab.archive.json"

        entry = Entry.create(project=project, file_name="m_1",
                             data=schema.LabSample(sample_id="M-1", operator="ann",
                                                   layers=[schema.Layer(thickness=5.0)]))
        written = json.loads(project["m_1.archive.json"].read_text())["data"]["m_def"]
        assert written.endswith("/raw/my_lab.archive.json#/definitions/section_definitions/2")  # not my_lab.schema…

        Entry(entry.id, client=client).refresh()
        data = Entry.get(entry.id, client=client).data
        assert isinstance(data, schema.LabSample) and isinstance(data.layers[0], schema.Layer)
        assert data.operator == "ann" and data.layers[0].thickness.magnitude == 5.0
    finally:
        sys.modules.pop("my_lab.schema", None)
        sys.modules.pop("my_lab", None)


def test_nomad_and_plugin_classes_are_not_redirected(client):
    from nomad.datamodel.metainfo.eln import ELNSample

    from nomad_python_api.data._schemas import _record_origins

    _record_origins(Project("UP1", client=client), [ELNSample], "eln.archive.json", "E1")
    assert ELNSample not in client.data._origins


def test_nested_sections_of_a_stored_schema_round_trip(client):
    """Subsections of a schema file's class are written so NOMAD resolves them (not as `lab.Layer`)."""
    import json

    from nomad.metainfo import MSection, SubSection

    class Layer(MSection):
        thickness = Quantity(type=float, unit="nm")

    class CoatedLayer(Layer):
        coating = Quantity(type=str)

    class Stack(EntryData):
        name = Quantity(type=str)
        layers = SubSection(sub_section=Layer, repeats=True)

    project = Project("UP1", client=client)
    project.schemas.create(Layer, CoatedLayer, Stack, file_name="stack")
    entry = Entry.create(project=project, file_name="st_1",
                         data=Stack(name="A", layers=[Layer(thickness=5.0), CoatedLayer(thickness=2.0, coating="Au")]))
    layers = json.loads(project["st_1.archive.json"].read_text())["data"]["layers"]
    assert "m_def" not in layers[0]                                                   # the declared class
    assert layers[1]["m_def"].endswith("/raw/stack.archive.json#/definitions/section_definitions/1")

    Entry(entry.id, client=client).refresh()
    data = Entry.get(entry.id, client=client).data
    assert isinstance(data, Stack) and type(data.layers[0]) is Layer and type(data.layers[1]) is CoatedLayer
    assert data.layers[1].coating == "Au"


def test_storing_a_class_without_the_classes_it_uses_is_refused(client):
    from nomad.metainfo import MSection, SubSection

    class Layer(MSection):
        thickness = Quantity(type=float)

    class Stack(EntryData):
        layers = SubSection(sub_section=Layer, repeats=True)

    with pytest.raises(ValueError, match=r"use Layer, which is not among them; pass it too"):
        Project("UP1", client=client).schemas.create(Stack, file_name="stack_only")


@pytest.mark.parametrize("failure", ["forbidden", "server error", "unreachable"])
def test_unknown_deployment_check_is_not_a_match(client, plugins_installed, nomad_data, failure):
    from zeiss_lab.schema import ZeissSample

    from nomad_python_api.data import SchemaCheckStatus

    if failure == "unreachable":
        nomad_data.schemas_unreachable = True
    else:
        nomad_data.schemas_status = 403 if failure == "forbidden" else 500
    check = client.data.check_schema(ZeissSample)
    assert check.status is SchemaCheckStatus.UNKNOWN and not check.ok and not check
    assert check.reason and str(check).startswith("not compared with the deployment's zeiss_lab.schema.ZeissSample")
    assert "NOMAD decides" in str(check)

    project = Project("UP1", client=client)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        first = Entry.create(project=project, data=ZeissSample(name="W-05"), file_name="w05")    # still written
        Entry.create(project=project, data=ZeissSample(name="W-06"), file_name="w06")
    notes = [w for w in caught if "was not compared" in str(w.message)]
    assert first.data.name == "W-05" and len(notes) == 1 and "NOMAD decides" in str(notes[0].message)


def test_match_and_mismatch_statuses(client, plugins_installed, nomad_data):
    from zeiss_lab.schema import ZeissSample

    from nomad_python_api.data import SchemaCheckStatus

    assert client.data.check_schema(ZeissSample).status is SchemaCheckStatus.MATCH
    nomad_data.plugin_fields["zeiss_lab.schema.ZeissSample"] = {"thickness"}
    client.data.refresh()
    from nomad_python_api.data._packages import Schema

    for obj in list(client.data._objects.values()):
        if isinstance(obj, Schema):
            obj.refresh()
    check = client.data.check_schema(ZeissSample)
    assert check.status is SchemaCheckStatus.MISMATCH and check.differences


def test_stored_schema_with_subsections_reads_without_local_classes(client):
    """NOMAD resolves references inside the stored file (`#/definitions/...`), not only the SDK's registry."""
    import json

    from nomad.metainfo import MSection, SubSection

    class Layer(MSection):
        thickness = Quantity(type=float, unit="nm")

    class Stack(EntryData):
        name = Quantity(type=str)
        layers = SubSection(sub_section=Layer, repeats=True)

    project = Project("UP1", client=client)
    project.schemas.create(Layer, Stack, file_name="stack")
    stored = json.loads(project["stack.archive.json"].read_text())["definitions"]["section_definitions"]
    assert stored[1]["sub_sections"][0]["sub_section"] == "#/definitions/section_definitions/0"
    entry = Entry.create(project=project, data=Stack(name="S", layers=[Layer(thickness=1.0)]), file_name="st")
    client.data._origins.clear()                         # another session: nothing local
    data = Entry(entry.id, client=client).refresh().data
    assert type(data).__name__ == "Stack" and data.layers[0].thickness.magnitude == 1.0


def _stack_classes():
    from nomad.metainfo import MSection, SubSection

    class Layer(MSection):
        thickness = Quantity(type=float, unit="nm")

    class CoatedLayer(Layer):
        coating = Quantity(type=str)

    class Stack(EntryData):
        name = Quantity(type=str)
        layers = SubSection(sub_section=Layer, repeats=True)

    return Layer, CoatedLayer, Stack


def test_saving_changes_writes_nested_references_nomad_resolves(client):
    """save_changes must not write a nested class as "<file>.CoatedLayer@<id>" (Central cannot resolve it)."""
    import json

    Layer, CoatedLayer, Stack = _stack_classes()
    project = Project("UP1", client=client)
    project.schemas.create(Layer, CoatedLayer, Stack, file_name="stack")
    entry = Entry.create(project=project, file_name="st",
                         data=Stack(name="A", layers=[Layer(thickness=1.0), CoatedLayer(thickness=2.0, coating="Au")]))
    client.data._origins.clear()                                   # another session: NOMAD's classes
    entry = Entry(entry.id, client=client).refresh()
    entry.data.name = "A-edited"
    entry.save_changes()
    saved = json.loads(project["st.archive.json"].read_text())["data"]
    assert saved["name"] == "A-edited" and "m_def" not in saved["layers"][0]
    assert saved["layers"][1]["m_def"].endswith("raw/stack.archive.json#/definitions/section_definitions/1")
    assert "@" not in json.dumps(saved)


def test_a_module_cached_after_reading_is_used_after_refresh(client, cache):
    Layer, CoatedLayer, Stack = _stack_classes()
    project = Project("UP1", client=client)
    project.schemas.create(Layer, CoatedLayer, Stack, file_name="stack")
    entry = Entry.create(project=project, file_name="st", data=Stack(name="A", layers=[CoatedLayer(thickness=2.0)]))
    client.data._origins.clear()
    first = Entry(entry.id, client=client).refresh().data          # nothing local yet: NOMAD's class
    client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.stack_mod import CoatedLayer as CachedCoated, Stack as CachedStack

    again = Entry(entry.id, client=client).refresh().data
    assert not isinstance(first, CachedStack)
    assert isinstance(again, CachedStack) and isinstance(again.layers[0], CachedCoated)


def test_nested_sections_are_the_classes_you_import(client, cache):
    """A generated module's classes refer to each other: nested data and subclasses are its own classes."""
    Layer, CoatedLayer, Stack = _stack_classes()
    project = Project("UP1", client=client)
    project.schemas.create(Layer, CoatedLayer, Stack, file_name="stack")
    entry = Entry.create(project=project, file_name="st",
                         data=Stack(name="A", layers=[Layer(thickness=1.0), CoatedLayer(thickness=2.0)]))
    client.data._origins.clear()
    with warnings.catch_warnings(record=True) as caught:                   # nothing local: NOMAD's classes
        warnings.simplefilter("always")
        plain = Entry(entry.id, client=client).refresh().data
    assert type(plain.layers[1]).__name__ == "CoatedLayer"
    assert not [w for w in caught if "not derived from its definition" in str(w.message)]

    client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.stack_mod import CoatedLayer as Coated, Layer as Plain, Stack as Cached

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        data = Entry(entry.id, client=client).refresh().data
    assert isinstance(data, Cached) and type(data.layers[0]) is Plain and type(data.layers[1]) is Coated
    assert issubclass(Coated, Plain) and all(isinstance(layer, Plain) for layer in data.layers)
    assert not [w for w in caught if "not derived from its definition" in str(w.message)]
