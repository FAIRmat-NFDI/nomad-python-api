def test_package_import() -> None:
    import nomad_python_api
    from nomad_python_api import (
        ConnectionLimits, NetworkTimeouts, NomadClient, NomadTransport, RetryPolicy,
        OwnershipResourceRef, OwnershipTransfer, Scope,
    )
    from nomad_python_api.identity import Account, BearerTokenCredential, OperationInfo

    assert nomad_python_api.__all__ == [
        "ConnectionLimits", "NetworkTimeouts", "RetryPolicy", "NomadClient", "NomadTransport",
        "OwnershipResourceRef", "OwnershipResourceType", "OwnershipTransfer",
        "OwnershipTransferActionResult", "OwnershipTransferBatchResult",
        "OwnershipTransferCreateRequest", "OwnershipTransferDirection", "Scope",
    ]
    assert OwnershipResourceRef.group("group-id").resource_id == "group-id"
    assert OwnershipTransfer.__name__ == "OwnershipTransfer"
    public_types = (
        ConnectionLimits, NetworkTimeouts, RetryPolicy, NomadClient, NomadTransport, Scope,
        Account, BearerTokenCredential, OperationInfo,
    )
    assert all(item.__doc__ for item in public_types)
