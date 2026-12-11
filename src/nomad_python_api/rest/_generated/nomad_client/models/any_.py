from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="Any")


@_attrs_define
class Any:
    any_: list[bool | datetime.datetime | float | int | str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        any_: list[bool | float | int | str] | Unset = UNSET
        if not isinstance(self.any_, Unset):
            any_ = []
            for any_item_data in self.any_:
                any_item: bool | float | int | str
                if isinstance(any_item_data, datetime.datetime):
                    any_item = any_item_data.isoformat()
                else:
                    any_item = any_item_data
                any_.append(any_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if any_ is not UNSET:
            field_dict["any"] = any_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _any_ = d.pop("any", UNSET)
        any_: list[bool | datetime.datetime | float | int | str] | Unset = UNSET
        if _any_ is not UNSET:
            any_ = []
            for any_item_data in _any_:

                def _parse_any_item(
                    data: object,
                ) -> bool | datetime.datetime | float | int | str:
                    try:
                        if not isinstance(data, str):
                            raise TypeError()
                        any_item_type_4 = isoparse(data)

                        return any_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    return cast(bool | datetime.datetime | float | int | str, data)

                any_item = _parse_any_item(any_item_data)

                any_.append(any_item)

        any_ = cls(
            any_=any_,
        )

        return any_
