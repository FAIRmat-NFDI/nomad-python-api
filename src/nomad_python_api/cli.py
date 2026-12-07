"""Command-line tools: schema modules and plugin installation.

Every command is a thin wrapper over a public Python function (see each command's help);
the CLI only parses arguments, asks for confirmation, and prints.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any

try:
    import tomllib
except ImportError:  # Python 3.10
    import tomli as tomllib  # type: ignore[no-redef]

def _configuration(path: str | None) -> dict[str, Any]:
    if path is None:
        return {}
    document = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    value = document.get("tool", {}).get("nomad_api", {}).get("schema", {})
    if not isinstance(value, dict):
        raise ValueError("[tool.nomad_api.schema] must be a TOML table.")
    return value


def _values(cli: list[str] | None, config: dict[str, Any], key: str) -> list[str]:
    value = cli if cli is not None else config.get(key, [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"tool.nomad_api.schema.{key} must be a list of strings.")
    return value


def _add_generation_options(parser: argparse.ArgumentParser, *, sources: bool) -> None:
    parser.add_argument("--config", help="Read defaults from [tool.nomad_api.schema] in this TOML file")
    parser.add_argument("--output", help="Generated .py module; may come from the TOML configuration")
    if sources:
        parser.add_argument("--plugin", action="append", dest="plugins", help="Installed plugin import path")
        parser.add_argument("--plugin-path", action="append", dest="plugin_paths",
                            help="Trusted local plugin package or .py path")
    parser.add_argument("--schema", action="append", dest="schemas", help="Trusted local YAML/JSON schema")
    parser.add_argument("--stubs", action="store_true", help="Also write a companion .pyi file")
    parser.add_argument("--force", action="store_true", help="Replace generated files")
    parser.add_argument("--max-models", type=int, default=4096)
    parser.add_argument("--root-model", help="Qualified or unique model name for typed bindings")
    parser.add_argument("--binding-name", help="Python prefix for the generated <name>_Data binding")
    if sources:
        remote = parser.add_argument_group("a schema on a deployment (instead of local sources)")
        remote.add_argument("--definition-id", help="NOMAD's ID of one of the schema's section definitions")
        remote.add_argument("--entry", help="An entry: the schema file's own, or one whose data uses the schema")
        remote.add_argument("--project", help="The project holding the schema file (with --path)")
        remote.add_argument("--path", help="The schema file's path in --project")
        remote.add_argument("--reference", help="A reference ../uploads/<id>/raw/<file>#/definitions/...")
        remote.add_argument("--cache", action="store_true",
                            help="Write to the per-user schema cache as nomad_schemas.<name> instead of --output")
        remote.add_argument("--name", help="Module name in the cache (default: the file's name and the start of "
                                           "the schema entry's ID)")
        remote.add_argument("--yes", action="store_true", help="Do not ask before making the cache importable")
        _add_connection_options(remote)


def _add_connection_options(parser: Any) -> None:
    parser.add_argument("--url", help="The deployment's API URL (default: NOMAD Central)")
    parser.add_argument("--token-env", default="NOMAD_PAT",
                        help="Environment variable holding the access token (default: NOMAD_PAT); "
                             "tokens are never passed on the command line")


def _client(options: argparse.Namespace, *, anonymous: bool = False) -> Any:
    """A client with the token from the environment; without one, anonymous when ``anonymous`` allows it."""
    from . import NomadClient
    from ._core._endpoint import _PRODUCTION
    from .identity import AnonymousCredential, BearerTokenCredential

    token = os.environ.get(options.token_env, "").strip()
    if not token:
        if anonymous:
            print(f"{options.token_env} is not set: reading the deployment's public information without logging in.",
                  file=sys.stderr)
            return NomadClient(credential=AnonymousCredential(endpoint=options.url or _PRODUCTION))
        raise ValueError(f"Set the environment variable {options.token_env} to an access token for the deployment.")
    return NomadClient(credential=BearerTokenCredential(token, endpoint=options.url or _PRODUCTION))


def _confirm(question: str, assume_yes: bool) -> bool:
    if assume_yes:
        return True
    if not sys.stdin.isatty():
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def _remote_source(options: argparse.Namespace) -> tuple[Any, str | None] | None:
    chosen = [name for name in ("definition_id", "entry", "reference") if getattr(options, name, None)]
    if getattr(options, "project", None):
        chosen.append("project")
    if not chosen:
        return None
    if len(chosen) > 1:
        raise ValueError("Pass one of --definition-id, --entry, --project/--path, --reference.")
    if chosen[0] == "project":
        if not options.path:
            raise ValueError("--project needs --path (the schema file in the project).")
        return options.project, options.path
    return getattr(options, chosen[0]), None


def _run_remote(options: argparse.Namespace, source: tuple[Any, str | None]) -> int:
    """``nomad-api schema generate --definition-id/--entry/--project/--reference``: SchemaPackage.to_module()."""
    from .schema_tools import enable_schema_cache, schema_cache_is_permanent, schema_cache_pth

    value, path = source
    with _client(options) as client:
        data = client.data
        if options.entry:
            value = data.entry(value)
        package = data.schema_package(value, path=path)
        if not options.cache and not options.output:
            raise ValueError("Pass --output FILE.py or --cache.")
        written = package.to_module(options.output, cache=options.cache, name=options.name,
                                    binding_name=options.binding_name,
                                    root_model=options.root_model, stubs=options.stubs,
                                    replace_existing=options.force)
    for written_path in written:
        print(written_path)
    if options.cache:
        folder = enable_schema_cache(permanent=False)
        module = Path(written[0]).stem
        if schema_cache_is_permanent():
            print(f"Import it with: from nomad_schemas.{module} import ...")
        elif _confirm(f"Make nomad_schemas importable in every new Python process of this environment? "
                      f"This writes {schema_cache_pth()} with the line {folder}", options.yes):
            enable_schema_cache(permanent=True)
            print(f"Wrote {schema_cache_pth()}. Import it with: from nomad_schemas.{module} import ...")
        else:
            print(f"Not made permanent; in Python call nomad_python_api.schema_tools.enable_schema_cache() "
                  f"before: from nomad_schemas.{module} import ... ({folder})")
    return 0


def _run_plugins(options: argparse.Namespace) -> int:
    """``nomad-api plugins sync``: Deployment.sync_plugins()."""
    with _client(options, anonymous=True) as client:        # /info is public; a private Oasis needs the token
        deployment = client.data.deployment
        plan = deployment.sync_plugins(only=options.only or (), dry_run=True, requirements=options.requirements,
                                       allow_unconfirmed=options.allow_unconfirmed)
        print(plan)
        pending = [item for item in plan.items if item.status == "planned"]
        if options.dry_run or not pending:
            return 0 if plan.ok or options.dry_run else 1
        if plan.installer is None:
            print("Neither pip nor uv is available here; install the requirements above by hand.")
            return 1
        commands = [" ".join([*plan.installer, item.requirement]) for item in pending]
        print("\n".join(commands))
        if not _confirm("Run these commands?", options.yes):
            print("Nothing installed.")
            return 1
        report = deployment.sync_plugins(only=options.only or (), yes=True, allow_system=options.allow_system,
                                         allow_unconfirmed=options.allow_unconfirmed)
        print(report)
        return 0 if report.ok else 1


def _run(options: argparse.Namespace) -> int:
    if options.group == "plugins":
        return _run_plugins(options)
    source = _remote_source(options) if options.command == "generate" else None
    if source is not None:
        return _run_remote(options, source)
    try:
        from .schema_tools import generate_full_schema_local, generate_schema_bundle
    except ImportError as error:
        raise ValueError(
            'Schema generation requires the data extra: pip install "nomad-python-api[data]".'
        ) from error
    config = _configuration(options.config)
    output = options.output or config.get("output")
    if not isinstance(output, str) or not output:
        raise ValueError("Pass --output or configure tool.nomad_api.schema.output.")
    schemas = _values(options.schemas, config, "schemas")
    kwargs = {
        "schema_files": schemas,
        "stubs": options.stubs or bool(config.get("stubs", False)),
        "overwrite": options.force,
        "max_models": options.max_models,
        "root_model": options.root_model or config.get("root_model"),
        "binding_name": options.binding_name or config.get("binding_name"),
    }
    if options.command == "generate-full-local":
        written = generate_full_schema_local(output, **kwargs)
    else:
        written = generate_schema_bundle(
            output,
            plugins=_values(options.plugins, config, "plugins"),
            plugin_paths=_values(options.plugin_paths, config, "plugin_paths"),
            **kwargs,
        )
    for path in written:
        print(path)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nomad-api")
    commands = parser.add_subparsers(dest="group", required=True)
    schema = commands.add_parser("schema", help="Generate local schema typing modules")
    schema_commands = schema.add_subparsers(dest="command", required=True)
    generate = schema_commands.add_parser("generate", help="Generate from explicit local sources")
    _add_generation_options(generate, sources=True)
    full = schema_commands.add_parser("generate-full-local", help="Generate from every registered local model")
    _add_generation_options(full, sources=False)
    plugins = commands.add_parser("plugins", help="Install a deployment's schema plugins")
    plugin_commands = plugins.add_subparsers(dest="command", required=True)
    sync = plugin_commands.add_parser(
        "sync", help="Install the deployment's schema plugins in its versions (Deployment.sync_plugins)")
    sync.add_argument("--only", action="append", help="Only this plugin (repeatable)")
    sync.add_argument("--dry-run", action="store_true", help="Only show what would be installed")
    sync.add_argument("--yes", action="store_true", help="Install without asking")
    sync.add_argument("--requirements", help="Also write the pinned requirements to this file")
    sync.add_argument("--allow-system", action="store_true",
                      help="Allow installing into a Python that is not a virtual environment")
    sync.add_argument("--allow-unconfirmed", action="store_true",
                      help="Also install unconfirmed requirements: a guessed distribution name or an assumed Git tag")
    _add_connection_options(sync)
    options = parser.parse_args(argv)
    from .exceptions import NomadError

    try:
        return _run(options)
    except (FileNotFoundError, ImportError, ValueError, FileExistsError, RuntimeError, TypeError, LookupError,
            NomadError) as error:
        parser.error(str(error))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
