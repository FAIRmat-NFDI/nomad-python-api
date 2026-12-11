from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Files")


@_attrs_define
class Files:
    """Configures the download of files."""

    compress: bool | None | Unset = False
    """ By default the returned zip file is not compressed. This allows to enable compression.
    Compression will reduce the rate at which data is provided, often below
    the rate of the compression. Therefore, compression is only sensible if the
    network connection is limited. """
    glob_pattern: None | str | Unset = UNSET
    """ An optional *glob* (or unix style path) pattern that is used to filter the
    returned files. Only files matching the pattern are returned. The pattern is only
    applied to the end of the full path. Internally
    [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used. """
    include_files: list[str] | None | Unset = UNSET
    """ Optional list of file names. Only files with these names are included in the
    results. This will overwrite any given glob or re pattern. """
    re_pattern: None | str | Unset = UNSET
    """ An optional regexp that is used to filter the returned files. Only files matching
    the pattern are returned. The pattern is applied in search mode to the full
    path of the files. With `$` and `^` you can control if you want to match the
    whole path.

    A re pattern will replace a given glob pattern. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        compress: bool | None | Unset
        if isinstance(self.compress, Unset):
            compress = UNSET
        else:
            compress = self.compress

        glob_pattern: None | str | Unset
        if isinstance(self.glob_pattern, Unset):
            glob_pattern = UNSET
        else:
            glob_pattern = self.glob_pattern

        include_files: list[str] | None | Unset
        if isinstance(self.include_files, Unset):
            include_files = UNSET
        elif isinstance(self.include_files, list):
            include_files = self.include_files

        else:
            include_files = self.include_files

        re_pattern: None | str | Unset
        if isinstance(self.re_pattern, Unset):
            re_pattern = UNSET
        else:
            re_pattern = self.re_pattern

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if compress is not UNSET:
            field_dict["compress"] = compress
        if glob_pattern is not UNSET:
            field_dict["glob_pattern"] = glob_pattern
        if include_files is not UNSET:
            field_dict["include_files"] = include_files
        if re_pattern is not UNSET:
            field_dict["re_pattern"] = re_pattern

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_compress(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        compress = _parse_compress(d.pop("compress", UNSET))

        def _parse_glob_pattern(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        glob_pattern = _parse_glob_pattern(d.pop("glob_pattern", UNSET))

        def _parse_include_files(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                include_files_type_0 = cast(list[str], data)

                return include_files_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        include_files = _parse_include_files(d.pop("include_files", UNSET))

        def _parse_re_pattern(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        re_pattern = _parse_re_pattern(d.pop("re_pattern", UNSET))

        files = cls(
            compress=compress,
            glob_pattern=glob_pattern,
            include_files=include_files,
            re_pattern=re_pattern,
        )

        files.additional_properties = d
        return files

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
