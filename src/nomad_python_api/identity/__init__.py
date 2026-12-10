"""Credentials, the signed-in account, and the deployment's directory (users, groups, PATs).

Credentials load eagerly; directory records inherit NOMAD's models and load on first use.
"""

from typing import TYPE_CHECKING, Any

from .._core.http import OperationInfo
from .browser import BrowserCredential
from .credentials import AnonymousCredential, BearerTokenCredential, PasswordCredential

if TYPE_CHECKING:
    from .directory import (
        Account, Group, GroupList, GroupMember, GroupOperations, GroupPage, GroupPagination, GroupRole,
        PatCreateOptions, PatFilters, PatIssuedResult, PatList, PatMetadata, PatOperations, PatPage,
        PatPagination, User, UserInviteOptions, UserOperations,
    )

_DIRECTORY = {
    "Account", "Group", "GroupList", "GroupMember", "GroupOperations", "GroupPage", "GroupPagination", "GroupRole",
    "PatCreateOptions", "PatFilters", "PatIssuedResult", "PatList", "PatMetadata", "PatOperations", "PatPage",
    "PatPagination", "User", "UserInviteOptions", "UserOperations",
}


def __getattr__(name: str) -> Any:                  # PEP 562: NOMAD's models load on first use
    if name in _DIRECTORY:
        from . import directory
        return getattr(directory, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Account", "AnonymousCredential", "BearerTokenCredential", "BrowserCredential", "Group", "GroupList", "GroupMember",
    "GroupOperations", "GroupPage", "GroupPagination", "GroupRole", "OperationInfo", "PasswordCredential",
    "PatCreateOptions", "PatFilters", "PatIssuedResult", "PatList", "PatMetadata", "PatOperations",
    "PatPage", "PatPagination", "User", "UserInviteOptions", "UserOperations",
]
