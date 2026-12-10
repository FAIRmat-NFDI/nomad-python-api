"""Dataset, metainfo, and bundle operations send only documented routes and fields."""

import zipfile

import httpx

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api import datasets as dataset_ops
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import _operations as upload_ops
from fake_nomad import nomad_info

DS = {"dataset_id": "DS1"}
UPLOAD = {"upload_id": "UP1", "process_status": "SUCCESS", "process_running": False}


def test_dataset_metainfo_and_bundle_operations_match_the_contract(nomad_http, contract, tmp_path):
    def respond(request):
        path = request.url.path
        if path.endswith("/bundle") and request.method == "GET":
            return httpx.Response(200, content=b"zip")
        if path.endswith("/uploads/bundle"):
            request.read()
            return httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD})
        if "/metainfo/" in path:
            return httpx.Response(200, json={"snapshot_section_ids": [], "data": {}})
        if "/schemas/" in path:
            return httpx.Response(200, json={"$id": "x/schemas/a.B@" + "0" * 40, "properties": {}})
        if path.endswith("/info"):
            return httpx.Response(200, json=nomad_info())
        if request.method == "GET" and path.endswith("/datasets"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [DS]})
        return httpx.Response(200, json={"dataset_id": "DS1", "data": DS})

    nomad_http.respond = respond
    bundle = tmp_path / "b.zip"
    with zipfile.ZipFile(bundle, "w") as archive:
        archive.writestr("bundle_info.json", "{}")
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        list(client.datasets.list(dataset_id="DS1", dataset_name="Si", user_id="u", dataset_type="owned",
                                  doi="10.1/x", prefix="S", page_size=5))
        client.datasets.get("DS1")
        client.datasets.create(dataset_name="Si", dataset_type="foreign", query={"upload_id": "UP1"},
                               entries=["E1"])
        client.datasets.assign_doi("DS1")
        client.datasets.delete("DS1")
        client.metainfo.get_package("a" * 40)
        client.metainfo.get_schema("nomad.datamodel.metainfo.eln.ELNSample", unit_value=True,
                                   section_subtypes=True, property_subtypes=True)
        client.info.get()
        client.uploads.download_bundle("UP1", destination=tmp_path / "x.zip", include_raw_files=True,
                                       include_archive_files=True, include_datasets=True, include_schemas=False)
        client.uploads.import_bundle(file=bundle, embargo_length=0)

    routes = {(r.method, contract.check(r)) for r in nomad_http.requests}
    expected = {(op.method, op.path) for op in dataset_ops._OPS.values()}
    expected |= {(upload_ops._OPS[n].method, upload_ops._OPS[n].path) for n in ("download_bundle", "import_bundle")}
    expected |= {("GET", "/metainfo/{definition_id}"), ("GET", "/schemas/{schema_id}"), ("GET", "/info")}
    assert expected <= routes
