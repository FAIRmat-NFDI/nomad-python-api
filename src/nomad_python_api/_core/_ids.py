"""Turn every documented form of a resource into its validated ID.

Operations accept an ID string, a typed record or data object with the ID
attribute (``Upload``, ``Project``, ``Entry``, ``Dataset`` …), a ``nomad:``
reference, or a REST-shaped mapping such as ``{"upload_id": "UP1"}``.
"""

import re
from collections.abc import Mapping

from ._references import Reference

_ID = re.compile(r"[A-Za-z0-9_-]+")
_FORMS = {
    "upload_id": "an upload ID, an Upload, a Project, a 'nomad:/uploads/<id>' reference, or {'upload_id': ...}",
    "entry_id": "an entry ID, an Entry, a 'nomad:/uploads/<id>/archive/<entry_id>' reference, or {'entry_id': ...}",
    "dataset_id": "a dataset ID, a Dataset, or {'dataset_id': ...}",
}


def resource_id(target: object, key: str) -> str:
    """Return the ``key`` (``upload_id``, ``entry_id``, ``dataset_id``) of ``target``."""
    if isinstance(target, Mapping):
        value = target.get(key)
    elif isinstance(target, str) and target.startswith(("nomad:", "/uploads/")):
        value = _from_reference(target, key)
    elif isinstance(target, str):
        value = target
    else:
        value = getattr(target, key, None)
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError(f"Supply {_FORMS[key]}.")
    return value


def _from_reference(text: str, key: str) -> str:
    ref = Reference.parse(text)
    if ref.fragment:
        raise ValueError(f"{text!r} points inside an archive; pass the entry or project reference.")
    if key == "upload_id":
        if ref.entry_id:
            raise ValueError(f"{text!r} names an entry; for the project use 'nomad:/uploads/{ref.upload_id}'.")
        return ref.upload_id
    if key == "entry_id":
        if not ref.entry_id:
            raise ValueError(f"{text!r} names a project; pass an entry reference or entry ID.")
        return ref.entry_id
    raise ValueError("Datasets have no nomad: reference; pass the dataset ID.")
