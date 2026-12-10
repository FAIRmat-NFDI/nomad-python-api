"""``client.ownership_transfers``: NOMAD's ``/ownership-transfers`` routes.

Records are NOMAD's own models, inherited; the SDK adds binding (``transfer.accept()``),
resource and target resolution from SDK objects, and sequential bulk actions.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

import httpx
from pydantic import ConfigDict, Field, PrivateAttr, ValidationError

from .exceptions import (
    HttpResponseError,
    InvalidResponseError,
    OwnershipTransferNotFoundError,
    OwnershipTransferNotPendingError,
    OwnershipTransferOutcomeUnknownError,
    OwnershipTransferRequestError,
)
from .identity.credentials import _require_endpoint
from .rest import call, nomad_model, operation, parsed, record

_NOMAD = "nomad.app.v1.routers.ownership_transfers"
_OPS = {name: operation(f"ownership_transfers.{key}", f"ownership_transfers.{label}", text) for name, key, label, text in (
    ("list", "list_ownership_transfers", "get", "List ownership transfers."),
    ("get", "get_ownership_transfer", "get", "Get an ownership transfer."),
    ("create", "create_ownership_transfer", "create", "Create an ownership transfer."),
    ("accept", "respond_to_ownership_transfer", "accept", "Accept an ownership transfer."),
    ("refuse", "respond_to_ownership_transfer", "refuse", "Refuse an ownership transfer."),
    ("cancel", "cancel_ownership_transfer", "cancel", "Cancel an ownership transfer."),
)}
_SAFE_VALUE = re.compile(r"[^\x00-\x1f\x7f]+")
_RESERVED_QUERY = {"direction", "resource_type", "resource_id", "state"}
_RESERVED_BODY = {"resource_type", "resource_id", "target_user", "target_user_type", "resource", "target"}


class OwnershipResourceType(str, Enum):
    """Built-in NOMAD resource types that support ownership transfer."""

    PROJECT = "upload"
    GROUP = "group"


class OwnershipTransferDirection(str, Enum):
    """Relationship of a transfer to the authenticated user."""

    INCOMING = "incoming"
    OUTGOING = "outgoing"
    ALL = "all"


_BUILT_INS = (OwnershipResourceType.PROJECT.value, OwnershipResourceType.GROUP.value)


@dataclass(frozen=True)
class OwnershipResourceRef:
    """An explicit transferable resource type and identifier."""

    resource_type: str
    resource_id: str

    def __post_init__(self) -> None:
        _value(self.resource_type, "resource type"), _value(self.resource_id, "resource ID")

    @classmethod
    def group(cls, group_id: str) -> OwnershipResourceRef:
        return cls(OwnershipResourceType.GROUP.value, group_id)

    @classmethod
    def project(cls, upload_id: str) -> OwnershipResourceRef:
        return cls(OwnershipResourceType.PROJECT.value, upload_id)


class OwnershipTransferCreateRequest(nomad_model(f"{_NOMAD}:OwnershipTransferCreateRequest")):  # type: ignore[misc]
    """The standard NOMAD ownership-transfer creation body.

    NOMAD's ``OwnershipTransferCreateRequest``, inherited; unknown fields are refused.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)
    target_user: str = Field(min_length=1, repr=False)


class OwnershipTransfer(record(f"{_NOMAD}:OwnershipTransferResource",                  # type: ignore[misc]
                               hidden={"source_user_id", "target_user_id", "actor_user_id"})):
    """A transfer request returned by NOMAD and bound to its originating client.

    NOMAD's ``OwnershipTransferResource``, inherited.
    """

    _operations: OwnershipTransferOperations | None = PrivateAttr(default=None)
    requested_at: datetime                       # NOMAD: ISO ``str``
    updated_at: datetime

    def accept(self) -> OwnershipTransferActionResult:
        return self._bound()._act_one("accept", self, None)

    def refuse(self) -> OwnershipTransferActionResult:
        return self._bound()._act_one("refuse", self, None)

    def cancel(self) -> OwnershipTransferActionResult:
        return self._bound()._act_one("cancel", self, None)

    def _bound(self) -> OwnershipTransferOperations:
        if self._operations is None:
            raise RuntimeError("The ownership transfer is not bound to a NOMAD client.")
        return self._operations


class OwnershipTransferActionResult(record(f"{_NOMAD}:OwnershipTransferActionResponse")):  # type: ignore[misc]
    """The confirmed response from accepting, refusing, or cancelling a transfer.

    NOMAD's ``OwnershipTransferActionResponse``, inherited; ``resource`` is the SDK object NOMAD returned.
    """

    resource: object | None = Field(default=None, exclude=True)


@dataclass(frozen=True)
class OwnershipTransferFailure:
    """One failed item in a sequential bulk ownership-transfer action."""

    target: object = field(repr=False)
    error: Exception


@dataclass(frozen=True)
class OwnershipTransferBatchResult:
    """Ordered successes and failures from a sequential bulk action."""

    succeeded: tuple[OwnershipTransferActionResult, ...]
    failed: tuple[OwnershipTransferFailure, ...]


_Target = OwnershipTransfer | Mapping[str, object] | str
_Result = OwnershipTransferActionResult | OwnershipTransferBatchResult


def _value(value: object, label: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 512 or not _SAFE_VALUE.fullmatch(value):
        raise ValueError(f"Supply a valid {label} string.")
    return value


def _resource_type(value: object) -> str:
    return value.value if isinstance(value, OwnershipResourceType) else _value(value, "resource type")


def _custom(values: Mapping[str, object] | None, reserved: set[str], label: str) -> Mapping[str, object]:
    if values is None:
        return {}
    if not isinstance(values, Mapping) or any(not isinstance(k, str) or not k or k.lower() in reserved for k in values):
        raise ValueError(f"{label} must contain only custom fields.")
    return values


class BoundOwnershipTransferOperations:
    """Ownership-transfer operations pre-bound to one resource."""

    def __init__(self, operations: OwnershipTransferOperations, resource: object) -> None:
        self._operations = operations
        self._resource = resource

    def create(self, *, target: object, extra_json: Mapping[str, object] | None = None) -> OwnershipTransfer:
        return self._operations.create(resource=self._resource, target=target, extra_json=extra_json)

    def get(self, target: _Target | None = None, **filters: Any) -> OwnershipTransfer | list[OwnershipTransfer]:
        resource_type, resource_id = self._operations._resource_ref(self._resource)
        if target is not None:
            return self._operations.get(target, resource_type=resource_type)
        if "resource_type" in filters or "resource_id" in filters:
            raise ValueError("The bound resource already supplies resource_type and resource_id.")
        return self._operations.get(resource_type=resource_type, resource_id=resource_id, **filters)


class OwnershipTransferOperations:
    """Create, discover, and act on ownership transfers."""

    def __init__(self, pipeline: Any) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> Any:
        return _OPS[name].info

    def for_resource(self, resource: object) -> BoundOwnershipTransferOperations:
        return BoundOwnershipTransferOperations(self, resource)

    def create(self, request: OwnershipTransferCreateRequest | Mapping[str, object] | None = None, *,
               resource: object | None = None, target: object | None = None,
               extra_json: Mapping[str, object] | None = None) -> OwnershipTransfer:
        """Create a pending transfer from a complete request, or from a resource and a target."""
        if request is not None:
            if resource is not None or target is not None:
                raise ValueError("Choose a complete request or separate resource and target inputs.")
            try:
                options = OwnershipTransferCreateRequest.model_validate(
                    request if isinstance(request, OwnershipTransferCreateRequest) else dict(request))  # type: ignore[arg-type]
            except (ValidationError, TypeError, ValueError):
                raise ValueError("Invalid ownership-transfer request fields.") from None
        else:
            if resource is None or target is None:
                raise ValueError("Supply both resource and target.")
            resource_type, resource_id = self._resource_ref(resource)
            target_user, target_user_type = self._target_ref(target)
            options = OwnershipTransferCreateRequest(resource_type=resource_type, resource_id=resource_id,
                                                     target_user=target_user, target_user_type=target_user_type)
        body = options.model_dump(mode="json")
        try:
            body.update(json.loads(json.dumps(dict(_custom(extra_json, _RESERVED_BODY, "extra_json")), allow_nan=False)))
        except (TypeError, ValueError, RecursionError) as error:
            raise ValueError(str(error) if "custom fields" in str(error)
                             else "extra_json must contain JSON-compatible values.") from None
        return self._bind(self._write("create", OwnershipTransfer, body=body))

    def get(self, target: _Target | None = None, *, resource_type: OwnershipResourceType | str | None = None,
            direction: OwnershipTransferDirection | str = OwnershipTransferDirection.ALL,
            resource_id: str | None = None, state: str | None = None,
            extra_query: Mapping[str, object] | None = None) -> OwnershipTransfer | list[OwnershipTransfer]:
        """Get one transfer, or list matching transfers (newest first) when ``target`` is omitted."""
        selected = None if resource_type is None else _resource_type(resource_type)
        if target is not None:
            if resource_id is not None or state is not None or direction != OwnershipTransferDirection.ALL:
                raise ValueError("Listing filters cannot be combined with a transfer target.")
            transfer_id, target_type = self._transfer_ref(target)
            if selected is not None and target_type is not None and selected != target_type:
                raise ValueError("resource_type conflicts with the transfer target.")
            return self._get_one(transfer_id, selected or target_type, extra_query)
        direction = direction.value if isinstance(direction, OwnershipTransferDirection) else direction
        if direction not in {item.value for item in OwnershipTransferDirection}:
            raise ValueError("direction must be incoming, outgoing, or all.")
        values = {"direction": direction}
        if resource_id is not None:
            values["resource_id"] = _value(resource_id, "resource ID")
        if state is not None:
            values["state"] = _value(state, "transfer state")
        extra = self._extra_query(extra_query)
        transfers: list[OwnershipTransfer] = []
        for kind in _BUILT_INS if selected is None else (selected,):
            data = call(self._pipeline, _OPS["list"], query=httpx.QueryParams({**values, "resource_type": kind}).merge(extra))
            raw = data.get("transfers") if isinstance(data, Mapping) else None
            if not isinstance(raw, list):
                raise InvalidResponseError("ownership_transfers.get returned an invalid transfer list.")
            transfers.extend(self._bind(parsed(OwnershipTransfer, item, _OPS["list"])) for item in raw)
        return sorted(transfers, key=lambda item: item.updated_at, reverse=True)

    def accept(self, target: _Target | Sequence[_Target], *, resource_type: OwnershipResourceType | str | None = None) -> _Result:
        return self._act("accept", target, resource_type)

    def refuse(self, target: _Target | Sequence[_Target], *, resource_type: OwnershipResourceType | str | None = None) -> _Result:
        return self._act("refuse", target, resource_type)

    def cancel(self, target: _Target | Sequence[_Target], *, resource_type: OwnershipResourceType | str | None = None) -> _Result:
        return self._act("cancel", target, resource_type)

    def bind_resource(self, resource: object) -> object:
        if hasattr(resource, "_endpoint"):
            resource._endpoint = self._pipeline.endpoint
        if hasattr(resource, "_ownership_transfers"):
            resource._ownership_transfers = self.for_resource(resource)
        return resource

    # ── internals ────────────────────────────────────────────────────────────
    def _act(self, name: str, target: object, resource_type: OwnershipResourceType | str | None) -> _Result:
        if not isinstance(target, Sequence) or isinstance(target, (str, bytes, Mapping)):
            return self._act_one(name, target, resource_type)
        targets = list(target)
        keys = [(kind or "", transfer_id) for transfer_id, kind in map(self._transfer_ref, targets)]
        if len(set(keys)) != len(keys):
            raise ValueError("Bulk ownership-transfer targets must be unique.")
        succeeded: list[OwnershipTransferActionResult] = []
        failed: list[OwnershipTransferFailure] = []
        for item in targets:
            try:
                succeeded.append(self._act_one(name, item, resource_type))
            except Exception as error:
                failed.append(OwnershipTransferFailure(item, error))
        return OwnershipTransferBatchResult(tuple(succeeded), tuple(failed))

    def _act_one(self, name: str, target: object, resource_type: OwnershipResourceType | str | None) -> OwnershipTransferActionResult:
        transfer_id, target_type = self._transfer_ref(target)
        selected = None if resource_type is None else _resource_type(resource_type)
        if selected is not None and target_type is not None and selected != target_type:
            raise ValueError("resource_type conflicts with the transfer target.")
        selected = selected or target_type or self._get_one(transfer_id, None, None).resource_type
        result = self._write(name, OwnershipTransferActionResult, transfer_id=transfer_id,
                             query=httpx.QueryParams({"resource_type": selected}),
                             body={"action": name} if name in {"accept", "refuse"} else None)
        raw_group = (result.result or {}).get("data") if result.resource_type == OwnershipResourceType.GROUP.value else None
        if isinstance(raw_group, Mapping):
            from .identity.directory import Group
            try:
                group = Group.model_validate(raw_group)
            except ValidationError:
                pass
            else:
                self.bind_resource(group)
                object.__setattr__(result, "resource", group)
        return result

    def _get_one(self, transfer_id: str, resource_type: str | None, extra_query: Mapping[str, object] | None) -> OwnershipTransfer:
        for kind in _BUILT_INS if resource_type is None else (resource_type,):
            query = httpx.QueryParams({"resource_type": kind}).merge(self._extra_query(extra_query))
            try:
                data = call(self._pipeline, _OPS["get"], path={"transfer_id": transfer_id}, query=query)
            except HttpResponseError as error:
                if error.status_code == 404:
                    continue
                raise
            return self._bind(parsed(OwnershipTransfer, data, _OPS["get"]))
        raise OwnershipTransferNotFoundError("ownership_transfers.get", 404)

    def _write(self, name: str, model: Any, *, transfer_id: str | None = None,
               query: httpx.QueryParams | None = None, body: dict[str, Any] | None = None) -> Any:
        errors = {404: OwnershipTransferNotFoundError, 422: OwnershipTransferRequestError,
                  400: OwnershipTransferRequestError if name == "create" else OwnershipTransferNotPendingError}
        data = call(self._pipeline, _OPS[name], path=None if transfer_id is None else {"transfer_id": transfer_id},
                    query=query, json_body=body, errors=errors, unknown=OwnershipTransferOutcomeUnknownError)
        return parsed(model, data, _OPS[name], unknown=OwnershipTransferOutcomeUnknownError)

    def _bind(self, transfer: OwnershipTransfer) -> OwnershipTransfer:
        transfer._operations = self
        return transfer

    def _resource_ref(self, resource: object) -> tuple[str, str]:
        from .identity.directory import Group
        if isinstance(resource, Group):
            if resource._endpoint is not None:
                _require_endpoint(resource._endpoint, self._pipeline.endpoint)
            return OwnershipResourceType.GROUP.value, _value(resource.group_id, "resource ID")
        if isinstance(resource, OwnershipResourceRef):
            return _resource_type(resource.resource_type), _value(resource.resource_id, "resource ID")
        if isinstance(resource, Mapping):
            type_id = resource.get("resource_type"), resource.get("resource_id")
            has_ref = any(value is not None for value in type_id)
            typed = [(kind, value) for kind, value in ((OwnershipResourceType.GROUP.value, resource.get("group_id")),
                                                       (OwnershipResourceType.PROJECT.value, resource.get("upload_id")))
                     if value is not None]
            if has_ref and typed or len(typed) > 1:
                raise ValueError("Resource mapping contains conflicting identifiers.")
            if has_ref:
                if None in type_id:
                    raise ValueError("Resource mapping requires resource_type and resource_id.")
                return _resource_type(type_id[0]), _value(type_id[1], "resource ID")
            if typed:
                return typed[0][0], _value(typed[0][1], "resource ID")
        resource_type = getattr(resource, "ownership_resource_type", None)
        resource_id = getattr(resource, "ownership_resource_id", None)
        if resource_type is not None or resource_id is not None:
            if resource_type is None or resource_id is None:
                raise ValueError("Transferable resources require a type and ID.")
            return _resource_type(resource_type), _value(resource_id, "resource ID")
        raise ValueError("Supply a transferable SDK object or REST-shaped resource mapping.")

    def _target_ref(self, target: object) -> tuple[str, str]:
        from .identity.directory import Account
        from .identity.directory import User
        if isinstance(target, (User, Account)):
            if target._endpoint is not None:
                _require_endpoint(target._endpoint, self._pipeline.endpoint)
            return _value(target.user_id, "target user"), "user_id"
        if isinstance(target, Mapping):
            if target.get("user_id") is not None:
                return _value(target["user_id"], "target user"), "user_id"
            selectors = [(name, target.get(name)) for name in ("username", "email") if target.get(name) is not None]
            if len(selectors) == 1:
                return _value(selectors[0][1], "target user"), selectors[0][0]
            raise ValueError("Target mapping requires one user_id, username, or email selector.")
        raise ValueError("Supply a User, Account, or REST-shaped target mapping.")

    @staticmethod
    def _transfer_ref(target: object) -> tuple[str, str | None]:
        if isinstance(target, OwnershipTransfer):
            return _value(target.transfer_id, "transfer ID"), _resource_type(target.resource_type)
        if isinstance(target, Mapping):
            if target.get("transfer_id") is None:
                raise ValueError("Transfer mapping requires transfer_id.")
            kind = target.get("resource_type")
            return _value(target["transfer_id"], "transfer ID"), None if kind is None else _resource_type(kind)
        return _value(target, "transfer ID"), None

    @staticmethod
    def _extra_query(values: Mapping[str, object] | None) -> httpx.QueryParams:
        try:
            return httpx.QueryParams(_custom(values, _RESERVED_QUERY, "extra_query"))  # type: ignore[arg-type]
        except (TypeError, ValueError) as error:
            if "custom fields" in str(error):
                raise
            raise ValueError("extra_query must contain serializable query values.") from None


__all__ = [
    "BoundOwnershipTransferOperations", "OwnershipResourceRef", "OwnershipResourceType",
    "OwnershipTransfer", "OwnershipTransferActionResult", "OwnershipTransferBatchResult",
    "OwnershipTransferCreateRequest", "OwnershipTransferDirection", "OwnershipTransferFailure",
    "OwnershipTransferOperations",
]
