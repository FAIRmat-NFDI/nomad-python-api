from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.metadata_edit_list_action import MetadataEditListAction


T = TypeVar("T", bound="MetadataEditActions")


@_attrs_define
class MetadataEditActions:
    coauthor_groups: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    coauthors: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    comment: None | str | Unset = UNSET
    datasets: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    description: None | str | Unset = UNSET
    embargo_length: None | str | Unset = UNSET
    entry_create_time: None | str | Unset = UNSET
    """ **NOTE:** Only editable by admin user """
    external_db: None | str | Unset = UNSET
    external_id: None | str | Unset = UNSET
    license_: None | str | Unset = UNSET
    """ **NOTE:** Only editable by admin user """
    main_author: None | str | Unset = UNSET
    """ **NOTE:** Only editable by admin user """
    publish_time: None | str | Unset = UNSET
    """ **NOTE:** Only editable by admin user """
    references: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    reviewer_groups: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    reviewers: list[str] | MetadataEditListAction | None | str | Unset = UNSET
    upload_create_time: None | str | Unset = UNSET
    """ **NOTE:** Only editable by admin user """
    upload_name: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.metadata_edit_list_action import MetadataEditListAction

        coauthor_groups: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.coauthor_groups, Unset):
            coauthor_groups = UNSET
        elif isinstance(self.coauthor_groups, list):
            coauthor_groups = self.coauthor_groups

        elif isinstance(self.coauthor_groups, MetadataEditListAction):
            coauthor_groups = self.coauthor_groups.to_dict()
        else:
            coauthor_groups = self.coauthor_groups

        coauthors: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.coauthors, Unset):
            coauthors = UNSET
        elif isinstance(self.coauthors, list):
            coauthors = self.coauthors

        elif isinstance(self.coauthors, MetadataEditListAction):
            coauthors = self.coauthors.to_dict()
        else:
            coauthors = self.coauthors

        comment: None | str | Unset
        if isinstance(self.comment, Unset):
            comment = UNSET
        else:
            comment = self.comment

        datasets: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.datasets, Unset):
            datasets = UNSET
        elif isinstance(self.datasets, list):
            datasets = self.datasets

        elif isinstance(self.datasets, MetadataEditListAction):
            datasets = self.datasets.to_dict()
        else:
            datasets = self.datasets

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        embargo_length: None | str | Unset
        if isinstance(self.embargo_length, Unset):
            embargo_length = UNSET
        else:
            embargo_length = self.embargo_length

        entry_create_time: None | str | Unset
        if isinstance(self.entry_create_time, Unset):
            entry_create_time = UNSET
        else:
            entry_create_time = self.entry_create_time

        external_db: None | str | Unset
        if isinstance(self.external_db, Unset):
            external_db = UNSET
        else:
            external_db = self.external_db

        external_id: None | str | Unset
        if isinstance(self.external_id, Unset):
            external_id = UNSET
        else:
            external_id = self.external_id

        license_: None | str | Unset
        if isinstance(self.license_, Unset):
            license_ = UNSET
        else:
            license_ = self.license_

        main_author: None | str | Unset
        if isinstance(self.main_author, Unset):
            main_author = UNSET
        else:
            main_author = self.main_author

        publish_time: None | str | Unset
        if isinstance(self.publish_time, Unset):
            publish_time = UNSET
        else:
            publish_time = self.publish_time

        references: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.references, Unset):
            references = UNSET
        elif isinstance(self.references, list):
            references = self.references

        elif isinstance(self.references, MetadataEditListAction):
            references = self.references.to_dict()
        else:
            references = self.references

        reviewer_groups: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.reviewer_groups, Unset):
            reviewer_groups = UNSET
        elif isinstance(self.reviewer_groups, list):
            reviewer_groups = self.reviewer_groups

        elif isinstance(self.reviewer_groups, MetadataEditListAction):
            reviewer_groups = self.reviewer_groups.to_dict()
        else:
            reviewer_groups = self.reviewer_groups

        reviewers: dict[str, Any] | list[str] | None | str | Unset
        if isinstance(self.reviewers, Unset):
            reviewers = UNSET
        elif isinstance(self.reviewers, list):
            reviewers = self.reviewers

        elif isinstance(self.reviewers, MetadataEditListAction):
            reviewers = self.reviewers.to_dict()
        else:
            reviewers = self.reviewers

        upload_create_time: None | str | Unset
        if isinstance(self.upload_create_time, Unset):
            upload_create_time = UNSET
        else:
            upload_create_time = self.upload_create_time

        upload_name: None | str | Unset
        if isinstance(self.upload_name, Unset):
            upload_name = UNSET
        else:
            upload_name = self.upload_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if coauthor_groups is not UNSET:
            field_dict["coauthor_groups"] = coauthor_groups
        if coauthors is not UNSET:
            field_dict["coauthors"] = coauthors
        if comment is not UNSET:
            field_dict["comment"] = comment
        if datasets is not UNSET:
            field_dict["datasets"] = datasets
        if description is not UNSET:
            field_dict["description"] = description
        if embargo_length is not UNSET:
            field_dict["embargo_length"] = embargo_length
        if entry_create_time is not UNSET:
            field_dict["entry_create_time"] = entry_create_time
        if external_db is not UNSET:
            field_dict["external_db"] = external_db
        if external_id is not UNSET:
            field_dict["external_id"] = external_id
        if license_ is not UNSET:
            field_dict["license"] = license_
        if main_author is not UNSET:
            field_dict["main_author"] = main_author
        if publish_time is not UNSET:
            field_dict["publish_time"] = publish_time
        if references is not UNSET:
            field_dict["references"] = references
        if reviewer_groups is not UNSET:
            field_dict["reviewer_groups"] = reviewer_groups
        if reviewers is not UNSET:
            field_dict["reviewers"] = reviewers
        if upload_create_time is not UNSET:
            field_dict["upload_create_time"] = upload_create_time
        if upload_name is not UNSET:
            field_dict["upload_name"] = upload_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.metadata_edit_list_action import MetadataEditListAction

        d = dict(src_dict)

        def _parse_coauthor_groups(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthor_groups_type_1 = cast(list[str], data)

                return coauthor_groups_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                coauthor_groups_type_2 = MetadataEditListAction.from_dict(data)

                return coauthor_groups_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        coauthor_groups = _parse_coauthor_groups(d.pop("coauthor_groups", UNSET))

        def _parse_coauthors(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthors_type_1 = cast(list[str], data)

                return coauthors_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                coauthors_type_2 = MetadataEditListAction.from_dict(data)

                return coauthors_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        coauthors = _parse_coauthors(d.pop("coauthors", UNSET))

        def _parse_comment(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        comment = _parse_comment(d.pop("comment", UNSET))

        def _parse_datasets(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                datasets_type_1 = cast(list[str], data)

                return datasets_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                datasets_type_2 = MetadataEditListAction.from_dict(data)

                return datasets_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        datasets = _parse_datasets(d.pop("datasets", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_embargo_length(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        embargo_length = _parse_embargo_length(d.pop("embargo_length", UNSET))

        def _parse_entry_create_time(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entry_create_time = _parse_entry_create_time(d.pop("entry_create_time", UNSET))

        def _parse_external_db(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        external_db = _parse_external_db(d.pop("external_db", UNSET))

        def _parse_external_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        external_id = _parse_external_id(d.pop("external_id", UNSET))

        def _parse_license_(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        license_ = _parse_license_(d.pop("license", UNSET))

        def _parse_main_author(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        main_author = _parse_main_author(d.pop("main_author", UNSET))

        def _parse_publish_time(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        publish_time = _parse_publish_time(d.pop("publish_time", UNSET))

        def _parse_references(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                references_type_1 = cast(list[str], data)

                return references_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                references_type_2 = MetadataEditListAction.from_dict(data)

                return references_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        references = _parse_references(d.pop("references", UNSET))

        def _parse_reviewer_groups(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewer_groups_type_1 = cast(list[str], data)

                return reviewer_groups_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                reviewer_groups_type_2 = MetadataEditListAction.from_dict(data)

                return reviewer_groups_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        reviewer_groups = _parse_reviewer_groups(d.pop("reviewer_groups", UNSET))

        def _parse_reviewers(
            data: object,
        ) -> list[str] | MetadataEditListAction | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewers_type_1 = cast(list[str], data)

                return reviewers_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                reviewers_type_2 = MetadataEditListAction.from_dict(data)

                return reviewers_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | MetadataEditListAction | None | str | Unset, data)

        reviewers = _parse_reviewers(d.pop("reviewers", UNSET))

        def _parse_upload_create_time(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_create_time = _parse_upload_create_time(
            d.pop("upload_create_time", UNSET)
        )

        def _parse_upload_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_name = _parse_upload_name(d.pop("upload_name", UNSET))

        metadata_edit_actions = cls(
            coauthor_groups=coauthor_groups,
            coauthors=coauthors,
            comment=comment,
            datasets=datasets,
            description=description,
            embargo_length=embargo_length,
            entry_create_time=entry_create_time,
            external_db=external_db,
            external_id=external_id,
            license_=license_,
            main_author=main_author,
            publish_time=publish_time,
            references=references,
            reviewer_groups=reviewer_groups,
            reviewers=reviewers,
            upload_create_time=upload_create_time,
            upload_name=upload_name,
        )

        metadata_edit_actions.additional_properties = d
        return metadata_edit_actions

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
