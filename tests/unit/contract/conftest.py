"""Check SDK requests against the recorded NOMAD 2.0.1 OpenAPI contract."""

import json
import re
from pathlib import Path

import httpx
import pytest

_SPEC = json.loads((Path(__file__).parent / "nomad-2.0.1-openapi-data.json").read_text(encoding="utf-8"))
_API = "/prod/v1/api/v1"


_SLASH_PARAMETERS = {"path", "mainfile"}       # NOMAD's file-path parameters may contain "/"


def _template(path: str) -> re.Pattern:
    def parameter(match: re.Match) -> str:
        name = match.group(1)
        return f"(?P<{name}>{'.*' if name in _SLASH_PARAMETERS else '[^/]+'})"

    escaped = re.escape(path).replace(r"\{", "{").replace(r"\}", "}")
    return re.compile("^" + re.sub(r"\{(\w+)\}", parameter, escaped) + "$")


_ROUTES = [(_template(path), path, methods) for path, methods in _SPEC["paths"].items()]


class Contract:
    def check(self, request: httpx.Request) -> str:
        """Assert the request matches a documented route, query, and body; return the route."""
        path = request.url.path.split(_API, 1)[1]
        matches = [(template, methods) for regex, template, methods in _ROUTES
                   if regex.match(path) and request.method in methods]
        assert matches, f"{request.method} {path} is not in the NOMAD 2.0.1 contract"
        # Prefer the most specific template (most literal characters).
        template, methods = max(matches, key=lambda item: len(re.sub(r"\{\w+\}", "", item[0])))
        operation = methods[request.method]
        unknown = set(request.url.params) - set(operation["query"])
        assert not unknown, f"{request.method} {template}: undocumented query {sorted(unknown)}"
        kind = request.headers.get("Content-Type", "")
        if kind.startswith("application/json"):
            body = json.loads(request.read() or b"null")
            fields = operation["body"].get("application/json", [])
            assert isinstance(body, dict) and set(body) <= set(fields), (
                f"{request.method} {template}: undocumented body fields {sorted(set(body) - set(fields))}")
        elif kind.startswith("multipart/form-data"):
            assert "multipart/form-data" in operation["body"], f"{template} takes no multipart body"
        return template


@pytest.fixture
def contract() -> Contract:
    return Contract()
