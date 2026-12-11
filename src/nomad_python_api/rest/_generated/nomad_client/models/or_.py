from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_or_item_type_6 import OrOrItemType6


T = TypeVar("T", bound="Or")


@_attrs_define
class Or:
    or_: list[And | Criteria | Empty | Nested | Not | Or | OrOrItemType6] | Unset = (
        UNSET
    )
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not

        or_: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.or_, Unset):
            or_ = []
            for or_item_data in self.or_:
                or_item: dict[str, Any]
                if isinstance(or_item_data, And):
                    or_item = or_item_data.to_dict()
                elif isinstance(or_item_data, Or):
                    or_item = or_item_data.to_dict()
                elif isinstance(or_item_data, Not):
                    or_item = or_item_data.to_dict()
                elif isinstance(or_item_data, Nested):
                    or_item = or_item_data.to_dict()
                elif isinstance(or_item_data, Criteria):
                    or_item = or_item_data.to_dict()
                elif isinstance(or_item_data, Empty):
                    or_item = or_item_data.to_dict()
                else:
                    or_item = or_item_data.to_dict()

                or_.append(or_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if or_ is not UNSET:
            field_dict["or"] = or_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_or_item_type_6 import OrOrItemType6

        d = dict(src_dict)
        _or_ = d.pop("or", UNSET)
        or_: (
            list[And | Criteria | Empty | Nested | Not | Or | OrOrItemType6] | Unset
        ) = UNSET
        if _or_ is not UNSET:
            or_ = []
            for or_item_data in _or_:

                def _parse_or_item(
                    data: object,
                ) -> And | Criteria | Empty | Nested | Not | Or | OrOrItemType6:
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_0 = And.from_dict(data)

                        return or_item_type_0
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_1 = Or.from_dict(data)

                        return or_item_type_1
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_2 = Not.from_dict(data)

                        return or_item_type_2
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_3 = Nested.from_dict(data)

                        return or_item_type_3
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_4 = Criteria.from_dict(data)

                        return or_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        or_item_type_5 = Empty.from_dict(data)

                        return or_item_type_5
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    if not isinstance(data, dict):
                        raise TypeError()
                    or_item_type_6 = OrOrItemType6.from_dict(data)

                    return or_item_type_6

                or_item = _parse_or_item(or_item_data)

                or_.append(or_item)

        or_ = cls(
            or_=or_,
        )

        or_.additional_properties = d
        return or_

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
