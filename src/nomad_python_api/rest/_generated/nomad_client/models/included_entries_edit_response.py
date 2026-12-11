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
    from ..models.included_entries_edit_response_query_type_6 import (
        IncludedEntriesEditResponseQueryType6,
    )
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or


T = TypeVar("T", bound="IncludedEntriesEditResponse")


@_attrs_define
class IncludedEntriesEditResponse:
    query: (
        And
        | Criteria
        | Empty
        | IncludedEntriesEditResponseQueryType6
        | Nested
        | None
        | Not
        | Or
        | Unset
    ) = UNSET
    """ Query for included entries. """
    timestamp: datetime.datetime | None | Unset = UNSET
    """ Timestamp of the query. """
    total: int | None | Unset = UNSET
    """ Number of included entries. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.included_entries_edit_response_query_type_6 import (
            IncludedEntriesEditResponseQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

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
        elif isinstance(self.query, IncludedEntriesEditResponseQueryType6):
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

        total: int | None | Unset
        if isinstance(self.total, Unset):
            total = UNSET
        else:
            total = self.total

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if query is not UNSET:
            field_dict["query"] = query
        if timestamp is not UNSET:
            field_dict["timestamp"] = timestamp
        if total is not UNSET:
            field_dict["total"] = total

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.included_entries_edit_response_query_type_6 import (
            IncludedEntriesEditResponseQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        d = dict(src_dict)

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | Empty
            | IncludedEntriesEditResponseQueryType6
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
                query_type_6 = IncludedEntriesEditResponseQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | Empty
                | IncludedEntriesEditResponseQueryType6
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

        def _parse_total(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        total = _parse_total(d.pop("total", UNSET))

        included_entries_edit_response = cls(
            query=query,
            timestamp=timestamp,
            total=total,
        )

        included_entries_edit_response.additional_properties = d
        return included_entries_edit_response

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
