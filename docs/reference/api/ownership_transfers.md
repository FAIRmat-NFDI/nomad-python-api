# Ownership transfers

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.ownership_transfers`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`cancel_ownership_transfer`](#nomad_python_api.api.ownership_transfers.cancel_ownership_transfer) | `POST /ownership-transfers/{transfer_id}/cancel` | `OwnershipTransferActionResponse` | `uploads:read`, `uploads:write`, login |
| [`create_ownership_transfer`](#nomad_python_api.api.ownership_transfers.create_ownership_transfer) | `POST /ownership-transfers` | `OwnershipTransferResource` | `uploads:read`, `uploads:write`, login |
| [`get_ownership_transfer`](#nomad_python_api.api.ownership_transfers.get_ownership_transfer) | `GET /ownership-transfers/{transfer_id}` | `OwnershipTransferResource` | `uploads:read`, login |
| [`list_ownership_transfers`](#nomad_python_api.api.ownership_transfers.list_ownership_transfers) | `GET /ownership-transfers` | `OwnershipTransferResponse` | `uploads:read`, login |
| [`respond_to_ownership_transfer`](#nomad_python_api.api.ownership_transfers.respond_to_ownership_transfer) | `POST /ownership-transfers/{transfer_id}/respond` | `OwnershipTransferActionResponse` | `uploads:read`, `uploads:write`, login |

::: nomad_python_api.api.ownership_transfers.cancel_ownership_transfer
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.ownership_transfers.create_ownership_transfer
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.ownership_transfers.get_ownership_transfer
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.ownership_transfers.list_ownership_transfers
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.ownership_transfers.respond_to_ownership_transfer
    options:
      members: [sync, sync_detailed]
