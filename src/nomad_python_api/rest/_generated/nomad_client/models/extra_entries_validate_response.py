from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.extra_entries_validate_response_entries_type_0_item import (
        ExtraEntriesValidateResponseEntriesType0Item,
    )
    from ..models.extra_entries_validate_response_query_type_6 import (
        ExtraEntriesValidateResponseQueryType6,
    )
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or
    from ..models.pagination_response import PaginationResponse


T = TypeVar("T", bound="ExtraEntriesValidateResponse")


@_attrs_define
class ExtraEntriesValidateResponse:
    entries: list[ExtraEntriesValidateResponseEntriesType0Item] | None | Unset = UNSET
    """ Entries matched by the query at the timestamp. """
    n_unpublished: int | None | Unset = UNSET
    """ Number of unpublished entries. """
    pagination: None | PaginationResponse | Unset = UNSET
    """ Pagination of queried data. """
    query: (
        And
        | Criteria
        | Empty
        | ExtraEntriesValidateResponseQueryType6
        | Nested
        | None
        | Not
        | Or
        | Unset
    ) = UNSET
    """ Query for included entries. """
    timestamp: datetime.datetime | None | Unset = UNSET
    """ Timestamp of the query. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.extra_entries_validate_response_query_type_6 import (
            ExtraEntriesValidateResponseQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or
        from ..models.pagination_response import PaginationResponse

        entries: list[dict[str, Any]] | None | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        elif isinstance(self.entries, list):
            entries = []
            for entries_type_0_item_data in self.entries:
                entries_type_0_item = entries_type_0_item_data.to_dict()
                entries.append(entries_type_0_item)

        else:
            entries = self.entries

        n_unpublished: int | None | Unset
        if isinstance(self.n_unpublished, Unset):
            n_unpublished = UNSET
        else:
            n_unpublished = self.n_unpublished

        pagination: dict[str, Any] | None | Unset
        if isinstance(self.pagination, Unset):
            pagination = UNSET
        elif isinstance(self.pagination, PaginationResponse):
            pagination = self.pagination.to_dict()
        else:
            pagination = self.pagination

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
        elif isinstance(self.query, ExtraEntriesValidateResponseQueryType6):
            query = self.query.to_dict()
        else:
            query = self.query

        timestamp: None | str | Unset
        if isinstance(self.timestamp, Unset):
            timestamp = UNSET
        elif isinstance(self.timestamp, datetime.datetime):
            timestamp = self.timestamp.isoformat()
        else:
            timestamp = self.timestamp

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if entries is not UNSET:
            field_dict["entries"] = entries
        if n_unpublished is not UNSET:
            field_dict["n_unpublished"] = n_unpublished
        if pagination is not UNSET:
            field_dict["pagination"] = pagination
        if query is not UNSET:
            field_dict["query"] = query
        if timestamp is not UNSET:
            field_dict["timestamp"] = timestamp

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.extra_entries_validate_response_entries_type_0_item import (
            ExtraEntriesValidateResponseEntriesType0Item,
        )
        from ..models.extra_entries_validate_response_query_type_6 import (
            ExtraEntriesValidateResponseQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or
        from ..models.pagination_response import PaginationResponse

        d = dict(src_dict)

        def _parse_entries(
            data: object,
        ) -> list[ExtraEntriesValidateResponseEntriesType0Item] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                entries_type_0 = []
                _entries_type_0 = data
                for entries_type_0_item_data in _entries_type_0:
                    entries_type_0_item = (
                        ExtraEntriesValidateResponseEntriesType0Item.from_dict(
                            entries_type_0_item_data
                        )
                    )

                    entries_type_0.append(entries_type_0_item)

                return entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                list[ExtraEntriesValidateResponseEntriesType0Item] | None | Unset, data
            )

        entries = _parse_entries(d.pop("entries", UNSET))

        def _parse_n_unpublished(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_unpublished = _parse_n_unpublished(d.pop("n_unpublished", UNSET))

        def _parse_pagination(data: object) -> None | PaginationResponse | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pagination_type_0 = PaginationResponse.from_dict(data)

                return pagination_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PaginationResponse | Unset, data)

        pagination = _parse_pagination(d.pop("pagination", UNSET))

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | Empty
            | ExtraEntriesValidateResponseQueryType6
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
                query_type_6 = ExtraEntriesValidateResponseQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | Empty
                | ExtraEntriesValidateResponseQueryType6
                | Nested
                | None
                | Not
                | Or
                | Unset,
                data,
            )

        query = _parse_query(d.pop("query", UNSET))

        def _parse_timestamp(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                timestamp_type_0 = isoparse(data)

                return timestamp_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        timestamp = _parse_timestamp(d.pop("timestamp", UNSET))

        extra_entries_validate_response = cls(
            entries=entries,
            n_unpublished=n_unpublished,
            pagination=pagination,
            query=query,
            timestamp=timestamp,
        )

        extra_entries_validate_response.additional_properties = d
        return extra_entries_validate_response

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
