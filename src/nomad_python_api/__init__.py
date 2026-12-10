"""Python SDK for NOMAD: ``NomadClient`` plus the feature modules it opens on first use."""

from typing import TYPE_CHECKING, Any

from ._core.http import ConnectionLimits, NetworkTimeouts, NomadTransport, RetryPolicy
from ._scopes import Scope
from .client import NomadClient

if TYPE_CHECKING:
    from .ownership import (
        OwnershipResourceRef, OwnershipResourceType, OwnershipTransfer, OwnershipTransferActionResult,
        OwnershipTransferBatchResult, OwnershipTransferCreateRequest, OwnershipTransferDirection,
    )

_LAZY = {name: "ownership" for name in (
    "OwnershipResourceRef", "OwnershipResourceType", "OwnershipTransfer", "OwnershipTransferActionResult",
    "OwnershipTransferBatchResult", "OwnershipTransferCreateRequest", "OwnershipTransferDirection",
)}


def __getattr__(name: str) -> Any:                  # PEP 562: NOMAD's models load on first use
    if name in _LAZY:
        from importlib import import_module
        return getattr(import_module(f".{_LAZY[name]}", __name__), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["ConnectionLimits", "NetworkTimeouts", "RetryPolicy", "NomadClient", "NomadTransport", *_LAZY, "Scope"]
