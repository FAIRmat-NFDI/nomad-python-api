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
    from ..models.not_not_type_6 import NotNotType6
    from ..models.or_ import Or


T = TypeVar("T", bound="Not")


@_attrs_define
class Not:
    not_: And | Criteria | Empty | Nested | Not | NotNotType6 | Or | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.or_ import Or

        not_: dict[str, Any] | Unset
        if isinstance(self.not_, Unset):
            not_ = UNSET
        elif isinstance(self.not_, And):
            not_ = self.not_.to_dict()
        elif isinstance(self.not_, Or):
            not_ = self.not_.to_dict()
        elif isinstance(self.not_, Not):
            not_ = self.not_.to_dict()
        elif isinstance(self.not_, Nested):
            not_ = self.not_.to_dict()
        elif isinstance(self.not_, Criteria):
            not_ = self.not_.to_dict()
        elif isinstance(self.not_, Empty):
            not_ = self.not_.to_dict()
        else:
            not_ = self.not_.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if not_ is not UNSET:
            field_dict["not"] = not_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.nested import Nested
        from ..models.not_not_type_6 import NotNotType6
        from ..models.or_ import Or

        d = dict(src_dict)

        def _parse_not_(
            data: object,
        ) -> And | Criteria | Empty | Nested | Not | NotNotType6 | Or | Unset:
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_0 = And.from_dict(data)

                return not_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_1 = Or.from_dict(data)

                return not_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_2 = Not.from_dict(data)

                return not_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_3 = Nested.from_dict(data)

                return not_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_4 = Criteria.from_dict(data)

                return not_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                not_type_5 = Empty.from_dict(data)

                return not_type_5
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            not_type_6 = NotNotType6.from_dict(data)

            return not_type_6

        not_ = _parse_not_(d.pop("not", UNSET))

        not_ = cls(
            not_=not_,
        )

        not_.additional_properties = d
        return not_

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
