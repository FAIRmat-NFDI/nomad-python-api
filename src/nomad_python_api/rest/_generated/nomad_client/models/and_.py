from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_and_item_type_6 import AndAndItemType6
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or


T = TypeVar("T", bound="And")


@_attrs_define
class And:
    and_: list[And | AndAndItemType6 | Criteria | Empty | Nested | Not | Or] | Unset = (
        UNSET
    )
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        and_: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.and_, Unset):
            and_ = []
            for and_item_data in self.and_:
                and_item: dict[str, Any]
                if isinstance(and_item_data, And):
                    and_item = and_item_data.to_dict()
                elif isinstance(and_item_data, Or):
                    and_item = and_item_data.to_dict()
                elif isinstance(and_item_data, Not):
                    and_item = and_item_data.to_dict()
                elif isinstance(and_item_data, Nested):
                    and_item = and_item_data.to_dict()
                elif isinstance(and_item_data, Criteria):
                    and_item = and_item_data.to_dict()
                elif isinstance(and_item_data, Empty):
                    and_item = and_item_data.to_dict()
                else:
                    and_item = and_item_data.to_dict()

                and_.append(and_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if and_ is not UNSET:
            field_dict["and"] = and_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_and_item_type_6 import AndAndItemType6
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        d = dict(src_dict)
        _and_ = d.pop("and", UNSET)
        and_: (
            list[And | AndAndItemType6 | Criteria | Empty | Nested | Not | Or] | Unset
        ) = UNSET
        if _and_ is not UNSET:
            and_ = []
            for and_item_data in _and_:

                def _parse_and_item(
                    data: object,
                ) -> And | AndAndItemType6 | Criteria | Empty | Nested | Not | Or:
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_0 = And.from_dict(data)

                        return and_item_type_0
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_1 = Or.from_dict(data)

                        return and_item_type_1
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_2 = Not.from_dict(data)

                        return and_item_type_2
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_3 = Nested.from_dict(data)

                        return and_item_type_3
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_4 = Criteria.from_dict(data)

                        return and_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        and_item_type_5 = Empty.from_dict(data)

                        return and_item_type_5
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    if not isinstance(data, dict):
                        raise TypeError()
                    and_item_type_6 = AndAndItemType6.from_dict(data)

                    return and_item_type_6

                and_item = _parse_and_item(and_item_data)

                and_.append(and_item)

        and_ = cls(
            and_=and_,
        )

        and_.additional_properties = d
        return and_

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
