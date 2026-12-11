from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.user_group_member import UserGroupMember


T = TypeVar("T", bound="UserGroup")


@_attrs_define
class UserGroup:
    group_id: str
    """ Unique id of the group. """
    owner: str
    """ User id of the group owner. Mirrored from 'members_info'. """
    description: None | str | Unset = UNSET
    """ Description of the group. """
    group_name: str | Unset = "Default Group Name"
    """ Displayed name of the group. """
    members: list[str] | Unset = UNSET
    """ User ids of the group members (includes owner). Mirrored from 'members_info'. """
    members_info: list[UserGroupMember] | Unset = UNSET
    """ Group members with user ids and roles. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        group_id = self.group_id

        owner = self.owner

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        group_name = self.group_name

        members: list[str] | Unset = UNSET
        if not isinstance(self.members, Unset):
            members = self.members

        members_info: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.members_info, Unset):
            members_info = []
            for members_info_item_data in self.members_info:
                members_info_item = members_info_item_data.to_dict()
                members_info.append(members_info_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "group_id": group_id,
                "owner": owner,
            }
        )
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
        group_id = d.pop("group_id")

        owner = d.pop("owner")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        group_name = d.pop("group_name", UNSET)

        members = cast(list[str], d.pop("members", UNSET))

        _members_info = d.pop("members_info", UNSET)
        members_info: list[UserGroupMember] | Unset = UNSET
        if _members_info is not UNSET:
            members_info = []
            for members_info_item_data in _members_info:
                members_info_item = UserGroupMember.from_dict(members_info_item_data)

                members_info.append(members_info_item)

        user_group = cls(
            group_id=group_id,
            owner=owner,
            description=description,
            group_name=group_name,
            members=members,
            members_info=members_info,
        )

        user_group.additional_properties = d
        return user_group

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
