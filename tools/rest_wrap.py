# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""rest-wrap: typed operations for every route of a FastAPI app, in openapi-python-client's layout.

    uv run python tools/rest_wrap.py sync            # write src/nomad_python_api/api/, models/, and the reference pages
    uv run python tools/rest_wrap.py sync --check    # exit 1 if the committed files are stale

The app comes from ``rest_wrap.toml`` (for this package, NOMAD's ``nomad.app.v1.main:app`` in the
installed nomad-lab); nothing is downloaded. Per route the tool records what the app declares
(method, path, status, scopes, body kind, binary reply) and writes ``api/<group>/<operation>.py``
with ``sync`` and ``sync_detailed``, as openapi-python-client does. Bodies and replies are the
app's own classes, re-exported by ``models/``; no model is copied. What an app does not declare
comes from the overrides in ``rest_wrap.toml``. With ``[docs] reference`` set, the tool also writes
one reference page per group for mkdocstrings. See ``docs/reference/rest-wrap.md``.
"""

from __future__ import annotations

import argparse
import enum
import functools
import importlib
import importlib.metadata
import inspect
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import tomllib
import types
import typing
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date, datetime
from http import HTTPStatus
from pathlib import Path
from typing import Any

from fastapi import params
from fastapi.dependencies.models import Dependant
from fastapi.dependencies.utils import get_flat_dependant
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.security.base import SecurityBase
from pydantic import BaseModel
from starlette.responses import JSONResponse as StarletteJSON

ROOT = Path(__file__).resolve().parents[1]
_ARGS_TYPE_WIDTH = (
    60  # longer types are left out of a docstring's Args; the signature has them
)
PACKAGE = ROOT / 'src' / 'nomad_python_api'
CONFIG = Path(__file__).with_name('rest_wrap.toml')
OUTPUTS = ('api', 'models')  # the generated folders inside PACKAGE
_MiB = 1024 * 1024
RESERVED = {
    'client',
    'body',
    'files',
    'sink',
}  # generated parameter names an app parameter must not take

# --- settings and overrides: rest_wrap.toml ------------------------------------------------------

SECURITY_STYLES = ('fastapi', 'nomad')
GROUPINGS = ('module', 'tag')
_KEYS = {
    'source': {
        'app',
        'distribution',
        'group_by',
        'routers',
        'models_package',
        'security',
    },
    'overrides': {
        'retry_safe',
        'streamed',
        'file_path_params',
        'response_limits',
        'response_types',
    },
    'docs': {'reference'},
}


@dataclass(frozen=True)
class Config:
    """``rest_wrap.toml``: where the app is, how it is read, and what its declarations leave out."""

    app: str  # "module:attribute" of the FastAPI app
    distribution: str  # the installed package whose version the output records
    group_by: str = 'module'  # "module": the router module below `routers`; "tag": the route's first tag
    routers: str = ''  # the package holding the router modules, for group_by = "module"
    models_package: str = ''  # whose classes models/ re-exports ("" = any)
    security: tuple[str, ...] = ('fastapi',)  # where scopes come from (SECURITY_STYLES)
    retry_safe: frozenset[str] = (
        frozenset()
    )  # POSTs that only read: the client may replay them
    streamed: frozenset[str] = (
        frozenset()
    )  # replies read as a stream of bytes (sink=), whatever is declared
    file_path_params: dict[str, frozenset[str]] = field(
        default_factory=dict
    )  # path params holding a file path
    response_limits: dict[str, int] = field(
        default_factory=dict
    )  # largest JSON reply, in bytes
    response_types: dict[str, str] = field(
        default_factory=dict
    )  # "module:Class" for replies declared as nothing
    reference: str = (
        ''  # folder for the reference pages, relative to the repository ("" = none)
    )

    def routes(self) -> set[str]:
        """Every ``"METHOD /path"`` pattern the overrides name."""
        return set(self.retry_safe | self.streamed | self.file_path_params.keys()
                   | self.response_limits.keys() | self.response_types.keys())  # fmt: skip


METHODS = ('DELETE', 'GET', 'PATCH', 'POST', 'PUT')


@functools.cache
def _pattern(key: str) -> re.Pattern[str]:
    """An override key, ``"METHOD /path"`` as in openapi.json, as a regex on ``"METHOD /path"``.

    In the path, ``*`` stands for one segment and ``**`` for any number (``"POST /**/query"``);
    ``*`` as the method stands for any method. ``{name}`` segments are matched as written.
    """
    method, _, path = key.partition(' ')
    if method not in (*METHODS, '*') or not path.startswith('/') or ' ' in path:
        raise SystemExit(
            f'rest_wrap.toml: {key!r} is not "METHOD /path" (methods: {", ".join(METHODS)}, or *)'
        )
    segments = [s for s in path.split('/') if s]
    parts = ''.join(
        r'(?:/[^/]+)*' if s == '**' else r'/[^/]+' if s == '*' else '/' + re.escape(s)
        for s in segments
    )
    return re.compile(('[A-Z]+' if method == '*' else method) + ' ' + (parts or '/'))


def _matches(keys: Iterable[str], endpoint: str) -> list[str]:
    """The keys matching ``endpoint``; an exact key wins over patterns with ``*``."""
    found = [k for k in keys if _pattern(k).fullmatch(endpoint)]
    exact = [k for k in found if '*' not in k]
    return exact or found


def _override(table: dict[str, Any], endpoint: str) -> Any:
    """The value ``table`` holds for ``endpoint``; patterns that disagree stop the tool."""
    keys = _matches(table, endpoint)
    if len({repr(table[k]) for k in keys}) > 1:
        raise SystemExit(
            f'rest_wrap.toml: {keys} all match {endpoint!r} with different values; add an exact entry.'
        )
    return table[keys[0]] if keys else None


def load_config(path: Path) -> Config:
    """Read and check ``rest_wrap.toml``; unknown tables, keys, and values stop the tool."""
    with path.open('rb') as file:
        data = tomllib.load(file)

    def unknown(found: Iterable[str], allowed: Iterable[str], where: str) -> None:
        extra = sorted(set(found) - set(allowed))
        if extra:
            raise SystemExit(f'{path.name}: unknown {where}: {extra}')

    unknown(data, _KEYS, 'tables')
    source, overrides, docs = (
        data.get('source', {}),
        data.get('overrides', {}),
        data.get('docs', {}),
    )
    for table, values in (('source', source), ('overrides', overrides), ('docs', docs)):
        unknown(values, _KEYS[table], f'keys in [{table}]')
    missing = sorted({'app', 'distribution'} - set(source))
    if missing:
        raise SystemExit(f'{path.name}: [source] needs {missing}')
    unknown([source.get('group_by', 'module')], GROUPINGS, 'group_by')
    unknown(source.get('security', ['fastapi']), SECURITY_STYLES, 'security styles')
    config = Config(
        app=source['app'],
        distribution=source['distribution'],
        group_by=source.get('group_by', 'module'),
        routers=source.get('routers', ''),
        models_package=source.get('models_package', ''),
        security=tuple(source.get('security', ['fastapi'])),
        retry_safe=frozenset(overrides.get('retry_safe', ())),
        streamed=frozenset(overrides.get('streamed', ())),
        file_path_params={
            k: frozenset(v) for k, v in overrides.get('file_path_params', {}).items()
        },
        response_limits={
            k: int(v * _MiB) for k, v in overrides.get('response_limits', {}).items()
        },
        response_types=dict(overrides.get('response_types', {})),
        reference=docs.get('reference', ''),
    )
    for key in config.routes():
        _pattern(key)  # a malformed key stops the tool here, before the app is read
    return config


def _load(reference: str) -> Any:
    """The object named by ``"module:attribute"``."""
    module, _, attribute = reference.partition(':')
    if not attribute:
        raise SystemExit(f'{reference!r} is not "module:attribute"')
    return getattr(importlib.import_module(module), attribute)


# --- reading the app's routes ----------------------------------------------------------------------


def _dependencies(dependant: Dependant) -> Iterator[Dependant]:
    for dependency in dependant.dependencies:
        yield dependency
        yield from _dependencies(dependency)


def _security(route: APIRoute, styles: Iterable[str]) -> tuple[list[str] | None, bool]:
    """Scopes and login; ``None`` scopes when the route declares no security.

    - ``fastapi``: ``Security(dependency, scopes=[...])``; login when a security scheme
      (``OAuth2PasswordBearer``, ``HTTPBearer``, ...) refuses requests without credentials.
    - ``nomad``: NOMAD's ``Depends(get_current_user([...], allow_anonymous=...))``.
    """
    scopes: set[str] | None = None
    login = False
    for dependency in _dependencies(route.dependant):
        call = dependency.call
        if 'fastapi' in styles:
            if dependency.own_oauth_scopes:
                scopes = (scopes or set()) | set(dependency.own_oauth_scopes)
            if isinstance(call, SecurityBase) and getattr(call, 'auto_error', False):
                scopes, login = scopes or set(), True
        if (
            'nomad' in styles
            and call is not None
            and getattr(call, '__name__', '') == 'current_user'
        ):
            values = inspect.getclosurevars(call).nonlocals
            required = {
                str(getattr(s, 'value', s)) for s in values.get('required_scopes', ())
            }
            scopes, login = (
                (scopes or set()) | required,
                login or not values.get('allow_anonymous', True),
            )
    return (sorted(scopes) if scopes is not None else None), login


def _reply_model(route: APIRoute) -> Any:
    """The reply type NOMAD declares: ``response_model``, else ``responses={200: {"model": ...}}``."""
    if route.response_model is not None:
        return route.response_model
    return ((route.responses or {}).get(200) or {}).get('model')


def _binary(route: APIRoute, reply: Any) -> bool:
    """Whether the route replies with bytes (a file, a zip, a stream) rather than JSON."""
    if reply is not None:
        return False
    cls = route.response_class
    return not (
        isinstance(cls, type)
        and issubclass(cls, (JSONResponse, StarletteJSON))
        or 'JSON' in str(cls)
    )


def _listing(route: APIRoute, model: Any) -> bool:
    """A reply that grows with the data: a ``/query`` route, or a list or mapping at the reply's top level."""

    def grows(tp: Any) -> bool:
        origin = typing.get_origin(tp)
        if origin in (typing.Union, types.UnionType, typing.Annotated):
            return any(
                grows(arg)
                for arg in typing.get_args(tp)[
                    : 1 if origin is typing.Annotated else None
                ]
            )
        return tp in (list, dict) or origin in (list, dict, set, tuple)

    if isinstance(model, type) and issubclass(model, BaseModel):
        return route.path.endswith('/query') or any(
            grows(f.annotation) for f in model.model_fields.values()
        )
    return route.path.endswith('/query') or grows(model)


# --- the app's classes, re-exported by models/ -----------------------------------------------------


@dataclass
class Model:
    """One class in ``models/``: the name it has there, and where its package defines it."""

    name: str  # the name in nomad_python_api.models
    module: str
    attribute: str
    built: bool = False  # built at runtime (``User = ...``): importable, but not usable as a static type


class Models:
    """Every class of ``package`` the operations use, with a unique name each."""

    def __init__(self, package: str = '') -> None:
        self.package = package  # "" = classes from any package
        self.by_type: dict[Any, Model] = {}

    def owns(self, module: str) -> bool:
        return (
            not self.package
            or module == self.package
            or module.startswith(self.package + '.')
        )

    def add(self, tp: type, module: str, attribute: str) -> Model:
        if tp not in self.by_type:
            taken = {m.name for m in self.by_type.values()}
            name, prefix = (
                tp.__name__,
                ''.join(p.title() for p in module.rsplit('.', 1)[-1].split('_')),
            )
            name = (
                name if name not in taken else prefix + name
            )  # Pagination, then EntriesPagination
            base, n = name, 2
            while name in taken:
                name, n = f'{base}{n}', n + 1
            self.by_type[tp] = Model(name, module, attribute)
        return self.by_type[tp]

    def sorted(self) -> list[Model]:
        return sorted(self.by_type.values(), key=lambda m: m.name)


def _defined(tp: type, models: Models) -> bool:
    """Whether ``tp`` is a class of the models package written as ``class Name`` at its module's top level."""
    if (
        not models.owns(tp.__module__)
        or '.' in tp.__qualname__
        or '<' in tp.__qualname__
    ):
        return False
    module = importlib.import_module(tp.__module__)
    if getattr(module, tp.__qualname__, None) is not tp:
        return False
    return (
        re.search(
            rf'^class {tp.__qualname__}\b', inspect.getsource(module), re.MULTILINE
        )
        is not None
    )


def _binding(tp: type, models: Models) -> tuple[str, str] | None:
    """Where the models package assigns a class built at runtime (``User = ...``), not where it is re-imported."""
    found = sorted(
        (name, attribute)
        for name, module in list(sys.modules.items())
        if models.owns(name) and module is not None
        for attribute, value in vars(module).items()
        if value is tp and not attribute.startswith('_')
    )
    for name, attribute in found:
        try:
            source = inspect.getsource(sys.modules[name])
        except (OSError, TypeError):
            continue
        if re.search(rf'^{re.escape(attribute)}\s*(:[^=]+)?=', source, re.MULTILINE):
            return name, attribute
    return None


class Types:
    """Writes the app's types as Python source, recording the models and imports a file needs."""

    def __init__(self, models: Models) -> None:
        self.models = models
        self.used: set[str] = set()  # names from models/
        self.std: set[tuple[str, str]] = (
            set()
        )  # (module, name) from the standard library
        self.built: set[str] = (
            set()
        )  # models NOMAD builds at runtime: parsed with, but typed Any

    def __call__(self, tp: Any) -> str:  # noqa: PLR0911 (one return per kind of type)
        origin, args = typing.get_origin(tp), typing.get_args(tp)
        if tp is type(None) or tp is None:
            return 'None'
        if tp in (str, int, float, bool, bytes):
            return str(tp.__name__)
        if tp in (datetime, date):
            self.std.add(('datetime', tp.__name__))
            return str(tp.__name__)
        if origin is typing.Annotated:
            return self(args[0])
        if origin in (typing.Union, types.UnionType):
            parts = list(dict.fromkeys(self(a) for a in args))
            return 'Any' if 'Any' in parts else ' | '.join(parts)
        if origin is typing.Literal:
            self.std.add(('typing', 'Literal'))
            return f'Literal[{", ".join(repr(getattr(a, "value", a)) for a in args)}]'
        containers = {
            list: 'list',
            set: 'set',
            frozenset: 'frozenset',
            tuple: 'tuple',
            dict: 'dict',
        }
        if origin in containers or getattr(origin, '__name__', '') in (
            'Sequence',
            'Iterable',
            'Mapping',
        ):
            name = containers.get(origin) or (
                'dict' if getattr(origin, '__name__', '') == 'Mapping' else 'list'
            )
            inner = ', '.join('...' if a is Ellipsis else self(a) for a in args)
            return f'{name}[{inner}]' if args else name
        if isinstance(tp, type) and issubclass(tp, enum.Enum):
            if _defined(tp, self.models):
                return self._use(self.models.add(tp, tp.__module__, tp.__qualname__))
            self.std.add(
                ('typing', 'Literal')
            )  # built at runtime (Enum("FormatEnum", ...)): its values
            return f'Literal[{", ".join(repr(m.value) for m in tp)}]'
        if isinstance(tp, type) and issubclass(tp, BaseModel):
            if _defined(tp, self.models):
                return self._use(self.models.add(tp, tp.__module__, tp.__qualname__))
            binding = _binding(tp, self.models)
            if binding:  # built at runtime (NOMAD's User, from its metainfo): imported, typed Any
                model = self.models.add(tp, *binding)
                model.built = True
                self.built.add(model.name)
        return 'Any'

    def _use(self, model: Model) -> str:
        self.used.add(model.name)
        return model.name


# --- collecting the operations -------------------------------------------------------------------


@dataclass
class Param:
    name: str  # Python name
    wire: str  # name in the URL, header, or form
    kind: str  # path, query, header, json, form, file
    annotation: str
    required: bool
    doc: str = ''


@dataclass
class Op:
    group: str
    name: str
    route: APIRoute
    method: str
    types: Types
    params: list[Param] = field(default_factory=list)
    reply: Any = (
        None  # the reply's class: declared by the app, else from response_types
    )
    returns: str = 'Any'  # the parsed reply's type
    response: str | None = (
        None  # the expression for Route.response; None returns the JSON as it is
    )
    scopes: list[str] | None = None
    login: bool = False
    retryable: bool = False
    file_path_params: frozenset[str] = frozenset()
    max_response_bytes: int | None = None

    @property
    def key(self) -> str:
        """``"<group>.<operation>"``, as in ``api/<group>/<operation>.py``."""
        return f'{self.group}.{self.name}'

    @property
    def endpoint(self) -> str:
        """``"METHOD /path"`` as openapi.json writes it; the overrides are keyed by it."""
        return f'{self.method} {self.route.path_format}'


def _doc(text: str | None) -> str:
    """The first paragraph of ``text`` on one line."""
    return ' '.join((text or '').strip().split('\n\n')[0].split())


def _params(route: APIRoute, types_: Types) -> list[Param]:
    flat = get_flat_dependant(route.dependant, skip_repeats=True)
    found: dict[str, Param] = {}

    def add(kind: str, model_field: Any, wire: str) -> None:
        info = model_field.field_info
        if model_field.name in found:  # NOMAD repeats some header dependencies
            return
        if model_field.name in RESERVED and kind not in ('json', 'file'):
            raise SystemExit(
                f'{route.path}: the parameter {model_field.name!r} clashes with a generated name.'
            )
        annotation = 'Any' if kind == 'file' else types_(info.annotation)
        found[model_field.name] = Param(model_field.name, wire, kind, annotation, info.is_required(),
                                        _doc(info.description))  # fmt: skip

    for p in flat.path_params:
        add('path', p, p.alias)
    for p in flat.query_params:
        add('query', p, p.alias)
    for p in flat.header_params:
        convert = getattr(p.field_info, 'convert_underscores', True)
        add('header', p, p.alias.replace('_', '-') if convert else p.alias)
    for p in flat.body_params:
        kind = 'file' if isinstance(p.field_info, params.File) else 'form'
        add(
            kind if isinstance(p.field_info, params.Form) else 'json', p, p.alias
        )  # File is a kind of Form
    return list(found.values())


def _group(route: APIRoute, config: Config) -> str:
    """The folder of a route's operation: its router module, or its first tag."""
    if config.group_by == 'tag':
        tag = route.tags[0] if route.tags else 'default'
        return (
            re.sub(r'\W+', '_', str(getattr(tag, 'value', tag))).strip('_').lower()
            or 'default'
        )
    home, prefix = (
        route.endpoint.__module__,
        config.routers + '.' if config.routers else '',
    )
    if prefix and not home.startswith(prefix):
        return 'default'
    return (
        home.removeprefix(prefix).split('.', 1)[0]
        if prefix
        else home.rsplit('.', 1)[-1]
    )


def collect(config: Config) -> tuple[list[Op], Models]:
    """Every operation of the app, with its types and the overrides applied."""
    models = Models(config.models_package)
    ops: list[Op] = []
    for route in _load(config.app).routes:
        if not (isinstance(route, APIRoute) and route.include_in_schema):
            continue
        for method in sorted(route.methods - {'HEAD', 'OPTIONS'}):
            op = Op(_group(route, config), route.name, route, method, Types(models))
            op.params = _params(route, op.types)
            op.scopes, op.login = _security(route, config.security)
            ops.append(op)
    _disambiguate(ops)
    unknown = [
        key
        for key in sorted(config.routes())
        if not any(_pattern(key).fullmatch(op.endpoint) for op in ops)
    ]
    if unknown:
        raise SystemExit(
            f'The overrides name routes the app does not have: {unknown}. See: rest_wrap.py routes'
        )
    for op in ops:
        _reply(op, config)
    return sorted(ops, key=lambda op: (op.group, op.name)), models


def _reply(op: Op, config: Config) -> None:
    """The reply's type, and how the client reads it."""
    route, endpoint = op.route, op.endpoint
    declared = _reply_model(route)
    streamed = bool(_matches(config.streamed, endpoint))
    typed = _override(config.response_types, endpoint)
    if typed is not None and (
        declared is not None or streamed
    ):  # a pattern skips these routes
        if endpoint in config.response_types:
            reason = (
                f'already declares {declared!r}'
                if declared is not None
                else 'is streamed (no JSON reply)'
            )
            raise SystemExit(
                f'response_types: {endpoint} {reason}; remove the override.'
            )
        typed = None
    op.reply = (
        declared
        if declared is not None
        else _load(typed)
        if typed is not None
        else None
    )
    if streamed or _binary(route, op.reply):
        op.returns = 'int'
    elif route.status_code == HTTPStatus.NO_CONTENT:
        op.returns = 'None'
    elif op.reply is not None:
        op.returns = op.types(op.reply)
        built = op.types.models.by_type.get(op.reply)
        op.response = (
            op.returns
            if op.returns != 'Any'
            else built.name
            if built and built.built
            else None
        )
    binary = op.returns == 'int'
    op.retryable = bool(_matches(config.retry_safe, endpoint))
    declared_files = frozenset(re.findall(r'\{(\w+):path\}', route.path))
    op.file_path_params = declared_files | (
        _override(config.file_path_params, endpoint) or frozenset()
    )
    op.max_response_bytes = _override(config.response_limits, endpoint) or (
        16 * _MiB if not binary and _listing(route, op.reply) else None
    )


def _disambiguate(ops: list[Op]) -> None:
    """NOMAD binds some functions to two paths (``/uploads/bundle`` and ``/uploads/import``).

    The route whose last literal path segment already appears in the function name keeps the
    name; the others get that segment appended (``post_upload_bundle_import``).
    """
    by_key: dict[tuple[str, str], list[Op]] = {}
    for op in ops:
        by_key.setdefault((op.group, op.name), []).append(op)
    for same in (v for v in by_key.values() if len(v) > 1):
        for op in same:
            segment = [
                p
                for p in op.route.path_format.split('/')
                if p and not p.startswith('{')
            ][-1]
            if segment.replace('-', '_') not in op.name:
                op.name = f'{op.name}_{segment.replace("-", "_")}'
    names = [(op.group, op.name) for op in ops]
    clashes = sorted({n for n in names if names.count(n) > 1})
    if clashes:
        raise SystemExit(f'Route names are not unique within their group: {clashes}')


# --- writing api/<group>/<operation>.py ----------------------------------------------------------


def _frozenset(values: Iterable[str] | None) -> str:
    """A set literal in sorted order, so the output does not depend on string hashing."""
    if values is None:
        return 'None'
    ordered = sorted(values)
    return (
        f'frozenset({{{", ".join(map(repr, ordered))}}})' if ordered else 'frozenset()'
    )


def _summary(op: Op) -> str:
    doc = inspect.getdoc(op.route.endpoint) or ''
    return (
        op.route.summary or (doc.splitlines()[0] if doc else op.name.replace('_', ' '))
    ).rstrip('.')


def _route(op: Op) -> str:
    route = op.route
    kinds = {p.kind for p in op.params}
    body = (
        'multipart'
        if 'file' in kinds
        else 'form'
        if 'form' in kinds
        else 'json'
        if 'json' in kinds
        else None
    )
    fields = [
        f'key={op.key!r}',
        f'method={op.method!r}',
        f'path={route.path_format!r}',
        f'summary={_summary(op)!r}',
        f'status={route.status_code or 200}',
        f'scopes={_frozenset(op.scopes)}',
        f'login={op.login}',
        f'body={body!r}',
        f'binary={op.returns == "int"}',
        f'file_path_params={_frozenset(op.file_path_params)}'
        if op.file_path_params
        else '',
        'retryable=True' if op.retryable else '',
        f'max_response_bytes={op.max_response_bytes}' if op.max_response_bytes else '',
        'response=_response_type' if op.response else '',
    ]
    return f'ROUTE = Route({", ".join(f for f in fields if f)})'


def _wrap(text: str, indent: str, subsequent: str | None = None) -> list[str]:
    return textwrap.wrap(text, width=110, initial_indent=indent, subsequent_indent=subsequent or indent,
                         break_long_words=False, break_on_hyphens=False)  # fmt: skip


_UNDOCUMENTED = {  # what an Args entry says when the app gives no description
    'path': 'Part of the path.',
    'query': 'A query parameter.',
    'header': 'A request header.',
    'form': 'A form field.',
    'json': 'The request body.',
}


def _docstring(op: Op, returns: str) -> list[str]:
    """openapi-python-client's docstring: summary, description, Args, Raises, Returns."""
    route = op.route
    access = f'scopes: {", ".join(op.scopes)}' if op.scopes else 'no scope declared'
    access += '; login required' if op.login else ''
    text = [
        *_wrap(_summary(op), '    '),
        '',
        f'    ``{op.method} {route.path_format}`` · {access}',
    ]
    description = _doc(route.description)
    if description and description.rstrip('.') != _summary(op):
        text += ['', *_wrap(description, '    ')]
    documented = [p for p in op.params if p.kind != 'file']
    if documented or any(p.kind == 'file' for p in op.params) or op.returns == 'int':
        text += ['', '    Args:']
        for p in documented:
            name = 'body' if p.kind == 'json' else p.name
            head = (
                f'{name} ({p.annotation})'
                if len(p.annotation) <= _ARGS_TYPE_WIDTH
                else name
            )  # long types: see the signature
            text += _wrap(
                f'{head}: {p.doc or _UNDOCUMENTED[p.kind]}', '        ', '            '
            )
        if any(p.kind == 'file' for p in op.params):
            text += ['        files (UploadFiles): The files to upload, streamed.']
        if op.returns == 'int':
            text += [
                '        sink (Callable[[bytes], object]): Receives the reply in chunks.'
            ]
    text += [
        '',
        '    Raises:',
        '        errors.HttpResponseError: NOMAD answered with an error status (401, 403, 429 as subclasses).',
        '        errors.TransportError: NOMAD could not be reached or did not answer in time.',
        '',
        '    Returns:',
        f'        {returns}',
    ]
    text = [line.replace('\\', '\\\\').replace('"""', '\\"\\"\\"') for line in text]
    return ['    """' + text[0].lstrip(), *text[1:], '    """']


def _signature(op: Op) -> tuple[list[str], list[str]]:
    """The parameters of ``sync``/``sync_detailed``, and the names to pass them on with."""
    path = [p for p in op.params if p.kind == 'path']
    keyword = sorted(
        (p for p in op.params if p.kind != 'path'), key=lambda p: not p.required
    )
    signature = [f'{p.name}: {p.annotation}' for p in path] + ['*', 'client: Caller']
    names = [p.name for p in path]
    for p in keyword:
        name, annotation = {
            'json': ('body', p.annotation),
            'file': ('files', 'UploadFiles'),
        }.get(p.kind, (p.name, p.annotation))
        optional = (
            ''
            if p.required
            else (' = None' if annotation.endswith('None') else ' | None = None')
        )
        signature.append(f'{name}: {annotation}{optional}')
        names.append(name)
    if op.returns == 'int':
        signature.append('sink: Callable[[bytes], object]')
    return signature, names


def _get_kwargs(op: Op) -> list[str]:
    """``_get_kwargs``: the parameters, sorted into what ``Caller.call`` takes."""
    signature, _ = _signature(op)
    arguments = [
        s for s in signature if s != '*' and not s.startswith(('client:', 'sink:'))
    ]
    path = sum(p.kind == 'path' for p in op.params)
    if len(arguments) > path:
        arguments.insert(path, '*')
    entries = []
    for kind, name in (('path', 'path'), ('query', 'query'), ('header', 'headers')):
        items = [p for p in op.params if p.kind == kind]
        if items:
            entries.append(
                f'{name!r}: {{{", ".join(f"{p.wire!r}: {p.name}" for p in items)}}}'
            )
    if any(p.kind == 'json' for p in op.params):
        entries.append("'body': body")
    form = [p for p in op.params if p.kind == 'form']
    if form:
        entries.append(
            f"'body': {{{', '.join(f'{p.wire!r}: {p.name}' for p in form)}}}"
        )
    if any(p.kind == 'file' for p in op.params):
        entries.append("'files': files")
    return [
        f'def _get_kwargs({", ".join(arguments)}) -> dict[str, Any]:',
        f'    return {{{", ".join(entries)}}}',
    ]


def _mentions(expression: str, name: str) -> bool:
    return re.search(rf'\b{re.escape(name)}\b', expression) is not None


def _operation(op: Op, version: str) -> str:
    signature, names = _signature(op)
    passed = [f'{n}={n}' for n in names]
    detailed = f'Response[{op.returns}]'
    imports = sorted(op.types.used)
    std = sorted(op.types.std)
    lines = [
        *_wrap(f'"""{_summary(op)}.', ''),
        '',
        f'``{op.method} {op.route.path_format}``',
        '',
        f'Generated by ``tools/rest_wrap.py sync`` from nomad-lab {version}; do not edit.',
        '"""',
        '',
        'from __future__ import annotations',
        '',
        'from collections.abc import Callable' if op.returns == 'int' else '',
        *[f'from {m} import {n}' for m, n in std],
        'from typing import TYPE_CHECKING, Any, cast',
        '',
        'from ..._core.route import Route',
        f'from ...types import Caller, Response{", UploadFiles" if any(p.kind == "file" for p in op.params) else ""}',
        '',
        *(
            ['if TYPE_CHECKING:', f'    from ...models import {", ".join(imports)}']
            if imports
            else []
        ),
        '',
        '',
    ]
    if op.response:
        response = op.response
        used = [
            n for n in sorted(set(imports) | op.types.built) if _mentions(response, n)
        ]
        needed = [f'    from ...models import {", ".join(used)}'] if used else []
        needed += [f'    from {m} import {n}' for m, n in std if _mentions(response, n)]
        lines += [
            'def _response_type() -> Any:',
            *needed,
            '',
            f'    return {response}',
            '',
            '',
        ]
    lines += [_route(op), '', '']
    lines += [*_get_kwargs(op), '', '']
    kwargs_call = ', '.join(f'{n}={n}' for n in names)
    sink = ', sink=sink' if op.returns == 'int' else ''
    lines += [
        f'def sync_detailed({", ".join(signature)}) -> {detailed}:',
        *_docstring(op, detailed),
        f'    kwargs = _get_kwargs({kwargs_call})',
        f'    return client.call(ROUTE, **kwargs{sink})'
        if op.returns == 'Any'
        else f'    return cast({detailed!r}, client.call(ROUTE, **kwargs{sink}))',
        '',
        '',
        f'def sync({", ".join(signature)}) -> {op.returns}:',
        *_docstring(op, op.returns),
        f'    return sync_detailed({", ".join([*passed, "client=client"] + (["sink=sink"] if sink else []))}).parsed',
    ]
    return '\n'.join(lines) + '\n'


# --- writing models/ -----------------------------------------------------------------------------


def _models_init(models: Models, version: str) -> str:
    ordered = models.sorted()
    checking = []
    for module in sorted({m.module for m in ordered}):
        names = [m.attribute if m.attribute == m.name else f"{m.attribute} as {m.name}"
                 for m in ordered if m.module == module]  # fmt: skip
        checking.append(f'    from {module} import {", ".join(names)}')
    sources = [f'    {m.name!r}: ({m.module!r}, {m.attribute!r}),' for m in ordered]
    return "\n".join([
        f'"""NOMAD\'s models used by the REST operations, re-exported from nomad-lab {version}.',
        "",
        "Generated by ``tools/rest_wrap.py sync``; do not edit. Each name loads from nomad-lab on first",
        "use, so importing this package stays light::",
        "",
        "    from nomad_python_api.models import DatasetCreate, DatasetResponse",
        "",
        "A few models NOMAD builds at runtime from its metainfo (such as ``User``); they are imported",
        "like the others, but type checkers cannot see their fields, so operations returning them are",
        "typed ``Any``.",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "import importlib",
        "from typing import TYPE_CHECKING, Any",
        "",
        "if TYPE_CHECKING:",
        *checking,
        "",
        "_SOURCES = {",
        *sources,
        "}",
        "",
        f"__all__ = {[m.name for m in ordered]!r}",
        "",
        "",
        "def __getattr__(name: str) -> Any:",
        "    if name not in _SOURCES:",
        '        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")',
        "    module, attribute = _SOURCES[name]",
        "    value = getattr(importlib.import_module(module), attribute)",
        "    globals()[name] = value",
        "    return value",
        "",
        "",
        "def __dir__() -> list[str]:",
        "    return list(__all__)",
        "",
    ])  # fmt: skip


# --- the whole output ----------------------------------------------------------------------------


# The project's style (pyproject.toml), passed explicitly: ruff runs with --isolated, so the
# output does not depend on the settings of the repository it is written into.
RUFF_STYLE = (
    '--line-length', '88',
    '--config', "format.quote-style = 'single'",
    '--config', 'lint.isort.split-on-trailing-comma = false',
)  # fmt: skip
SPDX_HEADER = (
    '# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>\n'
    '#\n'
    '# SPDX-License-Identifier: Apache-2.0\n'
)


def _write(path: Path, text: str) -> None:
    """Write ``text`` with LF line endings; Python files start with the SPDX header."""
    if path.suffix == '.py':
        text = f'{SPDX_HEADER}\n{text}'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def render_package(target: Path, ops: list[Op], models: Models, version: str) -> None:
    """Write ``api/`` and ``models/`` into ``target`` (both replaced)."""
    groups = sorted({op.group for op in ops})
    for folder in OUTPUTS:
        if (target / folder).exists():
            shutil.rmtree(target / folder)
    api = target / 'api'
    _write(api / "__init__.py",
           f'"""Contains methods for accessing the API; generated by ``tools/rest_wrap.py sync``, do not edit."""\n\n'
           f"NOMAD_VERSION = {version!r}\nGROUPS = {tuple(groups)!r}\n")  # fmt: skip
    for group in groups:
        _write(
            api / group / '__init__.py',
            '"""Contains endpoint functions for accessing the API"""\n',
        )
    for op in ops:
        _write(api / op.group / f'{op.name}.py', _operation(op, version))
    _write(target / 'models' / '__init__.py', _models_init(models, version))
    folders = [str(target / folder) for folder in OUTPUTS]
    for command in (['check', '--fix-only', '--select', 'I,F401,UP'], ['format']):
        subprocess.run([sys.executable, '-m', 'ruff', *command, '--isolated', '--quiet', '--no-cache',
                        '--target-version', 'py311', *RUFF_STYLE, *folders], check=True)  # fmt: skip
    # ruff keeps the line endings it finds; the repository stores LF
    for folder in OUTPUTS:
        for path in (target / folder).rglob('*.py*'):
            path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))


# --- writing the reference pages ------------------------------------------------------------------

GENERATED = '<!-- Written by tools/rest_wrap.py sync from {distribution} {version}; do not edit. -->'


def _title(group: str) -> str:
    return group.replace('_', ' ').capitalize()


def _cell(text: str) -> str:
    return text.replace('|', '\\|')


def _access(op: Op) -> str:
    """Who may call the operation: its scopes, ``login``, or ``public``."""
    scopes = ', '.join(f'`{scope}`' for scope in sorted(op.scopes or ()))
    login = 'login' if op.login else ''
    return ', '.join(part for part in (scopes, login) if part) or 'public'


def _reference_group(group: str, ops: list[Op], package: str, stamp: str) -> str:
    module = f'{package}.api.{group}'
    rows = [f"| [`{op.name}`](#{module}.{op.name}) | `{op.endpoint}` | `{_cell(op.returns)}` | {_access(op)} |"
            for op in ops]  # fmt: skip
    blocks = [
        f'::: {module}.{op.name}\n    options:\n      members: [sync, sync_detailed]\n'
        for op in ops
    ]
    return "\n".join([
        f"# {_title(group)}",
        "",
        stamp,
        "",
        f"The operations in `{module}`. Each one has `sync(...)`, which returns the reply as NOMAD's",
        "model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.",
        "",
        "| Operation | Route | Returns | Access |",
        "| --- | --- | --- | --- |",
        *rows,
        "",
        *blocks,
    ])  # fmt: skip


def _reference_index(
    by_group: dict[str, list[Op]], models: Models, package: str, stamp: str
) -> str:
    rows = [
        f'| [{_title(group)}]({group}.md) | `{package}.api.{group}` | {len(ops)} |'
        for group, ops in by_group.items()
    ]
    names = [f'| `{m.name}` | `{m.module}.{m.attribute}` |' for m in models.sorted()]
    total = sum(len(ops) for ops in by_group.values())
    return "\n".join([
        "# Operations",
        "",
        stamp,
        "",
        f"One operation per route: {total} in {len(by_group)} groups. Import the module and pass your",
        "client:",
        "",
        "```python",
        f"from {package}.api.datasets import get_dataset",
        "",
        'reply = get_dataset.sync("DS1", client=client)  # NOMAD\'s DatasetResponse',
        "```",
        "",
        "| Group | Module | Operations |",
        "| --- | --- | --- |",
        *rows,
        "",
        "## Models",
        "",
        f"Bodies and replies are NOMAD's own classes, imported from `{package}.models`:",
        "",
        "| Name | NOMAD class |",
        "| --- | --- |",
        *names,
        "",
    ])  # fmt: skip


def render_reference(target: Path, ops: list[Op], models: Models, stamp: str) -> None:
    """Write the reference pages into ``target`` (replaced): an index, and one page per group."""
    if target.exists():
        shutil.rmtree(target)
    package = PACKAGE.name
    by_group: dict[str, list[Op]] = {}
    for op in ops:
        by_group.setdefault(op.group, []).append(op)
    _write(target / 'index.md', _reference_index(by_group, models, package, stamp))
    for group, members in by_group.items():
        _write(target / f'{group}.md', _reference_group(group, members, package, stamp))


def render(config: Config, package: Path, reference: Path | None) -> None:
    """Write everything the tool owns: the package's ``api/`` and ``models/``, and the reference pages."""
    ops, models = collect(config)
    version = importlib.metadata.version(config.distribution)
    render_package(package, ops, models, version)
    if reference is not None:
        render_reference(
            reference,
            ops,
            models,
            GENERATED.format(distribution=config.distribution, version=version),
        )


def _differences(a: Path, b: Path) -> list[str]:
    """Files only in ``a`` or ``b``, or whose bytes differ (not ``filecmp``'s size-and-time check)."""

    def files(folder: Path) -> set[str]:
        found = (
            p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts
        )
        return {p.relative_to(folder).as_posix() for p in found}

    left, right = files(a), files(b)
    changed = {
        name
        for name in left & right
        if (a / name).read_bytes() != (b / name).read_bytes()
    }
    return sorted((left ^ right) | changed)


def routes_table(ops: list[Op]) -> list[str]:
    """One line per operation: the override key, the generated file, the reply, and what is applied."""
    rows = []
    for op in sorted(ops, key=lambda op: (op.route.path_format, op.method)):
        notes = [f"scopes: {', '.join(op.scopes)}" if op.scopes else "", "login" if op.login else "",
                 "retry_safe" if op.retryable else "", "binary/streamed" if op.returns == "int" else "",
                 f"limit {op.max_response_bytes // _MiB} MiB" if op.max_response_bytes else ""]  # fmt: skip
        rows.append(
            (
                op.endpoint,
                f'api/{op.group}/{op.name}.py',
                f'-> {op.returns}',
                '; '.join(n for n in notes if n),
            )
        )
    widths = [max(len(row[i]) for row in rows) for i in range(3)]
    return [
        f'{a:{widths[0]}}  {b:{widths[1]}}  {c:{widths[2]}}  {d}'.rstrip()
        for a, b, c, d in rows
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        prog='rest-wrap', description=(__doc__ or '').splitlines()[0]
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        '--config',
        type=Path,
        default=CONFIG,
        help='settings and overrides (default: %(default)s)',
    )
    commands = parser.add_subparsers(dest='command', required=True)
    sync = commands.add_parser(
        'sync', parents=[common], help='write api/, models/, and the reference pages'
    )
    sync.add_argument(
        '--check', action='store_true', help='exit 1 if the committed files are stale'
    )
    commands.add_parser(
        'routes',
        parents=[common],
        help='list every route as "METHOD /path", the key the overrides use',
    )
    args = parser.parse_args()
    config = load_config(args.config)
    if args.command == 'routes':
        print('\n'.join(routes_table(collect(config)[0])))
        return 0
    reference = ROOT / config.reference if config.reference else None
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            render(
                config,
                Path(tmp) / 'package',
                Path(tmp) / 'reference' if reference else None,
            )
            stale = [f"{folder}/{name}" for folder in OUTPUTS
                     for name in _differences(PACKAGE / folder, Path(tmp) / "package" / folder)]  # fmt: skip
            if reference:
                stale += [
                    f'{config.reference}/{name}'
                    for name in _differences(reference, Path(tmp) / 'reference')
                ]
        if stale:
            print(
                f'Stale generated files: {stale}. Run: uv run python tools/rest_wrap.py sync'
            )
            return 1
        print('Generated files are up to date.')
        return 0
    render(config, PACKAGE, reference)
    written = [str(PACKAGE / folder) for folder in OUTPUTS] + (
        [str(reference)] if reference else []
    )
    print(f'Wrote {", ".join(written)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
