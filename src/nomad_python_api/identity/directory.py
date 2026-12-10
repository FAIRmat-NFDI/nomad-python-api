"""The deployment's directory: users (``/users``), groups (``/groups``), and PATs (``/auth/pats``).

Records are NOMAD's own models, inherited (``record()``), with NOMAD's field names. The SDK adds
exact user selectors, role-checked membership edits, lazy paged listings, PAT secret handling,
and binding to the client that read them.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from functools import partial
from itertools import islice
from typing import TYPE_CHECKING, Any, Literal
from weakref import ref

import httpx
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, SecretStr, StrictStr, ValidationError, field_validator

from .._core.http import Operation, OperationInfo, RequestPipeline
from .._core.values import POSITIONS, iter_pages, json_extension, query_extension, with_cursor
from .._scopes import Scope
from ..exceptions import (
    AmbiguousUserError,
    AuthorizationError,
    ClientAuthenticationError,
    GroupNotFoundError,
    HttpResponseError,
    IdentityWriteOutcomeUnknownError,
    InvalidResponseError,
    PatNotFoundError,
    PatRequestError,
    PatWriteOutcomeUnknownError,
    UserNotFoundError,
)
from ..rest import call, nomad_model, operation, parsed, record
from .credentials import BearerTokenCredential, _is_pat_id, _is_token, _require_endpoint, _validate_pat_id

if TYPE_CHECKING:
    from ..ownership import BoundOwnershipTransferOperations, OwnershipTransferOperations

_GROUPS = "nomad.app.v1.models.groups"
_AUTH = "nomad.app.v1.routers.auth"
_PERSONAL = {"user_id", "username", "name", "first_name", "last_name", "email",
             "affiliation", "affiliation_address", "repo_user_id"}


# ═══ records ══════════════════════════════════════════════════════════════════
class Pagination(record("nomad.app.v1.models.pagination:PaginationResponse",       # type: ignore[misc]
                        hidden={"page_url", "next_page_url", "prev_page_url", "first_page_url"})):
    """Pagination metadata of a NOMAD listing (NOMAD's ``PaginationResponse``)."""

    total: int = Field(ge=0, strict=True)


class User(record("nomad.app.v1.routers.users:User", hidden=_PERSONAL)):     # type: ignore[misc]
    """A NOMAD profile. Availability of optional fields depends on the operation."""

    _endpoint: str | None = PrivateAttr(default=None)
    user_id: StrictStr = Field(min_length=1)          # NOMAD: optional; every directory reply has it


class UserInviteOptions(nomad_model("nomad.app.v1.routers.users:User")):    # type: ignore[misc]
    """Account details used by NOMAD's invitation provider (NOMAD's ``User``; unknown fields refused)."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)
    email: StrictStr = Field(min_length=1, repr=False)

    def __repr_args__(self) -> Any:
        return [(k, v) for k, v in super().__repr_args__() if k not in _PERSONAL]


@dataclass(frozen=True)
class Account:
    """Identity of the user authenticated by NOMAD."""

    user_id: str = field(repr=False)
    username: str | None = field(default=None, repr=False)
    name: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    first_name: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    last_name: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    email: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    affiliation: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    affiliation_address: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    created: datetime | None = field(default=None, kw_only=True, repr=False, compare=False)
    repo_user_id: str | None = field(default=None, kw_only=True, repr=False, compare=False)
    is_admin: bool | None = field(default=None, kw_only=True, repr=False, compare=False)
    is_oasis_admin: bool | None = field(default=None, kw_only=True, repr=False, compare=False)

    @classmethod
    def _from_user(cls, user: User, pats: PatOperations) -> Account:
        account = cls(**{k: v for k, v in user.model_dump().items() if k in cls.__dataclass_fields__})
        object.__setattr__(account, "_pats_ref", ref(pats))
        object.__setattr__(account, "_endpoint", user._endpoint)
        return account

    def as_user(self) -> User:
        """Return the same profile as a local, serializable User model."""
        user = User.model_validate(asdict(self))
        user._endpoint = getattr(self, "_endpoint", None)
        return user

    def get_all_pats(self, **options: Any) -> PatList:
        """List this client's PATs using the originating client's credentials."""
        reference = getattr(self, "_pats_ref", None)
        pats = reference() if reference is not None else None
        if pats is None:
            raise RuntimeError("This account is detached. Call identity.me() on an open client.")
        return pats.list(**options)

    def __getstate__(self) -> dict[str, object]:
        return asdict(self)


class GroupRole(str, Enum):
    """A user's role in a NOMAD group (the values of NOMAD's ``UserGroupMemberRole``)."""

    OWNER = "owner"
    MAINTAINER = "maintainer"
    MEMBER = "member"


class GroupMember(record(f"{_GROUPS}:UserGroupMember", hidden={"user_id"})):      # type: ignore[misc]
    """A role-bearing user reference in a group (NOMAD's ``UserGroupMember``)."""

    role: GroupRole = GroupRole.MEMBER


class Group(record(f"{_GROUPS}:UserGroup", hidden={"owner", "members"})):          # type: ignore[misc]
    """A NOMAD user group and its available membership information (NOMAD's ``UserGroup``).

    ``owner`` is the owner's user ID, ``members`` the member IDs, and ``members_info``
    the role-bearing membership.
    """

    _endpoint: str | None = PrivateAttr(default=None)
    _ownership_transfers: BoundOwnershipTransferOperations | None = PrivateAttr(default=None)
    members: tuple[str, ...] = ()
    members_info: tuple[GroupMember, ...] = ()

    @property
    def ownership_resource_type(self) -> str:
        """Return the REST resource type used for ownership transfer."""
        return "group"

    @property
    def ownership_resource_id(self) -> str:
        """Return this group's transferable resource identifier."""
        return self.group_id  # type: ignore[no-any-return]

    @property
    def ownership_transfers(self) -> BoundOwnershipTransferOperations:
        """Return transfer operations bound to this group and client."""
        if self._ownership_transfers is None:
            raise RuntimeError("The group is not bound to a NOMAD client.")
        return self._ownership_transfers


class GroupPagination(Pagination):
    """Pagination metadata for a group listing."""


class GroupPage(record(f"{_GROUPS}:UserGroupResponse")):                           # type: ignore[misc]
    """A group listing page and its optional pagination metadata (NOMAD's ``UserGroupResponse``)."""

    data: tuple[Group, ...] = ()
    pagination: GroupPagination | None = None

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination is not None else None


_MANAGEMENT_SCOPES = {Scope.TOKENS_CREATE, Scope.TOKENS_READ, Scope.TOKENS_DELETE}


class PatCreateOptions(BaseModel):
    """Options for a new personal access token."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    name: StrictStr = Field(min_length=1)
    scopes: tuple[StrictStr, ...]
    description: StrictStr | None = None
    expires_in_days: int | None = Field(default=30, ge=0, strict=True)

    @field_validator("scopes")
    @classmethod
    def _check_scopes(cls, scopes: tuple[str, ...]) -> tuple[str, ...]:
        if not scopes or any(not scope or "*" in scope or any(char.isspace() for char in scope)
                             or scope in _MANAGEMENT_SCOPES for scope in scopes):
            raise ValueError("Use explicit, nonempty PAT scopes without management permissions.")
        return tuple(dict.fromkeys(scopes))


class PatMetadata(record(f"{_AUTH}:PATResponse")):                                 # type: ignore[misc]
    """Personal access token metadata returned by NOMAD (NOMAD's ``PATResponse``)."""

    _endpoint: str | None = PrivateAttr(default=None)
    scopes: tuple[str, ...]


class PatIssuedResult(record(f"{_AUTH}:PATCreationResponse")):                     # type: ignore[misc]
    """New PAT metadata and its one-time secret (NOMAD's ``PATCreationResponse``)."""

    pat: PatMetadata
    raw_token: SecretStr = Field(min_length=1, repr=False, exclude=True)

    def __reduce_ex__(self, protocol: Any) -> Any:
        raise TypeError("PAT issuance results contain a one-time secret and cannot be pickled.")


class PatFilters(record("nomad.auth.pat.application:PATQuery")):                   # type: ignore[misc]
    """Filters echoed by NOMAD for a page of PAT metadata (NOMAD's ``PATQuery``)."""


class PatPagination(Pagination):
    """Pagination metadata returned by NOMAD for PATs."""


class PatPage(record(f"{_AUTH}:PATQueryResponse")):                                # type: ignore[misc]
    """A page of PAT metadata and the associated filters and pagination (NOMAD's ``PATQueryResponse``)."""

    data: tuple[PatMetadata, ...] = ()
    query: PatFilters
    pagination: PatPagination

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value  # type: ignore[no-any-return]


# ═══ lazy listings ════════════════════════════════════════════════════════════
class _Paging(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    page_size: int | None = Field(default=None, ge=0, strict=True)
    order: Literal["asc", "desc"] | None = None
    page_after_value: StrictStr | None = Field(default=None, min_length=1)
    page: int | None = Field(default=None, ge=1, strict=True)
    page_offset: int | None = Field(default=None, ge=0, strict=True)


class _GroupFilters(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    group_id: StrictStr | list[StrictStr] | None = None
    user_id: StrictStr | None = None
    search_terms: StrictStr | None = None


class _GroupListOptions(_GroupFilters, _Paging):
    order_by: StrictStr | None = None


class _PatFilters(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    search: str | None = None
    revoked: bool | None = Field(default=None, strict=True)
    state: Literal["active", "inactive"] | None = None
    created_after: datetime | None = None
    created_before: datetime | None = None
    last_used_after: datetime | None = None
    last_used_before: datetime | None = None
    expires_after: datetime | None = None
    expires_before: datetime | None = None


class _PatListOptions(_PatFilters, _Paging):
    order_by: Literal["created_asc", "created_desc", "expires_asc", "expires_desc",
                      "last_used_asc", "last_used_desc", "name_asc", "name_desc"] | None = None


class _Listing:
    """Reusable lazy iterable; a new iteration starts a new listing."""

    _options: type[BaseModel]
    _filters: type[BaseModel]
    _resource: str
    _operation: str

    def __init__(self, fetch: Callable[[httpx.QueryParams], Any], options: Mapping[str, object], *,
                 limit: int | None = None, extra_query: Mapping[str, object] | None = None) -> None:
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("limit must be a nonnegative integer.")
        try:
            params = self._options.model_validate(dict(options)).model_dump(mode="json", exclude_none=True)
        except ValidationError:
            raise ValueError(f"Invalid {self._resource} listing options.") from None
        if sum(key in params for key in POSITIONS) > 1:
            raise ValueError(f"Choose one {self._resource} pagination position.")
        self._fetch, self._params, self._limit = fetch, self._check(params), limit
        self._extra = query_extension(extra_query, set(self._options.model_fields) | {"limit"})

    def _check(self, params: dict[str, Any]) -> dict[str, Any]:
        return params

    def filter(self, **filters: object) -> Any:
        """Return another lazy listing with additional server-side filters, without a request."""
        try:
            updates = self._filters.model_validate(filters).model_dump(mode="json", exclude_unset=True)
        except ValidationError:
            raise ValueError(f"Invalid {self._resource} filters.") from None
        if any(key in self._params and self._params[key] != value for key, value in updates.items()):
            raise ValueError(f"A {self._resource} filter already has a different value.")
        return type(self)(self._fetch, self._params | updates, limit=self._limit, extra_query=self._extra)

    def __iter__(self) -> Iterator[Any]:
        items = (item for page in iter_pages(self._fetch, self._params, self._extra, operation=self._operation)
                 for item in page.data)
        return items if self._limit is None else islice(items, self._limit)

    def by_page(self, continuation_token: str | None = None) -> Iterator[Any]:
        """Yield whole pages, optionally resuming from a previous page's opaque cursor."""
        if self._limit is not None:
            raise ValueError("Use limit for item iteration or by_page for whole pages.")
        params = with_cursor(self._params, continuation_token, resource=self._resource)
        return iter_pages(self._fetch, params, self._extra, operation=self._operation)


class GroupList(_Listing):
    """Reusable lazy iterable of groups, with optional explicit page access."""

    _options, _filters, _resource, _operation = _GroupListOptions, _GroupFilters, "group", "identity.groups.list"

    def _check(self, params: dict[str, Any]) -> dict[str, Any]:
        ids = params.get("group_id")
        if ids is not None:
            params["group_id"] = [directory_id(v) for v in ids] if isinstance(ids, list) else directory_id(ids)
        if "user_id" in params:
            directory_id(params["user_id"])
        return params

    if TYPE_CHECKING:
        def __iter__(self) -> Iterator[Group]: ...
        def by_page(self, continuation_token: str | None = None) -> Iterator[GroupPage]: ...
        def filter(self, **filters: object) -> GroupList: ...


class PatList(_Listing):
    """Reusable lazy iterable of PATs. A new iteration starts a new listing."""

    _options, _filters, _resource, _operation = _PatListOptions, _PatFilters, "PAT", "identity.pats.list"

    if TYPE_CHECKING:
        def __iter__(self) -> Iterator[PatMetadata]: ...
        def by_page(self, continuation_token: str | None = None) -> Iterator[PatPage]: ...
        def filter(self, **filters: object) -> PatList: ...


# ═══ lookups that keep selectors out of logs ══════════════════════════════════
_ID = re.compile(r"[A-Za-z0-9_-]+")
_LOOKUP_URL: ContextVar[tuple[httpx.URL, str] | None] = ContextVar("nomad_directory_url", default=None)


class _DirectoryQueryLogFilter(logging.Filter):
    """Remove directory selectors (emails, usernames) from HTTPX's own request summary."""

    def filter(self, record: logging.LogRecord) -> bool:
        lookup, args = _LOOKUP_URL.get(), record.args
        if lookup is not None and isinstance(args, tuple) and len(args) >= 2:
            endpoint, display = lookup
            if isinstance(args[1], httpx.URL) and args[1].copy_with(query=None) == endpoint:
                record.args = (args[0], display, *args[2:])
        return True


_LOOKUP_LOG_FILTER = _DirectoryQueryLogFilter()


def _lookup(pipeline: RequestPipeline, op: Operation, query: httpx.QueryParams | None = None, *,
            user_id: str | None = None) -> object:
    logging.getLogger("httpx").addFilter(_LOOKUP_LOG_FILTER)
    display = pipeline.endpoint + op.path
    path = {"user_id": user_id} if user_id is not None else None
    reset = _LOOKUP_URL.set((httpx.URL(display.format(**path) if path is not None else display), display))
    try:
        return pipeline.send(op, query=query, path_parameters=path)
    finally:
        _LOOKUP_URL.reset(reset)


def directory_id(value: object) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value) or value.startswith("nomad_pat_"):
        raise ValueError("Supply a valid NOMAD user or group ID.")
    return value


def _write(pipeline: RequestPipeline, op: Operation, model: Any, *, path: Mapping[str, str] | None = None,
           body: dict[str, object] | None = None, errors: Mapping[int, Any] | None = None) -> Any:
    data = call(pipeline, op, path=path, json_body=body, errors=errors, unknown=IdentityWriteOutcomeUnknownError)
    return None if model is None else parsed(model, data, op, unknown=IdentityWriteOutcomeUnknownError)


# ═══ users ════════════════════════════════════════════════════════════════════
_ME = operation("users.read_users_me", "identity.me", "Get the authenticated NOMAD account.")
_SEARCH = operation("users.get_users", "identity.users.search", "Find NOMAD users by a directory selector.")
_GET_USER = operation("users.get_user", "identity.users.get", "Look up a NOMAD user.")
_EXACT = operation("users.get_users", "identity.users.get", "Look up a NOMAD user.")
_INVITE = operation("users.invite_user", "identity.users.invite", "Invite a user to the deployment.")
_SELECTORS = {"user_id", "email", "username"}


class _UserResults(record("nomad.app.v1.routers.users:Users")):                    # type: ignore[misc]
    data: tuple[User, ...]


def _exact_selector(values: Mapping[str, object]) -> tuple[str, str]:
    if not isinstance(values, Mapping) or len(values) != 1 or values.keys() - _SELECTORS:
        raise ValueError("Supply exactly one user_id, username, or email selector.")
    name, value = next(iter(values.items()))
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("The user selector must be a nonempty string.")
    if name == "user_id" and directory_id(value) in {"me", "invite"}:
        raise ValueError("Supply a user ID rather than a reserved route name.")
    return name, value


class UserOperations:
    """Find and invite users on the client's deployment."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        """Return the name and required scopes of a user operation."""
        if name in {"get", "get_by_id", "get_by_email", "get_by_username", "get_many"}:
            return _GET_USER.info
        return {"search": _SEARCH, "invite": _INVITE}[name].info

    def get(self, *, user_id: str | None = None, username: str | None = None, email: str | None = None) -> User:
        """Resolve one exact user selector."""
        return self._get(*_exact_selector({k: v for k, v in (("user_id", user_id), ("username", username),
                                                              ("email", email)) if v is not None}))

    def get_by_id(self, user_id: str) -> User:
        return self.get(user_id=user_id)

    def get_by_username(self, username: str) -> User:
        return self.get(username=username)

    def get_by_email(self, email: str) -> User:
        return self.get(email=email)

    def get_many(self, selectors: Sequence[Mapping[str, str]]) -> list[User]:
        """Resolve exact selectors in order, reusing each distinct lookup within the call."""
        if not isinstance(selectors, Sequence) or isinstance(selectors, (str, bytes)):
            raise ValueError("Supply a sequence of exact user selectors.")
        exact = [_exact_selector(selector) for selector in selectors]
        resolved = {selector: self._get(*selector) for selector in dict.fromkeys(exact)}
        return [resolved[selector] for selector in exact]

    def search(self, *, prefix: str, extra_query: Mapping[str, object] | None = None) -> list[User]:
        """Find candidates by a nonempty prefix."""
        if not isinstance(prefix, str) or not prefix.strip() or not prefix.isprintable():
            raise ValueError("Supply a nonempty user search prefix.")
        query = httpx.QueryParams({"prefix": prefix}).merge(query_extension(extra_query, _SELECTORS | {"prefix"}))
        return self._find(_SEARCH, query)

    def invite(self, options: UserInviteOptions | Mapping[str, object], *,
               extra_json: Mapping[str, object] | None = None) -> User:
        """Send one invitation through the deployment's user provider."""
        if not isinstance(options, UserInviteOptions):
            if not isinstance(options, Mapping):
                raise ValueError("Supply invitation options as an object or mapping.")
            try:
                options = UserInviteOptions.model_validate(dict(options))
            except ValidationError:
                raise ValueError("Invalid invitation options. A nonempty email is required.") from None
        if not options.email.strip() or not options.email.isprintable():
            raise ValueError("A nonempty email is required.")
        body = options.model_dump(mode="json", exclude_unset=True)
        body.update(json_extension(extra_json, set(User.model_fields) | {"options", "password", "roles"}))
        return self._bind(_write(self._pipeline, _INVITE, User, body=body))

    def _get(self, name: str, value: str) -> User:
        if name != "user_id":
            matches = self._find(_EXACT, httpx.QueryParams({name: value}))
            if not matches:
                raise UserNotFoundError("No user matched the exact selector.")
            if len(matches) > 1:
                raise AmbiguousUserError("The exact selector matched multiple users.")
            return matches[0]
        try:
            data = _lookup(self._pipeline, _GET_USER, user_id=value)
        except HttpResponseError as error:
            if error.status_code == 404:
                raise UserNotFoundError("No user matched the exact selector.") from None
            raise
        if data is None:
            raise UserNotFoundError("No user matched the exact selector.")
        try:
            user = User.model_validate(data)
        except ValidationError:
            user = None
        if user is None or user.user_id != value:
            raise InvalidResponseError("identity.users.get returned an invalid user response.")
        return self._bind(user)

    def _get_me(self) -> User:
        try:
            return self._bind(User.model_validate(self._pipeline.send(_ME)))
        except ValidationError:
            raise InvalidResponseError("identity.me returned an invalid account response.") from None

    def _find(self, op: Operation, query: httpx.QueryParams) -> list[User]:
        try:
            return [self._bind(user) for user in _UserResults.model_validate(_lookup(self._pipeline, op, query)).data]
        except ValidationError:
            raise InvalidResponseError(f"{op.info.name} returned an invalid user list.") from None

    def _bind(self, user: User) -> User:
        user._endpoint = self._pipeline.endpoint
        return user


# ═══ groups ═══════════════════════════════════════════════════════════════════
_GROUP_OPS = {name: operation(f"groups.{key}", f"identity.groups.{name}", text) for name, key, text in (
    ("list", "get_user_groups", "List groups."),
    ("get", "get_user_group", "Get a group."),
    ("create", "create_user_group", "Create a group."),
    ("update", "update_user_group", "Update group metadata or legacy membership."),
    ("replace_members", "update_user_group", "Replace group membership."),
    ("delete", "delete_user_group", "Delete a group."),
)}
_BODY_FIELDS = {"group_id", "group_name", "description", "owner", "owner_id", "member_ids",
                "members", "members_info", "name", "legacy_member_ids"}
_UserRef = User | Account | str | Mapping[str, str]
_MemberRef = _UserRef | GroupMember


class GroupOperations:
    """List and manage user groups on the client's deployment."""

    def __init__(self, pipeline: RequestPipeline, users: UserOperations,
                 ownership_transfers: OwnershipTransferOperations) -> None:
        self._pipeline = pipeline
        self._users = users
        self._ownership_transfers = ownership_transfers

    def get_operation_info(self, name: str) -> OperationInfo:
        return _GROUP_OPS[name].info

    def list(self, *, limit: int | None = None, extra_query: Mapping[str, object] | None = None,
             **filters: object) -> GroupList:
        """Return a lazy group listing."""
        if self._pipeline.is_closed:
            raise RuntimeError("The NOMAD client is closed.")
        return GroupList(self._page, filters, limit=limit, extra_query=extra_query)

    def get(self, target: Group | str) -> Group:
        """Get a group by its metadata ID."""
        op = _GROUP_OPS["get"]
        data = call(self._pipeline, op, path={"group_id": self._group_id(target)}, errors={404: GroupNotFoundError})
        return self._bind(parsed(Group, data, op))

    def create(self, *, name: str | None = None, description: str | None = None,
               members: Sequence[_MemberRef] | None = None, legacy_member_ids: Sequence[str] | None = None,
               extra_json: Mapping[str, object] | None = None) -> Group:
        """Create a group owned by the signed-in user."""
        self._pipeline.check_operation(_GROUP_OPS["create"])
        body = self._edit_fields(name, description, legacy_member_ids, extra_json)
        if legacy_member_ids is not None and members is not None:
            raise ValueError("Choose role-bearing membership or legacy_member_ids.")
        if members is not None:
            records = self._members(None, members)
            if records:
                body["members_info"] = records
        return self._write("create", None, body)  # type: ignore[no-any-return]

    def update(self, target: Group | str, *, name: str | None = None, description: str | None = None,
               legacy_member_ids: Sequence[str] | None = None,
               extra_json: Mapping[str, object] | None = None) -> Group:
        """Update group metadata or submit an explicit legacy member list."""
        body = self._edit_fields(name, description, legacy_member_ids, extra_json)
        return self._write("update", target, body)  # type: ignore[no-any-return]

    def replace_members(self, target: Group | str, *, members: Sequence[_MemberRef], owner: _UserRef | None = None,
                        extra_json: Mapping[str, object] | None = None) -> Group:
        """Replace the role-bearing membership list, preserving the current owner."""
        self._pipeline.check_operation(_GROUP_OPS["replace_members"])
        group_id = self._group_id(target)
        body = json_extension(extra_json, _BODY_FIELDS)
        existing_owner = target.owner if isinstance(target, Group) else None
        owner = existing_owner if owner is None else owner
        if owner is None:
            raise ValueError("Supply the current group owner when passing a group ID.")
        body["members_info"] = self._members(owner, members, expected_owner=existing_owner)
        return self._write("replace_members", group_id, body)  # type: ignore[no-any-return]

    def delete(self, target: Group | str) -> None:
        """Delete a group."""
        self._write("delete", target, None)

    def _group_id(self, target: object) -> str:
        if isinstance(target, Group):
            self._check_endpoint(target._endpoint)
            target = target.group_id
        return directory_id(target)

    def _write(self, name: str, target: Group | str | None, body: dict[str, object] | None) -> Group | None:
        op = _GROUP_OPS[name]
        path = None if name == "create" else {"group_id": self._group_id(target)}
        group = _write(self._pipeline, op, None if name == "delete" else Group, path=path, body=body,
                       errors={404: GroupNotFoundError} if path else None)
        return None if group is None else self._bind(group)

    def _page(self, query: httpx.QueryParams) -> GroupPage:
        op = _GROUP_OPS["list"]
        page = parsed(GroupPage, call(self._pipeline, op, query=query), op)
        for group in page.data:
            self._bind(group)
        return page  # type: ignore[no-any-return]

    def _bind(self, group: Group) -> Group:
        self._ownership_transfers.bind_resource(group)
        return group

    @staticmethod
    def _edit_fields(name: str | None, description: str | None, legacy_ids: Sequence[str] | None,
                     extra_json: Mapping[str, object] | None) -> dict[str, object]:
        body = json_extension(extra_json, _BODY_FIELDS)
        if name is not None:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Group name must be a nonempty string.")
            body["group_name"] = name
        if description is not None:
            if not isinstance(description, str):
                raise ValueError("Group description must be a string.")
            body["description"] = description
        if legacy_ids is not None:
            if not isinstance(legacy_ids, Sequence) or isinstance(legacy_ids, (str, bytes)):
                raise ValueError("Supply legacy_member_ids as a sequence of user IDs.")
            ids = [directory_id(value) for value in legacy_ids]
            if len(set(ids)) != len(ids):
                raise ValueError("Group member IDs must be unique.")
            body["members"] = ids
        return body

    def _members(self, owner: _UserRef | None, members: Sequence[_MemberRef], *,
                 expected_owner: str | None = None) -> list[dict[str, str]]:
        if not isinstance(members, Sequence) or isinstance(members, (str, bytes)):
            raise ValueError("Supply members as a sequence of exact user references.")
        refs = [(self._user_ref(m.user_id), m.role) if isinstance(m, GroupMember)
                else (self._user_ref(m), GroupRole.MEMBER) for m in members]
        if owner is None:
            if not refs:
                return []  # NOMAD supplies the owner when membership is omitted.
            if any(role is GroupRole.OWNER for _, role in refs):
                raise ValueError("NOMAD assigns the owner automatically. Supply only maintainers and members.")
            owner = self._users._get_me()
        owner_ref = self._user_ref(owner)
        lookups = [r for r in (owner_ref, *(r for r, _ in refs)) if isinstance(r, tuple)]
        resolved = self._users.get_many([{key: value} for key, value in lookups])
        ids = {r: directory_id(user.user_id) for r, user in zip(lookups, resolved)}
        owner_id = ids[owner_ref] if isinstance(owner_ref, tuple) else owner_ref
        if expected_owner is not None and owner_id != expected_owner:
            raise ValueError("Membership replacement must preserve the current group owner.")
        seen: set[str] = set()
        records = [{"user_id": owner_id, "role": GroupRole.OWNER.value}]
        for r, role in refs:
            user_id = ids[r] if isinstance(r, tuple) else r
            if user_id in seen:
                raise ValueError("Group member IDs must be unique.")
            seen.add(user_id)
            if (user_id == owner_id) != (role == GroupRole.OWNER):
                raise ValueError("The group must have exactly one owner with the owner role.")
            if user_id != owner_id:
                records.append({"user_id": user_id, "role": role.value})
        return records

    def _user_ref(self, user: _UserRef) -> str | tuple[str, str]:
        if isinstance(user, Mapping):
            return _exact_selector(user)
        if isinstance(user, (User, Account)):
            self._check_endpoint(getattr(user, "_endpoint", None))
            user = user.user_id
        return directory_id(user)

    def _check_endpoint(self, endpoint: str | None) -> None:
        if endpoint is not None:
            _require_endpoint(endpoint, self._pipeline.endpoint)


# ═══ personal access tokens ═══════════════════════════════════════════════════
_PAT_OPS = {name: operation(f"auth.{key}", f"identity.pats.{name}", text) for name, key, text in (
    ("create", "create_pat_endpoint", "Issue a new PAT."),
    ("list", "list_pat_endpoint", "List the caller's PATs."),
    ("get", "get_pat_endpoint", "Read PAT metadata."),
    ("rotate", "rotate_pat_endpoint", "Replace an active PAT."),
    ("revoke", "revoke_pat_endpoint", "Revoke a PAT."),
)}
_MANAGEMENT_GUIDANCE = "Use a valid Keycloak access token from this deployment with the required PAT management scopes."
_CREATE_FIELDS = set(PatCreateOptions.model_fields) | {"metadata"}
_REQUEST_GUIDANCE = {
    "create": "Check the token options, requested scopes, and the deployment's expiry policy.",
    "list": "Check the filters and pagination options.",
    "get": "Check the PAT metadata ID.",
    "rotate": "Check the PAT metadata ID and confirm the token is active.",
    "revoke": "Check the PAT metadata ID.",
}
_PatTarget = str | PatMetadata | BearerTokenCredential


class PatOperations:
    """Manage the personal access tokens of the calling NOMAD account."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        """Read operation metadata locally."""
        return _PAT_OPS["revoke" if name == "delete" else name].info

    def create(self, options: PatCreateOptions | Mapping[str, object], *,
               extra_json: Mapping[str, object] | None = None) -> PatIssuedResult:
        """Issue a PAT from typed options or a JSON-style mapping."""
        if not isinstance(options, PatCreateOptions):
            if not isinstance(options, Mapping):
                raise ValueError("Supply PAT creation options as an object or mapping.")
            try:
                options = PatCreateOptions.model_validate(dict(options))
            except ValidationError:
                raise ValueError("Invalid PAT creation options. Check name, scopes, and expiry.") from None
        body: dict[str, object] = {"metadata": options.model_dump(mode="json", exclude_unset=True,
                                                                  exclude={"expires_in_days"})}
        if "expires_in_days" in options.model_fields_set:
            body["expires_in_days"] = options.expires_in_days
        body.update(json_extension(extra_json, _CREATE_FIELDS))
        return self._issued("create", json_body=body)

    def list(self, *, limit: int | None = None, extra_query: Mapping[str, object] | None = None,
             **filters: object) -> PatList:
        """Return a reusable lazy listing of PAT metadata."""
        if self._pipeline.is_closed:
            raise RuntimeError("The NOMAD client is closed.")
        return PatList(self._page, filters, limit=limit, extra_query=extra_query)

    def get(self, target: _PatTarget) -> PatMetadata:
        """Read metadata for a PAT."""
        metadata = self._parse("get", PatMetadata, self._send("get", pat_id=self._target_id(target)))
        metadata._endpoint = self._pipeline.endpoint
        return metadata  # type: ignore[no-any-return]

    def rotate(self, target: _PatTarget) -> PatIssuedResult:
        """Replace an active PAT and return the new one-time secret."""
        return self._issued("rotate", pat_id=self._target_id(target))

    def revoke(self, target: _PatTarget) -> None:
        """Revoke a PAT."""
        self._send("revoke", pat_id=self._target_id(target))

    delete = revoke

    def _target_id(self, target: _PatTarget) -> str:
        if isinstance(target, (BearerTokenCredential, PatMetadata)):
            if target._endpoint is not None:
                _require_endpoint(target._endpoint, self._pipeline.endpoint)
            target = target.pat_id if isinstance(target, BearerTokenCredential) else target.id
        return _validate_pat_id(target)

    def _page(self, query: httpx.QueryParams) -> PatPage:
        page = self._parse("list", PatPage, self._send("list", query=query))
        for pat in page.data:
            pat._endpoint = self._pipeline.endpoint
        return page  # type: ignore[no-any-return]

    def _issued(self, name: str, *, pat_id: str | None = None,
                json_body: dict[str, object] | None = None) -> PatIssuedResult:
        result = self._parse(name, PatIssuedResult, self._send(name, pat_id=pat_id, json_body=json_body))
        if not _is_pat_id(result.pat.id) or not _is_token(result.raw_token.get_secret_value()):
            raise PatWriteOutcomeUnknownError(_PAT_OPS[name].info.name, _PAT_OPS[name].success_status)
        result.pat._endpoint = self._pipeline.endpoint
        return result  # type: ignore[no-any-return]

    @staticmethod
    def _parse(name: str, model: Any, data: object) -> Any:
        op = _PAT_OPS[name]
        try:
            return model.model_validate(data)
        except ValidationError:
            pass                # raised below, outside the handler: no chained error carries the reply
        if op.method != "GET":
            raise PatWriteOutcomeUnknownError(op.info.name, op.success_status)
        raise InvalidResponseError(f"{op.info.name} returned invalid PAT metadata.")

    def _send(self, name: str, *, pat_id: str | None = None, query: httpx.QueryParams | None = None,
              json_body: dict[str, object] | None = None) -> object:
        rejected = partial(PatRequestError, guidance=_REQUEST_GUIDANCE[name])
        errors: dict[int, Any] = {400: rejected, 422: rejected}
        if name == "rotate":       # NOMAD can revoke the original before replacement creation fails.
            errors[400] = partial(PatWriteOutcomeUnknownError,
                                  guidance="Check the original PAT's status with pats.get() before another write.")
        if pat_id is not None:
            errors[404] = PatNotFoundError
        try:
            return call(self._pipeline, _PAT_OPS[name], path=None if pat_id is None else {"pat_id": pat_id},
                        query=query, json_body=json_body, errors=errors, unknown=PatWriteOutcomeUnknownError)
        except (ClientAuthenticationError, AuthorizationError) as error:
            raise type(error)(error.operation, error.status_code, guidance=_MANAGEMENT_GUIDANCE) from None


# ═══ client.identity ══════════════════════════════════════════════════════════
class IdentityOperations:
    """Operations on the identity associated with the client's credential."""

    def __init__(self, pipeline: RequestPipeline, ownership_transfers: OwnershipTransferOperations) -> None:
        self._pats = PatOperations(pipeline)
        self._users = UserOperations(pipeline)
        self._groups = GroupOperations(pipeline, self._users, ownership_transfers)

    @property
    def pats(self) -> PatOperations:
        """Manage the signed-in user's personal access tokens."""
        return self._pats

    @property
    def users(self) -> UserOperations:
        """Find and invite users on this deployment."""
        return self._users

    @property
    def groups(self) -> GroupOperations:
        """List and manage groups on this deployment."""
        return self._groups

    def get_operation_info(self, name: str) -> OperationInfo:
        """Return local metadata for an identity method, such as ``me``, without a request.

        Raises:
            KeyError: If the method has no operation declaration.
        """
        group, separator, method = name.partition(".")
        if separator and group in {"pats", "users", "groups"}:
            return getattr(self, group).get_operation_info(method)  # type: ignore[no-any-return]
        if name != "me":
            raise KeyError("Unknown identity operation.")
        return _ME.info

    def me(self) -> Account:
        """Get the account associated with the client's credential."""
        return Account._from_user(self._users._get_me(), self.pats)


__all__ = [
    "Account", "Group", "GroupList", "GroupMember", "GroupOperations", "GroupPage", "GroupPagination",
    "GroupRole", "IdentityOperations", "Pagination", "PatCreateOptions", "PatFilters", "PatIssuedResult",
    "PatList", "PatMetadata", "PatOperations", "PatPage", "PatPagination", "User", "UserInviteOptions",
    "UserOperations", "directory_id",
]
