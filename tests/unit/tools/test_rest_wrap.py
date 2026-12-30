# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""``tools/rest_wrap.py``: its settings and overrides, how types are written, and the staleness check."""

from __future__ import annotations

import enum
import importlib.util
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import ModuleType
from typing import Any, Literal

import pytest
from nomad.app.v1.models.models import User
from nomad.app.v1.routers.datasets import DatasetResponse
from nomad.app.v1.routers.systems import FormatEnum

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope='module')
def rest_wrap() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        'rest_wrap', ROOT / 'tools' / 'rest_wrap.py'
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules['rest_wrap'] = (
        module  # dataclasses look their module up while the file runs
    )
    spec.loader.exec_module(module)
    return module


def test_the_committed_files_are_what_the_tool_writes() -> None:
    result = subprocess.run([sys.executable, 'tools/rest_wrap.py', 'sync', '--check'], cwd=ROOT,
                            capture_output=True, text=True, check=False)  # fmt: skip
    assert result.returncode == 0, result.stdout + result.stderr


def test_types_are_written_as_nomads_own_or_as_plain_python(rest_wrap: Any) -> None:
    write = rest_wrap.Types(rest_wrap.Models('nomad'))
    assert write(list[str] | None) == 'list[str] | None'
    assert write(dict[str, Any]) == 'dict[str, Any]'
    assert write(Literal['a', 'b']) == "Literal['a', 'b']"
    assert write(datetime) == 'datetime' and ('datetime', 'datetime') in write.std
    assert write(DatasetResponse) == 'DatasetResponse' and write.used == {
        'DatasetResponse'
    }
    model = write.models.by_type[DatasetResponse]
    assert (model.module, model.attribute, model.built) == (
        'nomad.app.v1.routers.datasets',
        'DatasetResponse',
        False,
    )


def test_types_nomad_builds_at_runtime(rest_wrap: Any) -> None:
    write = rest_wrap.Types(rest_wrap.Models('nomad'))
    assert (
        write(FormatEnum) == "Literal['cif', 'xyz', 'pdb']"
    )  # Enum("FormatEnum", ...): its values
    Local = enum.Enum('Local', {'a': 'a'})
    assert write(Local) == "Literal['a']" and write(object) == 'Any'
    assert (
        write(User) == 'Any'
    )  # assigned at runtime from the metainfo: imported from nomad-lab, typed Any
    model = write.models.by_type[User]
    assert (model.module, model.attribute, model.built) == (
        'nomad.app.v1.models.models',
        'User',
        True,
    )
    assert write.built == {'User'} and 'User' not in write.used


def test_models_with_the_same_name_get_unique_names(rest_wrap: Any) -> None:
    models = rest_wrap.Models('nomad')

    class A:
        pass

    class B:
        pass

    B.__name__ = A.__name__ = 'Pagination'
    names = [models.add(A, "nomad.app.v1.models", "Pagination").name,
             models.add(B, "nomad.app.v1.routers.entries", "Pagination").name,
             models.add(A, "nomad.app.v1.models", "Pagination").name]  # fmt: skip
    assert names == ['Pagination', 'EntriesPagination', 'Pagination']


def test_set_literals_are_sorted_so_the_output_never_depends_on_hashing(
    rest_wrap: Any,
) -> None:
    assert (
        rest_wrap._frozenset({'b:write', 'a:read'})
        == "frozenset({'a:read', 'b:write'})"
    )
    assert (
        rest_wrap._frozenset(set()) == 'frozenset()'
        and rest_wrap._frozenset(None) == 'None'
    )


def test_the_check_lists_changed_missing_and_extra_files(
    rest_wrap: Any, tmp_path: Path
) -> None:
    committed, written = tmp_path / 'committed', tmp_path / 'written'
    for folder in (committed, written):
        folder.mkdir()
        (folder / 'same.py').write_text('x = 1\n')
    (committed / 'changed.py').write_text('x = 1\n')
    (written / 'changed.py').write_text('x = 2\n')
    (committed / 'removed.py').write_text('')
    (written / 'added.py').write_text('')
    assert sorted(rest_wrap._differences(committed, written)) == [
        'added.py',
        'changed.py',
        'removed.py',
    ]


TINY_APP = """
from typing import Any

from fastapi import FastAPI, Security
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

oauth = OAuth2PasswordBearer(tokenUrl="token", scopes={"items:read": "", "items:write": ""})


def user(token: str = Security(oauth, scopes=["items:read"])) -> str:
    return token


class Item(BaseModel):
    name: str


class Stats(BaseModel):
    count: int


app = FastAPI()


@app.get("/items/{item_id}", tags=["items"], response_model=Item)
def get_item(item_id: int, who: str = Security(user, scopes=["items:write"])) -> Any: ...


@app.get("/items/{item_id}/events", tags=["items"], response_model=None)
def item_events(item_id: int) -> Any: ...


@app.get("/stats", tags=["items"], response_model=None)
def get_stats() -> Any: ...


@app.post("/items/query", tags=["items"], response_model=list[Item])
def query_items() -> Any: ...
"""


@pytest.fixture
def tiny_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """A FastAPI app outside NOMAD, with FastAPI's own Security(scopes=...); returns its module name."""
    (tmp_path / 'rest_wrap_tiny_app.py').write_text(TINY_APP)
    monkeypatch.syspath_prepend(tmp_path)
    monkeypatch.delitem(sys.modules, 'rest_wrap_tiny_app', raising=False)
    return 'rest_wrap_tiny_app'


def test_the_config_file_holds_nomads_settings_and_overrides(rest_wrap: Any) -> None:
    config = rest_wrap.load_config(rest_wrap.CONFIG)
    assert (config.app, config.distribution, config.models_package) == (
        'nomad.app.v1.main:app',
        'nomad-lab',
        'nomad',
    )
    assert config.security == ('fastapi', 'nomad') and config.group_by == 'module'
    assert config.streamed == {
        'GET /actions/{action_instance_id}/events',
        'GET /actions/{action_instance_id}/logs',
    }
    assert config.response_limits['GET /info'] == 64 * 1024 * 1024
    assert config.file_path_params == {'GET /entries/{entry_id}/raw/{path}': {'path'}}
    assert config.reference == 'docs/reference/api'


@pytest.mark.parametrize(
    ('key', 'endpoint', 'matches'),
    [
        ('GET /entries/{entry_id}/rawdir', 'GET /entries/{entry_id}/rawdir', True),
        ('GET /entries/{entry_id}/rawdir', 'POST /entries/{entry_id}/rawdir', False),
        ('POST /**/query', 'POST /entries/query', True),
        ('POST /**/query', 'POST /entries/{entry_id}/archive/query', True),
        ('POST /**/query', 'POST /query', True),
        ('POST /**/query', 'POST /entries/query/edit', False),
        ('GET /uploads/*/raw', 'GET /uploads/{upload_id}/raw', True),
        ('GET /uploads/*/raw', 'GET /uploads/a/b/raw', False),
        ('* /info', 'GET /info', True),
        (
            'GET /entries.query',
            'GET /entriesXquery',
            False,
        ),  # the path is literal, not a regex
    ],
)
def test_override_keys_are_method_and_path_with_wildcards(
    rest_wrap: Any, key: str, endpoint: str, matches: bool
) -> None:
    assert (rest_wrap._pattern(key).fullmatch(endpoint) is not None) is matches


@pytest.mark.parametrize(
    'key', ['entries.get_entry_rawdir', 'FETCH /info', 'GET info', 'GET /a b']
)
def test_an_override_key_that_is_not_method_and_path_stops_the_tool(
    rest_wrap: Any, key: str
) -> None:
    with pytest.raises(SystemExit, match='is not'):
        rest_wrap._pattern(key)


def test_an_exact_key_wins_and_disagreeing_patterns_stop_the_tool(
    rest_wrap: Any,
) -> None:
    limits = {'GET /**': 1, 'GET /info': 2}
    assert (
        rest_wrap._override(limits, 'GET /info') == 2
        and rest_wrap._override(limits, 'GET /x') == 1
    )
    assert (
        rest_wrap._override({'GET /*': 1, '* /info': 1}, 'GET /info') == 1
    )  # patterns that agree
    with pytest.raises(SystemExit, match='different values; add an exact entry'):
        rest_wrap._override({'GET /*': 1, '* /info': 2}, 'GET /info')


@pytest.mark.parametrize(
    ('text', 'message'),
    [
        (
            '[source]\napp = "a:b"\ndistribution = "x"\n[overides]\n',
            r"unknown tables: \['overides'\]",
        ),
        (
            '[source]\napp = "a:b"\ndistribution = "x"\n[overrides]\nretry = []\n',
            r'unknown keys in \[overrides\]',
        ),
        (
            '[source]\napp = "a:b"\ndistribution = "x"\nsecurity = ["oauth"]\n',
            'unknown security styles',
        ),
        (
            '[source]\napp = "a:b"\ndistribution = "x"\ngroup_by = "path"\n',
            'unknown group_by',
        ),
        ('[source]\ndistribution = "x"\n', r"needs \['app'\]"),
        (
            '[source]\napp = "a:b"\ndistribution = "x"\n[overrides]\nstreamed = ["actions.action_logs"]\n',
            "'actions.action_logs' is not",
        ),  # fmt: skip
    ],
)
def test_the_config_refuses_what_it_does_not_know(
    rest_wrap: Any, tmp_path: Path, text: str, message: str
) -> None:
    path = tmp_path / 'rest_wrap.toml'
    path.write_text(text)
    with pytest.raises(SystemExit, match=message):
        rest_wrap.load_config(path)


def test_any_fastapi_app_with_security_scopes_streams_and_response_types(
    rest_wrap: Any, tiny_app: str
) -> None:
    config = rest_wrap.Config(app=f"{tiny_app}:app", distribution="fastapi", group_by="tag", models_package=tiny_app,
                              security=("fastapi",), streamed=frozenset({"GET /items/{item_id}/events"}),
                              retry_safe=frozenset({"POST /**/query"}),
                              response_types={"GET /**": f"{tiny_app}:Stats"})  # fmt: skip
    ops = {op.key: op for op in rest_wrap.collect(config)[0]}
    assert sorted(ops) == [
        'items.get_item',
        'items.get_stats',
        'items.item_events',
        'items.query_items',
    ]
    item, events, stats = (
        ops['items.get_item'],
        ops['items.item_events'],
        ops['items.get_stats'],
    )
    assert (item.scopes, item.login, item.returns) == (
        ['items:read', 'items:write'],
        True,
        'Item',
    )
    assert (
        ops['items.query_items'].retryable and not item.retryable
    )  # through the POST /**/query pattern
    assert (events.scopes, events.returns) == (
        None,
        'int',
    )  # streamed: sink=, the number of bytes
    assert 'binary=True' in rest_wrap._route(
        events
    ) and 'sink: Callable[[bytes], object]' in rest_wrap._operation(events, '0')
    assert (stats.returns, stats.response) == (
        'Stats',
        'Stats',
    )  # typed through the GET /** pattern
    # the pattern skipped GET /items/{item_id}, which declares Item, and the streamed events route
    table = rest_wrap.routes_table(list(ops.values()))
    assert table[0].split() == ["POST", "/items/query", "api/items/query_items.py", "->", "list[Item]",
                                "retry_safe;", "limit", "16", "MiB"]  # fmt: skip
    assert any(
        line.split()[:2] == ['GET', '/items/{item_id}/events']
        and 'binary/streamed' in line
        for line in table
    )


def test_an_override_the_app_makes_needless_or_cannot_match_stops_the_tool(
    rest_wrap: Any, tiny_app: str
) -> None:
    base = {
        'app': f'{tiny_app}:app',
        'distribution': 'fastapi',
        'group_by': 'tag',
        'models_package': tiny_app,
    }
    declared = rest_wrap.Config(
        **base, response_types={'GET /items/{item_id}': f'{tiny_app}:Stats'}
    )
    with pytest.raises(SystemExit, match='already declares .* remove the override'):
        rest_wrap.collect(declared)
    streamed = rest_wrap.Config(
        **base, streamed=frozenset({'GET /stats'}), response_types={'GET /stats': 'x:Y'}
    )
    with pytest.raises(SystemExit, match='is streamed'):
        rest_wrap.collect(streamed)
    for key in ('POST /items/{item_id}', 'GET /nothing/**'):
        unknown = rest_wrap.Config(**base, retry_safe=frozenset({key}))
        with pytest.raises(
            SystemExit, match='routes the app does not have.*rest_wrap.py routes'
        ):
            rest_wrap.collect(unknown)


def test_the_reference_pages_list_each_groups_operations_for_mkdocstrings(
    rest_wrap: Any, tiny_app: str, tmp_path: Path
) -> None:
    config = rest_wrap.Config(app=f"{tiny_app}:app", distribution="fastapi", group_by="tag", models_package=tiny_app,
                              security=("fastapi",))  # fmt: skip
    ops, models = rest_wrap.collect(config)
    rest_wrap.render_reference(tmp_path / 'pages', ops, models, '<!-- stamp -->')
    assert sorted(p.name for p in (tmp_path / 'pages').iterdir()) == [
        'index.md',
        'items.md',
    ]
    index = (tmp_path / 'pages' / 'index.md').read_text(encoding='utf-8')
    assert '| [Items](items.md) | `nomad_python_api.api.items` | 4 |' in index
    assert f'| `Item` | `{tiny_app}.Item` |' in index  # the models table
    page = (tmp_path / 'pages' / 'items.md').read_text(encoding='utf-8')
    assert page.startswith('# Items\n\n<!-- stamp -->\n')
    row = '| [`get_item`](#nomad_python_api.api.items.get_item) | `GET /items/{item_id}` | `Item` |'
    assert row + ' `items:read`, `items:write`, login |' in page
    assert '| `GET /stats` | `int` | public |' in page  # no reply model: read as bytes
    assert (
        '::: nomad_python_api.api.items.get_item\n    options:\n      members: [sync, sync_detailed]\n'
        in page
    )


def test_undocumented_parameters_still_get_a_description(
    rest_wrap: Any, tiny_app: str
) -> None:
    config = rest_wrap.Config(
        app=f'{tiny_app}:app',
        distribution='fastapi',
        group_by='tag',
        models_package=tiny_app,
    )
    item = next(op for op in rest_wrap.collect(config)[0] if op.name == 'get_item')
    assert '        item_id (int): Part of the path.' in rest_wrap._docstring(
        item, 'Item'
    )
