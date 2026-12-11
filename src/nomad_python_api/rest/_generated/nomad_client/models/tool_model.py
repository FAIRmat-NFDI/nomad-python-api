from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.tool_state_enum import ToolStateEnum, check_tool_state_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.north_external_mount import NORTHExternalMount
    from ..models.north_tool_maintainer import NORTHToolMaintainer


T = TypeVar("T", bound="ToolModel")


@_attrs_define
class ToolModel:
    name: str
    cmd: None | str | Unset = UNSET
    """ The container cmd that is passed to the spawner. """
    default_url: None | str | Unset = UNSET
    """ An optional path prefix that is added to the container URL to reach the tool, e.g. "/lab" for jupyterlab.
    """
    description: None | str | Unset = UNSET
    """ A description of the tool, e.g. shown in the NOMAD GUI. """
    display_name: None | str | Unset = UNSET
    """ A display name for the tool, e.g. shown in the NOMAD GUI. """
    external_mounts: list[NORTHExternalMount] | Unset = UNSET
    """ Additional mounts to be added to tool containers. """
    file_extensions: list[str] | Unset = UNSET
    """ The file extensions of files that this tool should be launchable for. """
    icon: None | str | Unset = UNSET
    """ A URL to an icon that is used to represent the tool in the NOMAD UI. """
    image: None | str | Unset = UNSET
    """ The docker image (incl. tags) to use for the tool. """
    image_pull_policy: str | Unset = "Always"
    """ The image pull policy used in k8s deployments. """
    maintainer: list[NORTHToolMaintainer] | Unset = UNSET
    """ The maintainers of the tool. """
    mount_path: None | str | Unset = UNSET
    """ The path in the container where uploads and work directories will be mounted, e.g. /home/jovyan for Jupyter
    containers. """
    path_prefix: None | str | Unset = UNSET
    """ An optional path prefix that is added to the container URL to reach the files, e.g. "lab/tree" for
    jupyterlab. """
    privileged: bool | Unset = False
    """ Whether the tool needs to run in privileged mode. """
    seccomp_unconfined: bool | Unset = False
    """ Whether the tool runs with seccomp=unconfined. """
    short_description: None | str | Unset = UNSET
    """ A short description of the tool, e.g. shown in the NOMAD GUI. """
    state: None | ToolStateEnum | Unset = UNSET
    use_gpu: bool | Unset = False
    """ Whether the tool is provided access to available GPU resources. """
    with_path: bool | Unset = False
    """ Whether the path of the file or directory the tool was launched from is forwarded to the tool so it can open
    or deep-link to that item. When enabled, the launcher passes the item path to the tool: in the old hub it is
    appended to the tool URL via `path_prefix` (e.g. `lab/tree/<path>` for JupyterLab); in the new hub it is sent as
    `upload_id`/`path` query parameters for a handler inside the tool image to consume. Only meaningful for tools
    that can open a file from a URL (e.g. JupyterLab); set to False for tools that cannot, such as desktop (noVNC)
    apps like VESTA or FIJI. This does NOT control whether the tool is offered for a file in the NOMAD UI. That is
    determined solely by `file_extensions`. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        cmd: None | str | Unset
        if isinstance(self.cmd, Unset):
            cmd = UNSET
        else:
            cmd = self.cmd

        default_url: None | str | Unset
        if isinstance(self.default_url, Unset):
            default_url = UNSET
        else:
            default_url = self.default_url

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        display_name: None | str | Unset
        if isinstance(self.display_name, Unset):
            display_name = UNSET
        else:
            display_name = self.display_name

        external_mounts: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.external_mounts, Unset):
            external_mounts = []
            for external_mounts_item_data in self.external_mounts:
                external_mounts_item = external_mounts_item_data.to_dict()
                external_mounts.append(external_mounts_item)

        file_extensions: list[str] | Unset = UNSET
        if not isinstance(self.file_extensions, Unset):
            file_extensions = self.file_extensions

        icon: None | str | Unset
        if isinstance(self.icon, Unset):
            icon = UNSET
        else:
            icon = self.icon

        image: None | str | Unset
        if isinstance(self.image, Unset):
            image = UNSET
        else:
            image = self.image

        image_pull_policy = self.image_pull_policy

        maintainer: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.maintainer, Unset):
            maintainer = []
            for maintainer_item_data in self.maintainer:
                maintainer_item = maintainer_item_data.to_dict()
                maintainer.append(maintainer_item)

        mount_path: None | str | Unset
        if isinstance(self.mount_path, Unset):
            mount_path = UNSET
        else:
            mount_path = self.mount_path

        path_prefix: None | str | Unset
        if isinstance(self.path_prefix, Unset):
            path_prefix = UNSET
        else:
            path_prefix = self.path_prefix

        privileged = self.privileged

        seccomp_unconfined = self.seccomp_unconfined

        short_description: None | str | Unset
        if isinstance(self.short_description, Unset):
            short_description = UNSET
        else:
            short_description = self.short_description

        state: None | str | Unset
        if isinstance(self.state, Unset):
            state = UNSET
        elif isinstance(self.state, str):
            state = self.state
        else:
            state = self.state

        use_gpu = self.use_gpu

        with_path = self.with_path

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
            }
        )
        if cmd is not UNSET:
            field_dict["cmd"] = cmd
        if default_url is not UNSET:
            field_dict["default_url"] = default_url
        if description is not UNSET:
            field_dict["description"] = description
        if display_name is not UNSET:
            field_dict["display_name"] = display_name
        if external_mounts is not UNSET:
            field_dict["external_mounts"] = external_mounts
        if file_extensions is not UNSET:
            field_dict["file_extensions"] = file_extensions
        if icon is not UNSET:
            field_dict["icon"] = icon
        if image is not UNSET:
            field_dict["image"] = image
        if image_pull_policy is not UNSET:
            field_dict["image_pull_policy"] = image_pull_policy
        if maintainer is not UNSET:
            field_dict["maintainer"] = maintainer
        if mount_path is not UNSET:
            field_dict["mount_path"] = mount_path
        if path_prefix is not UNSET:
            field_dict["path_prefix"] = path_prefix
        if privileged is not UNSET:
            field_dict["privileged"] = privileged
        if seccomp_unconfined is not UNSET:
            field_dict["seccomp_unconfined"] = seccomp_unconfined
        if short_description is not UNSET:
            field_dict["short_description"] = short_description
        if state is not UNSET:
            field_dict["state"] = state
        if use_gpu is not UNSET:
            field_dict["use_gpu"] = use_gpu
        if with_path is not UNSET:
            field_dict["with_path"] = with_path

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.north_external_mount import NORTHExternalMount
        from ..models.north_tool_maintainer import NORTHToolMaintainer

        d = dict(src_dict)
        name = d.pop("name")

        def _parse_cmd(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        cmd = _parse_cmd(d.pop("cmd", UNSET))

        def _parse_default_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        default_url = _parse_default_url(d.pop("default_url", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_display_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        display_name = _parse_display_name(d.pop("display_name", UNSET))

        _external_mounts = d.pop("external_mounts", UNSET)
        external_mounts: list[NORTHExternalMount] | Unset = UNSET
        if _external_mounts is not UNSET:
            external_mounts = []
            for external_mounts_item_data in _external_mounts:
                external_mounts_item = NORTHExternalMount.from_dict(
                    external_mounts_item_data
                )

                external_mounts.append(external_mounts_item)

        file_extensions = cast(list[str], d.pop("file_extensions", UNSET))

        def _parse_icon(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        icon = _parse_icon(d.pop("icon", UNSET))

        def _parse_image(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        image = _parse_image(d.pop("image", UNSET))

        image_pull_policy = d.pop("image_pull_policy", UNSET)

        _maintainer = d.pop("maintainer", UNSET)
        maintainer: list[NORTHToolMaintainer] | Unset = UNSET
        if _maintainer is not UNSET:
            maintainer = []
            for maintainer_item_data in _maintainer:
                maintainer_item = NORTHToolMaintainer.from_dict(maintainer_item_data)

                maintainer.append(maintainer_item)

        def _parse_mount_path(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        mount_path = _parse_mount_path(d.pop("mount_path", UNSET))

        def _parse_path_prefix(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        path_prefix = _parse_path_prefix(d.pop("path_prefix", UNSET))

        privileged = d.pop("privileged", UNSET)

        seccomp_unconfined = d.pop("seccomp_unconfined", UNSET)

        def _parse_short_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        short_description = _parse_short_description(d.pop("short_description", UNSET))

        def _parse_state(data: object) -> None | ToolStateEnum | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                state_type_0 = check_tool_state_enum(data)

                return state_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ToolStateEnum | Unset, data)

        state = _parse_state(d.pop("state", UNSET))

        use_gpu = d.pop("use_gpu", UNSET)

        with_path = d.pop("with_path", UNSET)

        tool_model = cls(
            name=name,
            cmd=cmd,
            default_url=default_url,
            description=description,
            display_name=display_name,
            external_mounts=external_mounts,
            file_extensions=file_extensions,
            icon=icon,
            image=image,
            image_pull_policy=image_pull_policy,
            maintainer=maintainer,
            mount_path=mount_path,
            path_prefix=path_prefix,
            privileged=privileged,
            seccomp_unconfined=seccomp_unconfined,
            short_description=short_description,
            state=state,
            use_gpu=use_gpu,
            with_path=with_path,
        )

        tool_model.additional_properties = d
        return tool_model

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
