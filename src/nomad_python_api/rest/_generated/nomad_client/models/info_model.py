from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.code_info_model import CodeInfoModel
    from ..models.info_model_git_type_0 import InfoModelGitType0
    from ..models.info_model_plugin_entry_points_type_0_item import (
        InfoModelPluginEntryPointsType0Item,
    )
    from ..models.info_model_search_quantities_type_0 import (
        InfoModelSearchQuantitiesType0,
    )
    from ..models.plugin_package import PluginPackage
    from ..models.statistics_model import StatisticsModel


T = TypeVar("T", bound="InfoModel")


@_attrs_define
class InfoModel:
    codes: list[CodeInfoModel]
    deployment: str
    metainfo_packages: list[str]
    normalizers: list[str]
    oasis: bool
    parsers: list[str]
    version: str
    collect_time: datetime.datetime | None | Unset = UNSET
    """ When the cached server statistics were last collected. """
    git: InfoModelGitType0 | None | Unset = UNSET
    """ A deprecated field that always contains an empty value to retain some compatibility
    with older GUIs. """
    plugin_entry_points: list[InfoModelPluginEntryPointsType0Item] | None | Unset = (
        UNSET
    )
    """ List of plugin entry points that are activated in this deployment. """
    plugin_packages: list[PluginPackage] | None | Unset = UNSET
    """ List of plugin packages that are installed in this deployment. """
    search_quantities: InfoModelSearchQuantitiesType0 | None | Unset = UNSET
    statistics: None | StatisticsModel | Unset = UNSET
    """ General NOMAD statistics """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.info_model_git_type_0 import InfoModelGitType0
        from ..models.info_model_search_quantities_type_0 import (
            InfoModelSearchQuantitiesType0,
        )
        from ..models.statistics_model import StatisticsModel

        codes = []
        for codes_item_data in self.codes:
            codes_item = codes_item_data.to_dict()
            codes.append(codes_item)

        deployment = self.deployment

        metainfo_packages = self.metainfo_packages

        normalizers = self.normalizers

        oasis = self.oasis

        parsers = self.parsers

        version = self.version

        collect_time: None | str | Unset
        if isinstance(self.collect_time, Unset):
            collect_time = UNSET
        elif isinstance(self.collect_time, datetime.datetime):
            collect_time = self.collect_time.isoformat()
        else:
            collect_time = self.collect_time

        git: dict[str, Any] | None | Unset
        if isinstance(self.git, Unset):
            git = UNSET
        elif isinstance(self.git, InfoModelGitType0):
            git = self.git.to_dict()
        else:
            git = self.git

        plugin_entry_points: list[dict[str, Any]] | None | Unset
        if isinstance(self.plugin_entry_points, Unset):
            plugin_entry_points = UNSET
        elif isinstance(self.plugin_entry_points, list):
            plugin_entry_points = []
            for plugin_entry_points_type_0_item_data in self.plugin_entry_points:
                plugin_entry_points_type_0_item = (
                    plugin_entry_points_type_0_item_data.to_dict()
                )
                plugin_entry_points.append(plugin_entry_points_type_0_item)

        else:
            plugin_entry_points = self.plugin_entry_points

        plugin_packages: list[dict[str, Any]] | None | Unset
        if isinstance(self.plugin_packages, Unset):
            plugin_packages = UNSET
        elif isinstance(self.plugin_packages, list):
            plugin_packages = []
            for plugin_packages_type_0_item_data in self.plugin_packages:
                plugin_packages_type_0_item = plugin_packages_type_0_item_data.to_dict()
                plugin_packages.append(plugin_packages_type_0_item)

        else:
            plugin_packages = self.plugin_packages

        search_quantities: dict[str, Any] | None | Unset
        if isinstance(self.search_quantities, Unset):
            search_quantities = UNSET
        elif isinstance(self.search_quantities, InfoModelSearchQuantitiesType0):
            search_quantities = self.search_quantities.to_dict()
        else:
            search_quantities = self.search_quantities

        statistics: dict[str, Any] | None | Unset
        if isinstance(self.statistics, Unset):
            statistics = UNSET
        elif isinstance(self.statistics, StatisticsModel):
            statistics = self.statistics.to_dict()
        else:
            statistics = self.statistics

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "codes": codes,
                "deployment": deployment,
                "metainfo_packages": metainfo_packages,
                "normalizers": normalizers,
                "oasis": oasis,
                "parsers": parsers,
                "version": version,
            }
        )
        if collect_time is not UNSET:
            field_dict["collect_time"] = collect_time
        if git is not UNSET:
            field_dict["git"] = git
        if plugin_entry_points is not UNSET:
            field_dict["plugin_entry_points"] = plugin_entry_points
        if plugin_packages is not UNSET:
            field_dict["plugin_packages"] = plugin_packages
        if search_quantities is not UNSET:
            field_dict["search_quantities"] = search_quantities
        if statistics is not UNSET:
            field_dict["statistics"] = statistics

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.code_info_model import CodeInfoModel
        from ..models.info_model_git_type_0 import InfoModelGitType0
        from ..models.info_model_plugin_entry_points_type_0_item import (
            InfoModelPluginEntryPointsType0Item,
        )
        from ..models.info_model_search_quantities_type_0 import (
            InfoModelSearchQuantitiesType0,
        )
        from ..models.plugin_package import PluginPackage
        from ..models.statistics_model import StatisticsModel

        d = dict(src_dict)
        codes = []
        _codes = d.pop("codes")
        for codes_item_data in _codes:
            codes_item = CodeInfoModel.from_dict(codes_item_data)

            codes.append(codes_item)

        deployment = d.pop("deployment")

        metainfo_packages = cast(list[str], d.pop("metainfo_packages"))

        normalizers = cast(list[str], d.pop("normalizers"))

        oasis = d.pop("oasis")

        parsers = cast(list[str], d.pop("parsers"))

        version = d.pop("version")

        def _parse_collect_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                collect_time_type_0 = isoparse(data)

                return collect_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        collect_time = _parse_collect_time(d.pop("collect_time", UNSET))

        def _parse_git(data: object) -> InfoModelGitType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                git_type_0 = InfoModelGitType0.from_dict(data)

                return git_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(InfoModelGitType0 | None | Unset, data)

        git = _parse_git(d.pop("git", UNSET))

        def _parse_plugin_entry_points(
            data: object,
        ) -> list[InfoModelPluginEntryPointsType0Item] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                plugin_entry_points_type_0 = []
                _plugin_entry_points_type_0 = data
                for plugin_entry_points_type_0_item_data in _plugin_entry_points_type_0:
                    plugin_entry_points_type_0_item = (
                        InfoModelPluginEntryPointsType0Item.from_dict(
                            plugin_entry_points_type_0_item_data
                        )
                    )

                    plugin_entry_points_type_0.append(plugin_entry_points_type_0_item)

                return plugin_entry_points_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[InfoModelPluginEntryPointsType0Item] | None | Unset, data)

        plugin_entry_points = _parse_plugin_entry_points(
            d.pop("plugin_entry_points", UNSET)
        )

        def _parse_plugin_packages(data: object) -> list[PluginPackage] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                plugin_packages_type_0 = []
                _plugin_packages_type_0 = data
                for plugin_packages_type_0_item_data in _plugin_packages_type_0:
                    plugin_packages_type_0_item = PluginPackage.from_dict(
                        plugin_packages_type_0_item_data
                    )

                    plugin_packages_type_0.append(plugin_packages_type_0_item)

                return plugin_packages_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[PluginPackage] | None | Unset, data)

        plugin_packages = _parse_plugin_packages(d.pop("plugin_packages", UNSET))

        def _parse_search_quantities(
            data: object,
        ) -> InfoModelSearchQuantitiesType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                search_quantities_type_0 = InfoModelSearchQuantitiesType0.from_dict(
                    data
                )

                return search_quantities_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(InfoModelSearchQuantitiesType0 | None | Unset, data)

        search_quantities = _parse_search_quantities(d.pop("search_quantities", UNSET))

        def _parse_statistics(data: object) -> None | StatisticsModel | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                statistics_type_0 = StatisticsModel.from_dict(data)

                return statistics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | StatisticsModel | Unset, data)

        statistics = _parse_statistics(d.pop("statistics", UNSET))

        info_model = cls(
            codes=codes,
            deployment=deployment,
            metainfo_packages=metainfo_packages,
            normalizers=normalizers,
            oasis=oasis,
            parsers=parsers,
            version=version,
            collect_time=collect_time,
            git=git,
            plugin_entry_points=plugin_entry_points,
            plugin_packages=plugin_packages,
            search_quantities=search_quantities,
            statistics=statistics,
        )

        info_model.additional_properties = d
        return info_model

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
