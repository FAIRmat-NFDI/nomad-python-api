from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_archive import EntryArchive
    from ..models.entry_archive_response_required_type_1 import (
        EntryArchiveResponseRequiredType1,
    )


T = TypeVar("T", bound="EntryArchiveResponse")


@_attrs_define
class EntryArchiveResponse:
    entry_id: str
    data: EntryArchive | None | Unset = UNSET
    required: EntryArchiveResponseRequiredType1 | None | str | Unset = "*"
    """ The `required` part allows you to specify what parts of the requested archives
    should be returned. The NOMAD Archive is a hierarchical data format and
    you can *require* certain branches (i.e. *sections*) in the hierarchy.
    By specifying certain sections with specific contents or all contents (via
    the directive `"*"`), you can determine what sections and what quantities should
    be returned. The default is the whole archive, i.e., `"*"`.

    For example to specify that you are only interested in the `metadata`
    use:

    ```json
    {
        "metadata": "*"
    }
    ```

    Or to only get the `energy_total` from each individual entry, use:
    ```json
    {
        "run": {
            "configuration": {
                "energy": "*"
            }
        }
    }
    ```

    You can also request certain parts of a list, e.g. the last calculation:
    ```json
    {
        "run": {
            "calculation[-1]": "*"
        }
    }
    ```

    These required specifications are also very useful to get workflow results.
    This works because we can use references (e.g. workflow to final result calculation)
    and the API will resolve these references and return the respective data.
    For example just the total energy value and reduced formula from the resulting
    calculation:
    ```json
    {
        "workflow": {
            "calculation_result_ref": {
                "energy": "*",
                "system_ref": {
                    "value": {
                        "chemical_composition": "*"
                    }
                }
            }
        }
    }
    ```

    You can also resolve all references in a branch with the `include-resolved`
    directive. This will resolve all references in the branch, and also all references
    in referenced sections:
    ```json
    {
        "workflow":
            "calculation_result_ref": "include-resolved"
        }
    }
    ```

    By default, the targets of "resolved" references are added to the archive at
    their original hierarchy positions.
    This means, all references are still references, but they are resolvable within
    the returned data, since they targets are now part of the data. Another option
    is to add
    `"resolve-inplace": true` to the root of required. Here, the reference targets will
    replace the references:
    ```json
    {
        "resolve-inplace": true,
        "workflow":
            "calculation_result_ref": "include-resolved"
        }
    }
    ``` """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.entry_archive import EntryArchive
        from ..models.entry_archive_response_required_type_1 import (
            EntryArchiveResponseRequiredType1,
        )

        entry_id = self.entry_id

        data: dict[str, Any] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, EntryArchive):
            data = self.data.to_dict()
        else:
            data = self.data

        required: dict[str, Any] | None | str | Unset
        if isinstance(self.required, Unset):
            required = UNSET
        elif isinstance(self.required, EntryArchiveResponseRequiredType1):
            required = self.required.to_dict()
        else:
            required = self.required

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "entry_id": entry_id,
            }
        )
        if data is not UNSET:
            field_dict["data"] = data
        if required is not UNSET:
            field_dict["required"] = required

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_archive import EntryArchive
        from ..models.entry_archive_response_required_type_1 import (
            EntryArchiveResponseRequiredType1,
        )

        d = dict(src_dict)
        entry_id = d.pop("entry_id")

        def _parse_data(data: object) -> EntryArchive | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                data_type_0 = EntryArchive.from_dict(data)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryArchive | None | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

        def _parse_required(
            data: object,
        ) -> EntryArchiveResponseRequiredType1 | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                required_type_1 = EntryArchiveResponseRequiredType1.from_dict(data)

                return required_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryArchiveResponseRequiredType1 | None | str | Unset, data)

        required = _parse_required(d.pop("required", UNSET))

        entry_archive_response = cls(
            entry_id=entry_id,
            data=data,
            required=required,
        )

        entry_archive_response.additional_properties = d
        return entry_archive_response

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
