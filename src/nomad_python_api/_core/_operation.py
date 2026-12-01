from dataclasses import dataclass

from .._scopes import Scope


@dataclass(frozen=True)
class OperationInfo:
    """Description and required scopes of an SDK operation."""

    name: str
    description: str
    required_scopes: frozenset[Scope]


@dataclass(frozen=True)
class Operation:
    """The private REST contract behind an SDK operation."""

    info: OperationInfo
    method: str
    path: str
    success_status: int = 200
    # ``None`` means GET is replay-safe and every other method is not. Safe
    # read-only POST operations opt in explicitly.
    retryable: bool | None = None
    # Path parameters that carry a validated file path; "/" stays literal between encoded segments.
    file_path_parameters: frozenset[str] = frozenset()

    @property
    def can_retry(self) -> bool:
        return self.method == "GET" if self.retryable is None else self.retryable
