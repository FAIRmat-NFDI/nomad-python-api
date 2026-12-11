from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.row_actions import RowActions
    from ..models.row_details import RowDetails
    from ..models.row_selection import RowSelection


T = TypeVar("T", bound="Rows")


@_attrs_define
class Rows:
    """Controls the visualization of rows in the search results."""

    actions: RowActions | Unset = UNSET
    """ Controls the visualization of row actions that are shown at the end of each row. """
    details: RowDetails | Unset = UNSET
    """ Controls the visualization of row details that are shown upon pressing the row and
    contain basic details about the entry. """
    selection: RowSelection | Unset = UNSET
    """ Controls the selection of rows. If enabled, rows can be selected and additional
    actions performed on them. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        actions: dict[str, Any] | Unset = UNSET
        if not isinstance(self.actions, Unset):
            actions = self.actions.to_dict()

        details: dict[str, Any] | Unset = UNSET
        if not isinstance(self.details, Unset):
            details = self.details.to_dict()

        selection: dict[str, Any] | Unset = UNSET
        if not isinstance(self.selection, Unset):
            selection = self.selection.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if actions is not UNSET:
            field_dict["actions"] = actions
        if details is not UNSET:
            field_dict["details"] = details
        if selection is not UNSET:
            field_dict["selection"] = selection

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.row_actions import RowActions
        from ..models.row_details import RowDetails
        from ..models.row_selection import RowSelection

        d = dict(src_dict)
        _actions = d.pop("actions", UNSET)
        actions: RowActions | Unset
        if isinstance(_actions, Unset):
            actions = UNSET
        else:
            actions = RowActions.from_dict(_actions)

        _details = d.pop("details", UNSET)
        details: RowDetails | Unset
        if isinstance(_details, Unset):
            details = UNSET
        else:
            details = RowDetails.from_dict(_details)

        _selection = d.pop("selection", UNSET)
        selection: RowSelection | Unset
        if isinstance(_selection, Unset):
            selection = UNSET
        else:
            selection = RowSelection.from_dict(_selection)

        rows = cls(
            actions=actions,
            details=details,
            selection=selection,
        )

        rows.additional_properties = d
        return rows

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
