from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="All")


@_attrs_define
class All:
    all_: list[bool | datetime.datetime | float | int | str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        all_: list[bool | float | int | str] | Unset = UNSET
        if not isinstance(self.all_, Unset):
            all_ = []
            for all_item_data in self.all_:
                all_item: bool | float | int | str
                if isinstance(all_item_data, datetime.datetime):
                    all_item = all_item_data.isoformat()
                else:
                    all_item = all_item_data
                all_.append(all_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if all_ is not UNSET:
            field_dict["all"] = all_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _all_ = d.pop("all", UNSET)
        all_: list[bool | datetime.datetime | float | int | str] | Unset = UNSET
        if _all_ is not UNSET:
            all_ = []
            for all_item_data in _all_:

                def _parse_all_item(
                    data: object,
                ) -> bool | datetime.datetime | float | int | str:
                    try:
                        if not isinstance(data, str):
                            raise TypeError()
                        all_item_type_4 = isoparse(data)

                        return all_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    return cast(bool | datetime.datetime | float | int | str, data)

                all_item = _parse_all_item(all_item_data)

                all_.append(all_item)

        all_ = cls(
            all_=all_,
        )

        return all_
