from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

if TYPE_CHECKING:
    from ..models.all_ import All
    from ..models.any_ import Any
    from ..models.criteria_value_type_10 import CriteriaValueType10
    from ..models.none import None_
    from ..models.range_ import Range


T = TypeVar("T", bound="Criteria")


@_attrs_define
class Criteria:
    name: str
    value: (
        All
        | Any
        | bool
        | CriteriaValueType10
        | datetime.datetime
        | float
        | int
        | list[bool | datetime.datetime | float | int | str]
        | None_
        | Range
        | str
    )

    def to_dict(self) -> dict[str, Any]:
        from ..models.all_ import All
        from ..models.any_ import Any
        from ..models.criteria_value_type_10 import CriteriaValueType10
        from ..models.none import None_
        from ..models.range_ import Range

        name = self.name

        value: (
            bool | dict[str, Any] | float | int | list[bool | float | int | str] | str
        )
        if isinstance(self.value, datetime.datetime):
            value = self.value.isoformat()
        elif isinstance(self.value, list):
            value = []
            for value_type_5_item_data in self.value:
                value_type_5_item: bool | float | int | str
                if isinstance(value_type_5_item_data, datetime.datetime):
                    value_type_5_item = value_type_5_item_data.isoformat()
                else:
                    value_type_5_item = value_type_5_item_data
                value.append(value_type_5_item)

        elif isinstance(self.value, Range):
            value = self.value.to_dict()
        elif isinstance(self.value, Any):
            value = self.value.to_dict()
        elif isinstance(self.value, All):
            value = self.value.to_dict()
        elif isinstance(self.value, None_):
            value = self.value.to_dict()
        elif isinstance(self.value, CriteriaValueType10):
            value = self.value.to_dict()
        else:
            value = self.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "name": name,
                "value": value,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.all_ import All
        from ..models.any_ import Any
        from ..models.criteria_value_type_10 import CriteriaValueType10
        from ..models.none import None_
        from ..models.range_ import Range

        d = dict(src_dict)
        name = d.pop("name")

        def _parse_value(
            data: object,
        ) -> (
            All
            | Any
            | bool
            | CriteriaValueType10
            | datetime.datetime
            | float
            | int
            | list[bool | datetime.datetime | float | int | str]
            | None_
            | Range
            | str
        ):
            try:
                if not isinstance(data, str):
                    raise TypeError()
                value_type_4 = isoparse(data)

                return value_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, list):
                    raise TypeError()
                value_type_5 = []
                _value_type_5 = data
                for value_type_5_item_data in _value_type_5:

                    def _parse_value_type_5_item(
                        data: object,
                    ) -> bool | datetime.datetime | float | int | str:
                        try:
                            if not isinstance(data, str):
                                raise TypeError()
                            value_type_5_item_type_4 = isoparse(data)

                            return value_type_5_item_type_4
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        return cast(bool | datetime.datetime | float | int | str, data)

                    value_type_5_item = _parse_value_type_5_item(value_type_5_item_data)

                    value_type_5.append(value_type_5_item)

                return value_type_5
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                value_type_6 = Range.from_dict(data)

                return value_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                value_type_7 = Any.from_dict(data)

                return value_type_7
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                value_type_8 = All.from_dict(data)

                return value_type_8
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                value_type_9 = None_.from_dict(data)

                return value_type_9
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                value_type_10 = CriteriaValueType10.from_dict(data)

                return value_type_10
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                All
                | Any
                | bool
                | CriteriaValueType10
                | datetime.datetime
                | float
                | int
                | list[bool | datetime.datetime | float | int | str]
                | None_
                | Range
                | str,
                data,
            )

        value = _parse_value(d.pop("value"))

        criteria = cls(
            name=name,
            value=value,
        )

        return criteria
