from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.dataset_type import DatasetType, check_dataset_type
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.criteria import Criteria
    from ..models.dataset_create_query_type_6 import DatasetCreateQueryType6
    from ..models.empty import Empty
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or


T = TypeVar("T", bound="DatasetCreate")


@_attrs_define
class DatasetCreate:
    dataset_name: None | str | Unset = UNSET
    """ The new name for the dataset. """
    dataset_type: DatasetType | None | Unset = UNSET
    entries: list[str] | None | Unset = UNSET
    query: (
        And
        | Criteria
        | DatasetCreateQueryType6
        | Empty
        | Nested
        | None
        | Not
        | Or
        | Unset
    ) = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.dataset_create_query_type_6 import DatasetCreateQueryType6
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        dataset_name: None | str | Unset
        if isinstance(self.dataset_name, Unset):
            dataset_name = UNSET
        else:
            dataset_name = self.dataset_name

        dataset_type: None | str | Unset
        if isinstance(self.dataset_type, Unset):
            dataset_type = UNSET
        elif isinstance(self.dataset_type, str):
            dataset_type = self.dataset_type
        else:
            dataset_type = self.dataset_type

        entries: list[str] | None | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        elif isinstance(self.entries, list):
            entries = self.entries

        else:
            entries = self.entries

        query: dict[str, Any] | None | Unset
        if isinstance(self.query, Unset):
            query = UNSET
        elif isinstance(self.query, And):
            query = self.query.to_dict()
        elif isinstance(self.query, Or):
            query = self.query.to_dict()
        elif isinstance(self.query, Not):
            query = self.query.to_dict()
        elif isinstance(self.query, Nested):
            query = self.query.to_dict()
        elif isinstance(self.query, Criteria):
            query = self.query.to_dict()
        elif isinstance(self.query, Empty):
            query = self.query.to_dict()
        elif isinstance(self.query, DatasetCreateQueryType6):
            query = self.query.to_dict()
        else:
            query = self.query

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if dataset_name is not UNSET:
            field_dict["dataset_name"] = dataset_name
        if dataset_type is not UNSET:
            field_dict["dataset_type"] = dataset_type
        if entries is not UNSET:
            field_dict["entries"] = entries
        if query is not UNSET:
            field_dict["query"] = query

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.dataset_create_query_type_6 import DatasetCreateQueryType6
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        d = dict(src_dict)

        def _parse_dataset_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        dataset_name = _parse_dataset_name(d.pop("dataset_name", UNSET))

        def _parse_dataset_type(data: object) -> DatasetType | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                dataset_type_type_0 = check_dataset_type(data)

                return dataset_type_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DatasetType | None | Unset, data)

        dataset_type = _parse_dataset_type(d.pop("dataset_type", UNSET))

        def _parse_entries(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                entries_type_0 = cast(list[str], data)

                return entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        entries = _parse_entries(d.pop("entries", UNSET))

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | DatasetCreateQueryType6
            | Empty
            | Nested
            | None
            | Not
            | Or
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_0 = And.from_dict(data)

                return query_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_1 = Or.from_dict(data)

                return query_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_2 = Not.from_dict(data)

                return query_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_3 = Nested.from_dict(data)

                return query_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_4 = Criteria.from_dict(data)

                return query_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_5 = Empty.from_dict(data)

                return query_type_5
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_6 = DatasetCreateQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | DatasetCreateQueryType6
                | Empty
                | Nested
                | None
                | Not
                | Or
                | Unset,
                data,
            )

        query = _parse_query(d.pop("query", UNSET))

        dataset_create = cls(
            dataset_name=dataset_name,
            dataset_type=dataset_type,
            entries=entries,
            query=query,
        )

        dataset_create.additional_properties = d
        return dataset_create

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
