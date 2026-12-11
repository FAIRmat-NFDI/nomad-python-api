from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

if TYPE_CHECKING:
    from ..models.all_ import All
    from ..models.any_ import Any
    from ..models.included_entries_validate_request_query_type_6_additional_property_type_10 import (
        IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10,
    )
    from ..models.none import None_
    from ..models.range_ import Range


T = TypeVar("T", bound="IncludedEntriesValidateRequestQueryType6")


@_attrs_define
class IncludedEntriesValidateRequestQueryType6:
    additional_properties: dict[
        str,
        All
        | Any
        | bool
        | datetime.datetime
        | float
        | IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
        | int
        | list[bool | datetime.datetime | float | int | str]
        | None_
        | Range
        | str,
    ] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.all_ import All
        from ..models.any_ import Any
        from ..models.included_entries_validate_request_query_type_6_additional_property_type_10 import (
            IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10,
        )
        from ..models.none import None_
        from ..models.range_ import Range

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            if isinstance(prop, datetime.datetime):
                field_dict[prop_name] = prop.isoformat()
            elif isinstance(prop, list):
                field_dict[prop_name] = []
                for additional_property_type_5_item_data in prop:
                    additional_property_type_5_item: bool | float | int | str
                    if isinstance(
                        additional_property_type_5_item_data, datetime.datetime
                    ):
                        additional_property_type_5_item = (
                            additional_property_type_5_item_data.isoformat()
                        )
                    else:
                        additional_property_type_5_item = (
                            additional_property_type_5_item_data
                        )
                    field_dict[prop_name].append(additional_property_type_5_item)

            elif isinstance(prop, Range):
                field_dict[prop_name] = prop.to_dict()
            elif isinstance(prop, Any):
                field_dict[prop_name] = prop.to_dict()
            elif isinstance(prop, All):
                field_dict[prop_name] = prop.to_dict()
            elif isinstance(prop, None_):
                field_dict[prop_name] = prop.to_dict()
            elif isinstance(
                prop, IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
            ):
                field_dict[prop_name] = prop.to_dict()
            else:
                field_dict[prop_name] = prop

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.all_ import All
        from ..models.any_ import Any
        from ..models.included_entries_validate_request_query_type_6_additional_property_type_10 import (
            IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10,
        )
        from ..models.none import None_
        from ..models.range_ import Range

        d = dict(src_dict)
        included_entries_validate_request_query_type_6 = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():

            def _parse_additional_property(
                data: object,
            ) -> (
                All
                | Any
                | bool
                | datetime.datetime
                | float
                | IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
                | int
                | list[bool | datetime.datetime | float | int | str]
                | None_
                | Range
                | str
            ):
                try:
                    if not isinstance(data, str):
                        raise TypeError()
                    additional_property_type_4 = isoparse(data)

                    return additional_property_type_4
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, list):
                        raise TypeError()
                    additional_property_type_5 = []
                    _additional_property_type_5 = data
                    for (
                        additional_property_type_5_item_data
                    ) in _additional_property_type_5:

                        def _parse_additional_property_type_5_item(
                            data: object,
                        ) -> bool | datetime.datetime | float | int | str:
                            try:
                                if not isinstance(data, str):
                                    raise TypeError()
                                additional_property_type_5_item_type_4 = isoparse(data)

                                return additional_property_type_5_item_type_4
                            except (TypeError, ValueError, AttributeError, KeyError):
                                pass
                            return cast(
                                bool | datetime.datetime | float | int | str, data
                            )

                        additional_property_type_5_item = (
                            _parse_additional_property_type_5_item(
                                additional_property_type_5_item_data
                            )
                        )

                        additional_property_type_5.append(
                            additional_property_type_5_item
                        )

                    return additional_property_type_5
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_6 = Range.from_dict(data)

                    return additional_property_type_6
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_7 = Any.from_dict(data)

                    return additional_property_type_7
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_8 = All.from_dict(data)

                    return additional_property_type_8
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_9 = None_.from_dict(data)

                    return additional_property_type_9
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_10 = IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10.from_dict(
                        data
                    )

                    return additional_property_type_10
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                return cast(
                    All
                    | Any
                    | bool
                    | datetime.datetime
                    | float
                    | IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
                    | int
                    | list[bool | datetime.datetime | float | int | str]
                    | None_
                    | Range
                    | str,
                    data,
                )

            additional_property = _parse_additional_property(prop_dict)

            additional_properties[prop_name] = additional_property

        included_entries_validate_request_query_type_6.additional_properties = (
            additional_properties
        )
        return included_entries_validate_request_query_type_6

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(
        self, key: str
    ) -> (
        All
        | Any
        | bool
        | datetime.datetime
        | float
        | IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
        | int
        | list[bool | datetime.datetime | float | int | str]
        | None_
        | Range
        | str
    ):
        return self.additional_properties[key]

    def __setitem__(
        self,
        key: str,
        value: All
        | Any
        | bool
        | datetime.datetime
        | float
        | IncludedEntriesValidateRequestQueryType6AdditionalPropertyType10
        | int
        | list[bool | datetime.datetime | float | int | str]
        | None_
        | Range
        | str,
    ) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
