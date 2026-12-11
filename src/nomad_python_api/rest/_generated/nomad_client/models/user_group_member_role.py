from typing import Literal, cast

UserGroupMemberRole = Literal["maintainer", "member", "owner"]

USER_GROUP_MEMBER_ROLE_VALUES: set[UserGroupMemberRole] = {
    "maintainer",
    "member",
    "owner",
}


def check_user_group_member_role(value: str) -> UserGroupMemberRole:
    if value in USER_GROUP_MEMBER_ROLE_VALUES:
        return cast(UserGroupMemberRole, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {USER_GROUP_MEMBER_ROLE_VALUES!r}"
    )
