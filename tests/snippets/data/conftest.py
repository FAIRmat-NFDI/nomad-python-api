"""A stateful stand-in for NOMAD's data routes, shared by the Data guide examples.

It serves one silicon project: upload ``UP1`` (unpublished, processed) with the
raw files under ``fixtures/si_vasp`` and one entry, ``E_relax``, whose archive is
``fixtures/si_vasp/archive_E_relax.json``. New uploads get ``UP2``, ``UP3``, …
"""

import io
import json
import shutil
import zipfile
from pathlib import Path
from urllib.parse import unquote

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api.uploads import _operations as upload_ops

FIXTURES = Path(__file__).parent / "fixtures"
SI = FIXTURES / "si_vasp"
ARCHIVE = json.loads((SI / "archive_E_relax.json").read_text(encoding="utf-8"))
PACKAGE = json.loads((FIXTURES / "lab_schema_package.json").read_text(encoding="utf-8"))


def _select(data, required):
    """Apply a simplified NOMAD ``required`` selection to archive data."""
    if required == "*" or not isinstance(data, dict):
        return data
    picked = {}
    for key, sub in required.items():
        if key in data:
            value = data[key]
            picked[key] = [_select(item, sub) for item in value] if isinstance(value, list) else _select(value, sub)
    return picked


class FakeNomad:
    def __init__(self, server: Path):
        self.server = server
        self.uploads = {"UP1": self._upload("UP1", "Si PBE relaxation", status="SUCCESS", entries=1)}
        self.entries = {"E_relax": {
            "entry_id": "E_relax", "upload_id": "UP1", "mainfile": "relax/vasprun.xml",
            "parser_name": "parsers/vasp", "entry_type": "GeometryOptimization", "comment": None,
            "published": False, "results": ARCHIVE["results"]}}
        self.polls: dict[str, int] = {}
        self.requests: list[tuple[str, str]] = []
        self.datasets: dict[str, dict] = {}

    @staticmethod
    def _upload(upload_id, name, *, status="PENDING", entries=0):
        return {"upload_id": upload_id, "upload_name": name, "main_author": "alice-id", "coauthors": [],
                "writers": ["alice-id"], "viewers": ["alice-id"], "published": False, "with_embargo": False,
                "embargo_length": 0, "license": "CC BY 4.0", "entries": entries,
                "process_running": status != "SUCCESS", "process_status": status,
                "current_process": "process_upload", "errors": [], "warnings": []}

    # ── helpers ──────────────────────────────────────────────────────────────
    def _snapshot(self, upload_id):
        return httpx.Response(200, json={"upload_id": upload_id, "data": self.uploads[upload_id]})

    def _start(self, upload_id):
        self.uploads[upload_id].update(process_running=True, process_status="PENDING")
        self.polls[upload_id] = 0

    def _visible(self, owner):
        return [e for e in self.entries.values() if owner in ("visible", "user", "staging", "all")
                or (owner in (None, "public", "shared") and e["published"])]

    def _zip(self, files):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name, data in files:
                archive.writestr(name, data)
        return httpx.Response(200, content=buffer.getvalue())

    # ── routing ──────────────────────────────────────────────────────────────
    def __call__(self, request: httpx.Request) -> httpx.Response:
        raw = request.url.raw_path.decode().split("/api/v1", 1)[1].split("?", 1)[0]
        path = unquote(raw)
        self.requests.append((request.method, path))
        body = json.loads(request.read() or b"null") if request.headers.get("Content-Type", "").startswith(
            "application/json") else None
        if path.startswith("/entries"):
            return self._entries(request, path, body)
        if path.startswith("/datasets"):
            return self._datasets(request, path, body)
        if path.startswith("/metainfo/"):
            return httpx.Response(200, json=PACKAGE)
        return self._uploads(request, path, body)

    def _datasets(self, request, path, body):
        parts = path.strip("/").split("/")
        if path == "/datasets" and request.method == "GET":
            items = list(self.datasets.values())
            return httpx.Response(200, json={"pagination": {"total": len(items)}, "data": items})
        if path == "/datasets":
            dataset_id = f"DS{len(self.datasets) + 1}"
            self.datasets[dataset_id] = {
                "dataset_id": dataset_id, "dataset_name": body["dataset_name"], "user_id": "alice-id",
                "dataset_type": body.get("dataset_type", "owned"),
                "entries": list(body.get("entries") or [e["entry_id"] for e in self.entries.values()
                                                       if body.get("query") and
                                                       e["upload_id"] == body["query"].get("upload_id")]),
                "doi": None, "dataset_create_time": "2026-11-27T10:00:00Z"}
            return httpx.Response(200, json={"dataset_id": dataset_id, "data": self.datasets[dataset_id]})
        dataset = self.datasets.get(parts[1])
        if dataset is None:
            return httpx.Response(404)
        if parts[2:] == ["action", "doi"]:
            dataset["doi"] = "10.17172/NOMAD/2026.11.27-1"
        elif request.method == "DELETE":
            if dataset["doi"]:
                return httpx.Response(400, json={"detail": "Datasets with a DOI cannot be deleted."})
            del self.datasets[parts[1]]
        return httpx.Response(200, json={"dataset_id": parts[1], "data": dataset})

    def _uploads(self, request, path, body):
        parts = path.strip("/").split("/")
        if path == "/uploads/bundle":
            upload_id = f"UP{len(self.uploads) + 1}"
            self.uploads[upload_id] = self._upload(upload_id, "Si PBE relaxation (imported)")
            (self.server / upload_id).mkdir(parents=True)
            return self._snapshot(upload_id)
        if path == "/uploads":
            if request.method == "GET":
                items = list(self.uploads.values())
                if request.url.params.get("is_published") == "false":
                    items = [u for u in items if not u["published"]]
                return httpx.Response(200, json={"query": {}, "pagination": {"total": len(items)}, "data": items})
            upload_id = f"UP{len(self.uploads) + 1}"
            self.uploads[upload_id] = self._upload(upload_id, request.url.params.get("upload_name"))
            (self.server / upload_id).mkdir(parents=True)
            self.polls[upload_id] = 0
            return self._snapshot(upload_id)
        upload_id, rest = parts[1], parts[2:]
        upload = self.uploads[upload_id]
        folder = self.server / upload_id
        if not rest:
            if request.method == "DELETE":
                upload.update(process_status="DELETED", process_running=False)
                return self._snapshot(upload_id)
            self.polls[upload_id] = self.polls.get(upload_id, 0) + 1
            if upload["process_running"] and self.polls[upload_id] >= 2:
                upload.update(process_running=False, process_status="SUCCESS",
                              entries=1 if upload_id == "UP1" else 0)
            return self._snapshot(upload_id)
        if rest == ["bundle"]:
            files = [("bundle_info.json", json.dumps({"upload_id": upload_id, "source": "nomad-lab.eu"}))]
            files += [(f"raw/{p.relative_to(folder).as_posix()}", p.read_bytes())
                      for p in sorted(folder.rglob("*")) if p.is_file()]
            return self._zip(files)
        if rest == ["entries"]:
            data = [{"entry_id": e["entry_id"], "upload_id": upload_id, "mainfile": e["mainfile"],
                     "parser_name": e["parser_name"], "process_status": "SUCCESS", "process_running": False,
                     "errors": [], "warnings": []} for e in self.entries.values() if e["upload_id"] == upload_id]
            return httpx.Response(200, json={"pagination": {"total": len(data)}, "processing_successful": len(data),
                                             "processing_failed": 0, "data": data})
        if rest[:1] == ["entries"]:
            entry = self.entries[rest[1]]
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": {
                "entry_id": entry["entry_id"], "upload_id": upload_id, "mainfile": entry["mainfile"],
                "parser_name": entry["parser_name"], "process_status": "SUCCESS", "process_running": False}})
        if rest == ["edit"]:
            if not body.get("verify_only"):
                for key, value in body.get("metadata", {}).items():
                    if isinstance(value, dict) and "add" in value:
                        upload[key] = upload.get(key, []) + value["add"]
                    elif isinstance(value, dict) and "remove" in value:
                        upload[key] = [v for v in upload.get(key, []) if v not in value["remove"]]
                    else:
                        upload[key] = value
            return self._snapshot(upload_id)
        if rest[:1] == ["action"]:
            action = rest[1]
            if action == "process":
                self._start(upload_id)
            elif action == "stop-processing":
                upload.update(process_running=False, process_status="FAILURE",
                              last_status_message="Process stopped by the user")
            elif action == "publish":
                months = int(request.url.params.get("embargo_length", upload["embargo_length"]))
                upload.update(published=True, embargo_length=months, with_embargo=months > 0)
                for entry in self.entries.values():
                    entry["published"] = entry["upload_id"] == upload_id or entry["published"]
            elif action == "lift-embargo":
                upload.update(with_embargo=False, embargo_length=0)
            return self._snapshot(upload_id)
        if rest[0] == "rawdir":
            target = folder.joinpath(*rest[1:])
            if not target.exists():
                return httpx.Response(404)
            relative = "/".join(rest[1:])
            if target.is_file():
                return httpx.Response(200, json={"path": relative, "access": "unpublished",
                                                 "file_metadata": {"name": target.name, "size": target.stat().st_size,
                                                                   **({"entry_id": "E_relax", "parser_name": "parsers/vasp"}
                                                                      if target.name == "vasprun.xml" else {})}})
            children = sorted(target.iterdir(), key=lambda child: child.name)
            return httpx.Response(200, json={"path": relative, "access": "unpublished", "directory_metadata": {
                "name": target.name, "content": [
                    {"name": c.name, "is_file": c.is_file(), "size": c.stat().st_size if c.is_file() else None,
                     "entry_id": "E_relax" if c.name == "vasprun.xml" else None,
                     "parser_name": "parsers/vasp" if c.name == "vasprun.xml" else None} for c in children]}})
        if rest == ["raw"] and request.method == "GET":
            return self._zip((str(p.relative_to(folder)).replace("\\", "/"), p.read_bytes())
                             for p in sorted(folder.rglob("*")) if p.is_file())
        if rest[0] == "raw" and request.method == "GET":
            target = folder.joinpath(*rest[1:])
            if not target.exists():
                return httpx.Response(404)
            if target.is_dir():
                return self._zip((str(p.relative_to(folder)).replace("\\", "/"), p.read_bytes())
                                 for p in sorted(target.rglob("*")) if p.is_file())
            data = target.read_bytes()
            offset = int(request.url.params.get("offset", 0))
            length = int(request.url.params.get("length", -1))
            return httpx.Response(200, content=data[offset:] if length < 0 else data[offset:offset + length])
        if rest[0] == "raw" and request.method == "PUT":
            target = folder.joinpath(*rest[1:])
            target.mkdir(parents=True, exist_ok=True)
            boundary = request.headers["Content-Type"].split("boundary=", 1)[1].encode()
            for chunk in request.content.split(b"--" + boundary)[1:-1]:
                head, _, data = chunk.partition(b"\r\n\r\n")
                name = head.split(b'filename="', 1)[1].split(b'"', 1)[0].decode()
                (target / name).write_bytes(data[:-2])
            if request.url.params.get("trigger_processing") != "false":
                self._start(upload_id)
            return self._snapshot(upload_id)
        if rest[0] == "raw" and request.method == "DELETE":
            target = folder.joinpath(*rest[1:])
            shutil.rmtree(target) if target.is_dir() else target.unlink()
            if request.url.params.get("trigger_processing") != "false":
                self._start(upload_id)
            return self._snapshot(upload_id)
        if rest[0] == "raw-create-dir":
            folder.joinpath(*rest[1:]).mkdir(parents=True)
            return self._snapshot(upload_id)
        return httpx.Response(404)

    def _entries(self, request, path, body):
        body = body or {}
        owner = body.get("owner")
        if path == "/entries/query":
            hits = self._visible(owner)
            if "upload_id" in (body.get("query") or {}):
                hits = [e for e in hits if e["upload_id"] == body["query"]["upload_id"]]
            aggregations = None
            if body.get("aggregations"):
                aggregations = {"elements": {"terms": {"data": [{"value": "Si", "count": len(hits)}]}}}
            include = (body.get("required") or {}).get("include")
            data = [{k: v for k, v in e.items() if not include or k in include or k.split(".")[0] in
                     {i.split(".")[0] for i in include}} for e in hits]
            return httpx.Response(200, json={"owner": owner or "public", "pagination": {"total": len(data)},
                                             "data": data, "aggregations": aggregations})
        if path == "/entries/archive/query":
            hits = self._visible(owner)
            return httpx.Response(200, json={"pagination": {"total": len(hits)}, "data": [
                {"entry_id": e["entry_id"], "upload_id": e["upload_id"], "parser_name": e["parser_name"],
                 "archive": _select(ARCHIVE, body["required"])} for e in hits]})
        if path == "/entries/archive/download/query":
            return self._zip((f"{e['entry_id']}.json", json.dumps(ARCHIVE)) for e in self._visible(owner))
        if path == "/entries/edit":
            selected = body.get("entries") or [e["entry_id"] for e in self.entries.values()
                                               if e["upload_id"] == (body.get("query") or {}).get("upload_id")]
            if not body.get("verify_only"):
                for entry_id in selected:
                    for key, value in body["metadata"].items():
                        if isinstance(value, dict) and "add" in value:
                            self.entries[entry_id][key] = self.entries[entry_id].get(key) or []
                            self.entries[entry_id][key] += value["add"]
                            if key == "datasets":
                                for dataset_id in value["add"]:
                                    self.datasets[dataset_id]["entries"].append(entry_id)
                        elif isinstance(value, dict) and "remove" in value:
                            self.entries[entry_id][key] = [v for v in self.entries[entry_id].get(key) or []
                                                           if v not in value["remove"]]
                            if key == "datasets":
                                for dataset_id in value["remove"]:
                                    self.datasets[dataset_id]["entries"].remove(entry_id)
                        else:
                            self.entries[entry_id][key] = value
            return httpx.Response(200, json=body)
        if path == "/entries/rawdir/query":
            data = []
            for e in self._visible(owner):
                folder = self.server / e["upload_id"] / Path(e["mainfile"]).parent
                data.append({"entry_id": e["entry_id"], "upload_id": e["upload_id"], "mainfile": e["mainfile"],
                             "files": [{"path": f"relax/{f.name}", "size": f.stat().st_size}
                                       for f in sorted(folder.iterdir(), key=lambda f: f.name) if f.is_file()]})
            return httpx.Response(200, json={"owner": owner or "public", "pagination": {"total": len(data)},
                                             "data": data})
        if path == "/entries/raw/query":
            return self._zip((f"{e['upload_id']}/{e['mainfile']}", (self.server / e["upload_id"] / e["mainfile"])
                              .read_bytes()) for e in self._visible(owner))
        parts = path.strip("/").split("/")
        entry = self.entries.get(parts[1])
        if entry is None:
            return httpx.Response(404)
        rest = parts[2:]
        folder = self.server / entry["upload_id"] / Path(entry["mainfile"]).parent
        if not rest:
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": entry})
        if rest == ["archive", "query"]:
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": {
                "entry_id": entry["entry_id"], "upload_id": entry["upload_id"], "parser_name": entry["parser_name"],
                "archive": _select(ARCHIVE, body["required"])}})
        if rest == ["archive", "download"]:
            return httpx.Response(200, content=json.dumps(ARCHIVE, indent=1).encode())
        if rest == ["rawdir"]:
            files = sorted(folder.iterdir(), key=lambda p: p.name != "vasprun.xml")
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": {
                "entry_id": entry["entry_id"], "upload_id": entry["upload_id"], "mainfile": entry["mainfile"],
                "files": [{"path": f"relax/{p.name}", "size": p.stat().st_size} for p in files if p.is_file()]}})
        if rest == ["raw"]:
            return self._zip((f"relax/{p.name}", p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file())
        if rest[0] == "raw":
            data = folder.joinpath(*rest[1:]).read_bytes()
            offset = int(request.url.params.get("offset", 0))
            length = int(request.url.params.get("length", -1))
            return httpx.Response(200, content=data[offset:] if length < 0 else data[offset:offset + length])
        return httpx.Response(404)


@pytest.fixture
def nomad_data(nomad_http, monkeypatch, tmp_path):
    """Run an example in a fresh working folder against the fake NOMAD."""
    server, work = tmp_path / "server", tmp_path / "work"
    shutil.copytree(SI, server / "UP1", ignore=shutil.ignore_patterns("archive_*.json"))
    shutil.copytree(SI / "relax", work / "relax")
    (work / "notes.md").write_text("# Relaxation notes\n")
    with zipfile.ZipFile(work / "unsafe.zip", "w") as archive:
        archive.writestr("../outside.txt", "x")
    monkeypatch.chdir(work)
    monkeypatch.setenv("NOMAD_PAT", "example-pat")
    monkeypatch.setenv("NOMAD_ADMIN_PAT", "example-admin-pat")
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    fake = FakeNomad(server)
    nomad_http.respond = fake
    return fake
