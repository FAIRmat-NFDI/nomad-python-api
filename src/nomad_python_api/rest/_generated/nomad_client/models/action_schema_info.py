from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.action_schema_info_json_schema import ActionSchemaInfoJsonSchema
    from ..models.action_schema_info_signals_type_0_item import (
        ActionSchemaInfoSignalsType0Item,
    )


T = TypeVar("T", bound="ActionSchemaInfo")


@_attrs_define
class ActionSchemaInfo:
    action_id: str
    json_schema: ActionSchemaInfoJsonSchema
    description: None | str | Unset = UNSET
    groups: list[str] | None | Unset = UNSET
    name: None | str | Unset = UNSET
    plugin_package: None | str | Unset = UNSET
    signals: list[ActionSchemaInfoSignalsType0Item] | None | Unset = UNSET
    task_queue: None | str | Unset = UNSET
    users: list[str] | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        action_id = self.action_id

        json_schema = self.json_schema.to_dict()

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        groups: list[str] | None | Unset
        if isinstance(self.groups, Unset):
            groups = UNSET
        elif isinstance(self.groups, list):
            groups = self.groups

        else:
            groups = self.groups

        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        plugin_package: None | str | Unset
        if isinstance(self.plugin_package, Unset):
            plugin_package = UNSET
        else:
            plugin_package = self.plugin_package

        signals: list[dict[str, Any]] | None | Unset
        if isinstance(self.signals, Unset):
            signals = UNSET
        elif isinstance(self.signals, list):
            signals = []
            for signals_type_0_item_data in self.signals:
                signals_type_0_item = signals_type_0_item_data.to_dict()
                signals.append(signals_type_0_item)

        else:
            signals = self.signals

        task_queue: None | str | Unset
        if isinstance(self.task_queue, Unset):
            task_queue = UNSET
        else:
            task_queue = self.task_queue

        users: list[str] | None | Unset
        if isinstance(self.users, Unset):
            users = UNSET
        elif isinstance(self.users, list):
            users = self.users

        else:
            users = self.users

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "action_id": action_id,
                "json_schema": json_schema,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if groups is not UNSET:
            field_dict["groups"] = groups
        if name is not UNSET:
            field_dict["name"] = name
        if plugin_package is not UNSET:
            field_dict["plugin_package"] = plugin_package
        if signals is not UNSET:
            field_dict["signals"] = signals
        if task_queue is not UNSET:
            field_dict["task_queue"] = task_queue
        if users is not UNSET:
            field_dict["users"] = users

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.action_schema_info_json_schema import ActionSchemaInfoJsonSchema
        from ..models.action_schema_info_signals_type_0_item import (
            ActionSchemaInfoSignalsType0Item,
        )

        d = dict(src_dict)
        action_id = d.pop("action_id")

        json_schema = ActionSchemaInfoJsonSchema.from_dict(d.pop("json_schema"))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_groups(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                groups_type_0 = cast(list[str], data)

                return groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        groups = _parse_groups(d.pop("groups", UNSET))

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        def _parse_plugin_package(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        plugin_package = _parse_plugin_package(d.pop("plugin_package", UNSET))

        def _parse_signals(
            data: object,
        ) -> list[ActionSchemaInfoSignalsType0Item] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                signals_type_0 = []
                _signals_type_0 = data
                for signals_type_0_item_data in _signals_type_0:
                    signals_type_0_item = ActionSchemaInfoSignalsType0Item.from_dict(
                        signals_type_0_item_data
                    )

                    signals_type_0.append(signals_type_0_item)

                return signals_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[ActionSchemaInfoSignalsType0Item] | None | Unset, data)

        signals = _parse_signals(d.pop("signals", UNSET))

        def _parse_task_queue(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task_queue = _parse_task_queue(d.pop("task_queue", UNSET))

        def _parse_users(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                users_type_0 = cast(list[str], data)

                return users_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        users = _parse_users(d.pop("users", UNSET))

        action_schema_info = cls(
            action_id=action_id,
            json_schema=json_schema,
            description=description,
            groups=groups,
            name=name,
            plugin_package=plugin_package,
            signals=signals,
            task_queue=task_queue,
            users=users,
        )

        action_schema_info.additional_properties = d
        return action_schema_info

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
