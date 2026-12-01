"""Command-line tools for local NOMAD SDK development workflows."""

from __future__ import annotations

import argparse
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
    parser.add_argument("--binding-name", help="Python prefix for generated Data and Archive bindings")


def _run(options: argparse.Namespace) -> int:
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
    options = parser.parse_args(argv)
    try:
        return _run(options)
    except (FileNotFoundError, ImportError, ValueError, FileExistsError) as error:
        parser.error(str(error))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
