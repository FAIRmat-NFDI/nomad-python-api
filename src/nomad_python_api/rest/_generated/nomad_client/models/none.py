from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="None_")


@_attrs_define
class None_:
    none: list[bool | datetime.datetime | float | int | str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        none: list[bool | float | int | str] | Unset = UNSET
        if not isinstance(self.none, Unset):
            none = []
            for none_item_data in self.none:
                none_item: bool | float | int | str
                if isinstance(none_item_data, datetime.datetime):
                    none_item = none_item_data.isoformat()
                else:
                    none_item = none_item_data
                none.append(none_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if none is not UNSET:
            field_dict["none"] = none

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _none = d.pop("none", UNSET)
        none: list[bool | datetime.datetime | float | int | str] | Unset = UNSET
        if _none is not UNSET:
            none = []
            for none_item_data in _none:

                def _parse_none_item(
                    data: object,
                ) -> bool | datetime.datetime | float | int | str:
                    try:
                        if not isinstance(data, str):
                            raise TypeError()
                        none_item_type_4 = isoparse(data)

                        return none_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    return cast(bool | datetime.datetime | float | int | str, data)

                none_item = _parse_none_item(none_item_data)

                none.append(none_item)

        none = cls(
            none=none,
        )

        return none
