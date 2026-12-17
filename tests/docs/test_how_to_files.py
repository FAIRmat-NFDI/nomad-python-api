# mypy: disable-error-code="union-attr,index,operator,arg-type"
# NOMAD's models mark most fields optional, and build some at runtime (Dataset), so a type checker
# flags reads that are fine on real replies; the examples read them the way a reader would.
"""How-to: list an entry's files, download them, and read its archive."""

from __future__ import annotations

import pytest
from fakes import FakeNomad
from fakes.samples import ENTRIES, archive, raw_file, rawdir

ENTRY_ID = ENTRIES[0]["entry_id"]


@pytest.fixture
def entry(central: FakeNomad) -> FakeNomad:
    central.route("GET", "/entries/{entry_id}/rawdir", rawdir)
    central.route("GET", "/entries/{entry_id}/raw/{path:path}", raw_file)
    central.route("POST", "/entries/{entry_id}/archive/query", archive)
    return central


def test_list_and_download_an_entrys_files(entry: FakeNomad, capsys: pytest.CaptureFixture[str]) -> None:
    from nomad_python_api import NomadClient

    client = NomadClient()
    entry_id = ENTRY_ID
    # --8<-- [start:list]
    from nomad_python_api.api.entries import get_entry_rawdir

    files = get_entry_rawdir.sync(entry_id, client=client).data.files
    for file in files:
        print(file.path, file.size)
    # --8<-- [end:list]

    # --8<-- [start:download]
    from pathlib import Path

    from nomad_python_api.api.entries import get_entry_raw_file

    folder = Path("downloads")
    for file in files:
        target = folder / file.path
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as out:  # written in chunks: large files never sit in memory
            get_entry_raw_file.sync(entry_id, file.path, client=client, sink=out.write)
    # --8<-- [end:download]

    # --8<-- [start:part]
    head = bytearray()
    get_entry_raw_file.sync(entry_id, "SiO2/quartz/vasprun.xml", client=client, offset=0, length=21, sink=head.extend)
    print(head.decode())  # <?xml version="1.0"?>
    # --8<-- [end:part]
    client.close()
    assert Path("downloads/SiO2/quartz/OUTCAR").exists()
    assert capsys.readouterr().out.splitlines()[-1] == '<?xml version="1.0"?>'


def test_read_part_of_an_entrys_archive(entry: FakeNomad, capsys: pytest.CaptureFixture[str]) -> None:
    from nomad_python_api import NomadClient

    client = NomadClient()
    entry_id = ENTRY_ID
    # --8<-- [start:archive]
    from nomad_python_api.api.entries import post_entry_archive_query
    from nomad_python_api.models import EntryArchiveRequest

    reply = post_entry_archive_query.sync(
        entry_id,
        client=client,
        body=EntryArchiveRequest(required={"results": {"properties": {"electronic": "*"}}}),
    )
    archive = reply.data.archive  # a dict with only the parts you asked for
    band_gap = archive["results"]["properties"]["electronic"]["band_gap"][0]["value"]  # in joules
    print(f"Band gap: {band_gap / 1.602176634e-19:.2f} eV")
    # --8<-- [end:archive]
    client.close()
    assert "Band gap: 5.55 eV" in capsys.readouterr().out
