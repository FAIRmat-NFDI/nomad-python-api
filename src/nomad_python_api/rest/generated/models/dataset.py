from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.dataset_query_type_0 import DatasetQueryType0


T = TypeVar("T", bound="Dataset")


@_attrs_define
class Dataset:
    dataset_create_time: datetime.datetime | None | Unset = UNSET
    """ The date when the dataset was first created. """
    dataset_id: None | str | Unset = UNSET
    """ The unique identifier for this dataset as a string. It should be
    a randomly generated UUID, similar to other nomad ids. """
    dataset_modified_time: datetime.datetime | None | Unset = UNSET
    """ The date when the dataset was last modified. An owned dataset
    can only be extended after a DOI was assigned. A foreign dataset cannot be changed
    once a DOI was assigned. """
    dataset_name: None | str | Unset = UNSET
    """ The human-readable name of the dataset as string. The dataset name must be
    unique for the user. """
    dataset_type: None | str | Unset = UNSET
    """ The type determined if a dataset is owned, i.e. was created by
    the authors of the contained entries; or if a dataset is foreign,
    i.e. it was created by someone not necessarily related to the entries. """
    doi: None | str | Unset = UNSET
    """ The optional Document Object Identifier (DOI) associated with this dataset.
    Nomad can register DOIs that link back to the respective representation of
    the dataset in the nomad UI. This quantity holds the string representation of
    this DOI. There is only one per dataset. The DOI is just the DOI name, not its
    full URL, e.g. "10.17172/nomad/2019.10.29-1". """
    entries: None | str | Unset = UNSET
    pid: None | str | Unset = UNSET
    """ The original NOMAD CoE Repository dataset PID. Old DOIs still reference
    datasets based on this id. Is not used for new datasets. """
    query: DatasetQueryType0 | None | Unset = UNSET
    user_id: None | str | Unset = UNSET
    """ The unique user_id of the owner and creator of this dataset. The owner
    must not change after creation. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.dataset_query_type_0 import DatasetQueryType0

        dataset_create_time: None | str | Unset
        if isinstance(self.dataset_create_time, Unset):
            dataset_create_time = UNSET
        elif isinstance(self.dataset_create_time, datetime.datetime):
            dataset_create_time = self.dataset_create_time.isoformat()
        else:
            dataset_create_time = self.dataset_create_time

        dataset_id: None | str | Unset
        if isinstance(self.dataset_id, Unset):
            dataset_id = UNSET
        else:
            dataset_id = self.dataset_id

        dataset_modified_time: None | str | Unset
        if isinstance(self.dataset_modified_time, Unset):
            dataset_modified_time = UNSET
        elif isinstance(self.dataset_modified_time, datetime.datetime):
            dataset_modified_time = self.dataset_modified_time.isoformat()
        else:
            dataset_modified_time = self.dataset_modified_time

        dataset_name: None | str | Unset
        if isinstance(self.dataset_name, Unset):
            dataset_name = UNSET
        else:
            dataset_name = self.dataset_name

        dataset_type: None | str | Unset
        if isinstance(self.dataset_type, Unset):
            dataset_type = UNSET
        else:
            dataset_type = self.dataset_type

        doi: None | str | Unset
        if isinstance(self.doi, Unset):
            doi = UNSET
        else:
            doi = self.doi

        entries: None | str | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        else:
            entries = self.entries

        pid: None | str | Unset
        if isinstance(self.pid, Unset):
            pid = UNSET
        else:
            pid = self.pid

        query: dict[str, Any] | None | Unset
        if isinstance(self.query, Unset):
            query = UNSET
        elif isinstance(self.query, DatasetQueryType0):
            query = self.query.to_dict()
        else:
            query = self.query

        user_id: None | str | Unset
        if isinstance(self.user_id, Unset):
            user_id = UNSET
        else:
            user_id = self.user_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if dataset_create_time is not UNSET:
            field_dict["dataset_create_time"] = dataset_create_time
        if dataset_id is not UNSET:
            field_dict["dataset_id"] = dataset_id
        if dataset_modified_time is not UNSET:
            field_dict["dataset_modified_time"] = dataset_modified_time
        if dataset_name is not UNSET:
            field_dict["dataset_name"] = dataset_name
        if dataset_type is not UNSET:
            field_dict["dataset_type"] = dataset_type
        if doi is not UNSET:
            field_dict["doi"] = doi
        if entries is not UNSET:
            field_dict["entries"] = entries
        if pid is not UNSET:
            field_dict["pid"] = pid
        if query is not UNSET:
            field_dict["query"] = query
        if user_id is not UNSET:
            field_dict["user_id"] = user_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.dataset_query_type_0 import DatasetQueryType0

        d = dict(src_dict)

        def _parse_dataset_create_time(
            data: object,
        ) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                dataset_create_time_type_0 = isoparse(data)

                return dataset_create_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        dataset_create_time = _parse_dataset_create_time(
            d.pop("dataset_create_time", UNSET)
        )

        def _parse_dataset_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        dataset_id = _parse_dataset_id(d.pop("dataset_id", UNSET))

        def _parse_dataset_modified_time(
            data: object,
        ) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                dataset_modified_time_type_0 = isoparse(data)

                return dataset_modified_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        dataset_modified_time = _parse_dataset_modified_time(
            d.pop("dataset_modified_time", UNSET)
        )

        def _parse_dataset_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        dataset_name = _parse_dataset_name(d.pop("dataset_name", UNSET))

        def _parse_dataset_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        dataset_type = _parse_dataset_type(d.pop("dataset_type", UNSET))

        def _parse_doi(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        doi = _parse_doi(d.pop("doi", UNSET))

        def _parse_entries(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entries = _parse_entries(d.pop("entries", UNSET))

        def _parse_pid(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        pid = _parse_pid(d.pop("pid", UNSET))

        def _parse_query(data: object) -> DatasetQueryType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_0 = DatasetQueryType0.from_dict(data)

                return query_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DatasetQueryType0 | None | Unset, data)

        query = _parse_query(d.pop("query", UNSET))

        def _parse_user_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        user_id = _parse_user_id(d.pop("user_id", UNSET))

        dataset = cls(
            dataset_create_time=dataset_create_time,
            dataset_id=dataset_id,
            dataset_modified_time=dataset_modified_time,
            dataset_name=dataset_name,
            dataset_type=dataset_type,
            doi=doi,
            entries=entries,
            pid=pid,
            query=query,
            user_id=user_id,
        )

        dataset.additional_properties = d
        return dataset

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
