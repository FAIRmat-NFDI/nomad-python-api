from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.user_group_member import UserGroupMember


T = TypeVar("T", bound="UserGroupEdit")


@_attrs_define
class UserGroupEdit:
    """Model for creating or editing user groups.
    To modify members, use the 'members_info' field containing a
    full list of all members with their user_id and role.

    For backward compatibility, the deprecated 'members' field can be used instead.

    """

    description: None | str | Unset = UNSET
    """ Description of the group. """
    group_name: None | str | Unset = UNSET
    """ Displayed name of the group. """
    members: list[str] | None | Unset = UNSET
    """ User ids of the group members (includes owner). Deprecated: Use 'members_info' instead. """
    members_info: list[UserGroupMember] | None | Unset = UNSET
    """ Group members with user_id and role. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        group_name: None | str | Unset
        if isinstance(self.group_name, Unset):
            group_name = UNSET
        else:
            group_name = self.group_name

        members: list[str] | None | Unset
        if isinstance(self.members, Unset):
            members = UNSET
        elif isinstance(self.members, list):
            members = self.members

        else:
            members = self.members

        members_info: list[dict[str, Any]] | None | Unset
        if isinstance(self.members_info, Unset):
            members_info = UNSET
        elif isinstance(self.members_info, list):
            members_info = []
            for members_info_type_0_item_data in self.members_info:
                members_info_type_0_item = members_info_type_0_item_data.to_dict()
                members_info.append(members_info_type_0_item)

        else:
            members_info = self.members_info

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if description is not UNSET:
            field_dict["description"] = description
        if group_name is not UNSET:
            field_dict["group_name"] = group_name
        if members is not UNSET:
            field_dict["members"] = members
        if members_info is not UNSET:
            field_dict["members_info"] = members_info

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.user_group_member import UserGroupMember

        d = dict(src_dict)

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_group_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_name = _parse_group_name(d.pop("group_name", UNSET))

        def _parse_members(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                members_type_0 = cast(list[str], data)

                return members_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        members = _parse_members(d.pop("members", UNSET))

        def _parse_members_info(data: object) -> list[UserGroupMember] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                members_info_type_0 = []
                _members_info_type_0 = data
                for members_info_type_0_item_data in _members_info_type_0:
                    members_info_type_0_item = UserGroupMember.from_dict(
                        members_info_type_0_item_data
                    )

                    members_info_type_0.append(members_info_type_0_item)

                return members_info_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[UserGroupMember] | None | Unset, data)

        members_info = _parse_members_info(d.pop("members_info", UNSET))

        user_group_edit = cls(
            description=description,
            group_name=group_name,
            members=members,
            members_info=members_info,
        )

        user_group_edit.additional_properties = d
        return user_group_edit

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
