from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.pat_query_state_type_0 import (
    PATQueryStateType0,
    check_pat_query_state_type_0,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="PATQuery")


@_attrs_define
class PATQuery:
    created_after: datetime.datetime | None | Unset = UNSET
    created_before: datetime.datetime | None | Unset = UNSET
    expires_after: datetime.datetime | None | Unset = UNSET
    expires_before: datetime.datetime | None | Unset = UNSET
    last_used_after: datetime.datetime | None | Unset = UNSET
    last_used_before: datetime.datetime | None | Unset = UNSET
    revoked: bool | None | Unset = UNSET
    """ Filter by explicitly revoked status """
    search: None | str | Unset = UNSET
    """ Search by token name (case-insensitive) """
    state: None | PATQueryStateType0 | Unset = UNSET
    """ Filter by active/inactive state """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_after: None | str | Unset
        if isinstance(self.created_after, Unset):
            created_after = UNSET
        elif isinstance(self.created_after, datetime.datetime):
            created_after = self.created_after.isoformat()
        else:
            created_after = self.created_after

        created_before: None | str | Unset
        if isinstance(self.created_before, Unset):
            created_before = UNSET
        elif isinstance(self.created_before, datetime.datetime):
            created_before = self.created_before.isoformat()
        else:
            created_before = self.created_before

        expires_after: None | str | Unset
        if isinstance(self.expires_after, Unset):
            expires_after = UNSET
        elif isinstance(self.expires_after, datetime.datetime):
            expires_after = self.expires_after.isoformat()
        else:
            expires_after = self.expires_after

        expires_before: None | str | Unset
        if isinstance(self.expires_before, Unset):
            expires_before = UNSET
        elif isinstance(self.expires_before, datetime.datetime):
            expires_before = self.expires_before.isoformat()
        else:
            expires_before = self.expires_before

        last_used_after: None | str | Unset
        if isinstance(self.last_used_after, Unset):
            last_used_after = UNSET
        elif isinstance(self.last_used_after, datetime.datetime):
            last_used_after = self.last_used_after.isoformat()
        else:
            last_used_after = self.last_used_after

        last_used_before: None | str | Unset
        if isinstance(self.last_used_before, Unset):
            last_used_before = UNSET
        elif isinstance(self.last_used_before, datetime.datetime):
            last_used_before = self.last_used_before.isoformat()
        else:
            last_used_before = self.last_used_before

        revoked: bool | None | Unset
        if isinstance(self.revoked, Unset):
            revoked = UNSET
        else:
            revoked = self.revoked

        search: None | str | Unset
        if isinstance(self.search, Unset):
            search = UNSET
        else:
            search = self.search

        state: None | str | Unset
        if isinstance(self.state, Unset):
            state = UNSET
        elif isinstance(self.state, str):
            state = self.state
        else:
            state = self.state

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if created_after is not UNSET:
            field_dict["created_after"] = created_after
        if created_before is not UNSET:
            field_dict["created_before"] = created_before
        if expires_after is not UNSET:
            field_dict["expires_after"] = expires_after
        if expires_before is not UNSET:
            field_dict["expires_before"] = expires_before
        if last_used_after is not UNSET:
            field_dict["last_used_after"] = last_used_after
        if last_used_before is not UNSET:
            field_dict["last_used_before"] = last_used_before
        if revoked is not UNSET:
            field_dict["revoked"] = revoked
        if search is not UNSET:
            field_dict["search"] = search
        if state is not UNSET:
            field_dict["state"] = state

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_created_after(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_after_type_0 = isoparse(data)

                return created_after_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        created_after = _parse_created_after(d.pop("created_after", UNSET))

        def _parse_created_before(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_before_type_0 = isoparse(data)

                return created_before_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        created_before = _parse_created_before(d.pop("created_before", UNSET))

        def _parse_expires_after(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_after_type_0 = isoparse(data)

                return expires_after_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        expires_after = _parse_expires_after(d.pop("expires_after", UNSET))

        def _parse_expires_before(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_before_type_0 = isoparse(data)

                return expires_before_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        expires_before = _parse_expires_before(d.pop("expires_before", UNSET))

        def _parse_last_used_after(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                last_used_after_type_0 = isoparse(data)

                return last_used_after_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        last_used_after = _parse_last_used_after(d.pop("last_used_after", UNSET))

        def _parse_last_used_before(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                last_used_before_type_0 = isoparse(data)

                return last_used_before_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        last_used_before = _parse_last_used_before(d.pop("last_used_before", UNSET))

        def _parse_revoked(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        revoked = _parse_revoked(d.pop("revoked", UNSET))

        def _parse_search(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        search = _parse_search(d.pop("search", UNSET))

        def _parse_state(data: object) -> None | PATQueryStateType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                state_type_0 = check_pat_query_state_type_0(data)

                return state_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PATQueryStateType0 | Unset, data)

        state = _parse_state(d.pop("state", UNSET))

        pat_query = cls(
            created_after=created_after,
            created_before=created_before,
            expires_after=expires_after,
            expires_before=expires_before,
            last_used_after=last_used_after,
            last_used_before=last_used_before,
            revoked=revoked,
            search=search,
            state=state,
        )

        pat_query.additional_properties = d
        return pat_query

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
