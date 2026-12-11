from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.doi import DOI
    from ..models.included_entries import IncludedEntries


T = TypeVar("T", bound="UploadProcData")


@_attrs_define
class UploadProcData:
    embargo_length: int
    """ The length of the requested embargo, in months. 0 if no embargo is requested. """
    errors: list[str]
    """ A list of error messages that occurred during the last processing """
    license_: str
    """ The license under which this upload is distributed. """
    process_running: bool
    """ If a process is running """
    upload_id: str
    """ The unique id for the upload. """
    warnings: list[str]
    """ A list of warning messages that occurred during the last processing """
    with_embargo: bool
    """ If the upload has an embargo set (embargo_length not equal to zero). """
    coauthor_groups: list[str] | None | Unset = UNSET
    """ A list of upload coauthor groups. """
    coauthors: list[str] | None | Unset = UNSET
    """ A list of upload coauthors. """
    complete_time: datetime.datetime | None | Unset = UNSET
    """ Date and time of the completion of the last process """
    current_process: None | str | Unset = UNSET
    """ Name of the current or last completed process """
    description: None | str | Unset = UNSET
    """ Further information about the upload. """
    doi: DOI | None | Unset = UNSET
    """ The DOI assigned to this upload. """
    entries: int | Unset = 0
    """ The number of identified entries in this upload. """
    included_entries: IncludedEntries | None | Unset = UNSET
    """ Entries included from other uploads. """
    last_status_message: None | str | Unset = UNSET
    """ A short, human readable message from the current process, with information about what the current process is
    doing, or information about the completion (successful or not) of the last process, if no process is currently
    running. """
    main_author: None | str | Unset = UNSET
    """ The main author of the upload. """
    process_status: str | Unset = "READY"
    """ The status of the current or last completed process """
    publish_time: datetime.datetime | None | Unset = UNSET
    """ Date and time of publication, if the upload has been published. """
    published: bool | Unset = False
    """ If this upload is already published. """
    published_to: list[str] | None | Unset = UNSET
    """ A list of other NOMAD deployments that this upload was uploaded to already. """
    reviewer_groups: list[str] | None | Unset = UNSET
    """ A list of upload reviewer groups. """
    reviewers: list[str] | None | Unset = UNSET
    """ A list of upload reviewers. """
    upload_create_time: datetime.datetime | None | Unset = UNSET
    """ Date and time of the creation of the upload. """
    upload_files_server_path: None | str | Unset = UNSET
    """ The path to the uploads files on the server. """
    upload_name: None | str | Unset = UNSET
    """ The name of the upload. This can be provided during upload using the `upload_name` query parameter. """
    viewer_groups: list[str] | None | Unset = UNSET
    """ All viewer groups (coauthor groups, reviewer groups). """
    viewers: list[str] | None | Unset = UNSET
    """ All viewer users (main author, upload coauthors, and reviewers) """
    writer_groups: list[str] | None | Unset = UNSET
    """ All writer groups (coauthor groups). """
    writers: list[str] | None | Unset = UNSET
    """ All writer users (main author, upload coauthors). """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.doi import DOI
        from ..models.included_entries import IncludedEntries

        embargo_length = self.embargo_length

        errors = self.errors

        license_ = self.license_

        process_running = self.process_running

        upload_id = self.upload_id

        warnings = self.warnings

        with_embargo = self.with_embargo

        coauthor_groups: list[str] | None | Unset
        if isinstance(self.coauthor_groups, Unset):
            coauthor_groups = UNSET
        elif isinstance(self.coauthor_groups, list):
            coauthor_groups = self.coauthor_groups

        else:
            coauthor_groups = self.coauthor_groups

        coauthors: list[str] | None | Unset
        if isinstance(self.coauthors, Unset):
            coauthors = UNSET
        elif isinstance(self.coauthors, list):
            coauthors = self.coauthors

        else:
            coauthors = self.coauthors

        complete_time: None | str | Unset
        if isinstance(self.complete_time, Unset):
            complete_time = UNSET
        elif isinstance(self.complete_time, datetime.datetime):
            complete_time = self.complete_time.isoformat()
        else:
            complete_time = self.complete_time

        current_process: None | str | Unset
        if isinstance(self.current_process, Unset):
            current_process = UNSET
        else:
            current_process = self.current_process

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        doi: dict[str, Any] | None | Unset
        if isinstance(self.doi, Unset):
            doi = UNSET
        elif isinstance(self.doi, DOI):
            doi = self.doi.to_dict()
        else:
            doi = self.doi

        entries = self.entries

        included_entries: dict[str, Any] | None | Unset
        if isinstance(self.included_entries, Unset):
            included_entries = UNSET
        elif isinstance(self.included_entries, IncludedEntries):
            included_entries = self.included_entries.to_dict()
        else:
            included_entries = self.included_entries

        last_status_message: None | str | Unset
        if isinstance(self.last_status_message, Unset):
            last_status_message = UNSET
        else:
            last_status_message = self.last_status_message

        main_author: None | str | Unset
        if isinstance(self.main_author, Unset):
            main_author = UNSET
        else:
            main_author = self.main_author

        process_status = self.process_status

        publish_time: None | str | Unset
        if isinstance(self.publish_time, Unset):
            publish_time = UNSET
        elif isinstance(self.publish_time, datetime.datetime):
            publish_time = self.publish_time.isoformat()
        else:
            publish_time = self.publish_time

        published = self.published

        published_to: list[str] | None | Unset
        if isinstance(self.published_to, Unset):
            published_to = UNSET
        elif isinstance(self.published_to, list):
            published_to = self.published_to

        else:
            published_to = self.published_to

        reviewer_groups: list[str] | None | Unset
        if isinstance(self.reviewer_groups, Unset):
            reviewer_groups = UNSET
        elif isinstance(self.reviewer_groups, list):
            reviewer_groups = self.reviewer_groups

        else:
            reviewer_groups = self.reviewer_groups

        reviewers: list[str] | None | Unset
        if isinstance(self.reviewers, Unset):
            reviewers = UNSET
        elif isinstance(self.reviewers, list):
            reviewers = self.reviewers

        else:
            reviewers = self.reviewers

        upload_create_time: None | str | Unset
        if isinstance(self.upload_create_time, Unset):
            upload_create_time = UNSET
        elif isinstance(self.upload_create_time, datetime.datetime):
            upload_create_time = self.upload_create_time.isoformat()
        else:
            upload_create_time = self.upload_create_time

        upload_files_server_path: None | str | Unset
        if isinstance(self.upload_files_server_path, Unset):
            upload_files_server_path = UNSET
        else:
            upload_files_server_path = self.upload_files_server_path

        upload_name: None | str | Unset
        if isinstance(self.upload_name, Unset):
            upload_name = UNSET
        else:
            upload_name = self.upload_name

        viewer_groups: list[str] | None | Unset
        if isinstance(self.viewer_groups, Unset):
            viewer_groups = UNSET
        elif isinstance(self.viewer_groups, list):
            viewer_groups = self.viewer_groups

        else:
            viewer_groups = self.viewer_groups

        viewers: list[str] | None | Unset
        if isinstance(self.viewers, Unset):
            viewers = UNSET
        elif isinstance(self.viewers, list):
            viewers = self.viewers

        else:
            viewers = self.viewers

        writer_groups: list[str] | None | Unset
        if isinstance(self.writer_groups, Unset):
            writer_groups = UNSET
        elif isinstance(self.writer_groups, list):
            writer_groups = self.writer_groups

        else:
            writer_groups = self.writer_groups

        writers: list[str] | None | Unset
        if isinstance(self.writers, Unset):
            writers = UNSET
        elif isinstance(self.writers, list):
            writers = self.writers

        else:
            writers = self.writers

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "embargo_length": embargo_length,
                "errors": errors,
                "license": license_,
                "process_running": process_running,
                "upload_id": upload_id,
                "warnings": warnings,
                "with_embargo": with_embargo,
            }
        )
        if coauthor_groups is not UNSET:
            field_dict["coauthor_groups"] = coauthor_groups
        if coauthors is not UNSET:
            field_dict["coauthors"] = coauthors
        if complete_time is not UNSET:
            field_dict["complete_time"] = complete_time
        if current_process is not UNSET:
            field_dict["current_process"] = current_process
        if description is not UNSET:
            field_dict["description"] = description
        if doi is not UNSET:
            field_dict["doi"] = doi
        if entries is not UNSET:
            field_dict["entries"] = entries
        if included_entries is not UNSET:
            field_dict["included_entries"] = included_entries
        if last_status_message is not UNSET:
            field_dict["last_status_message"] = last_status_message
        if main_author is not UNSET:
            field_dict["main_author"] = main_author
        if process_status is not UNSET:
            field_dict["process_status"] = process_status
        if publish_time is not UNSET:
            field_dict["publish_time"] = publish_time
        if published is not UNSET:
            field_dict["published"] = published
        if published_to is not UNSET:
            field_dict["published_to"] = published_to
        if reviewer_groups is not UNSET:
            field_dict["reviewer_groups"] = reviewer_groups
        if reviewers is not UNSET:
            field_dict["reviewers"] = reviewers
        if upload_create_time is not UNSET:
            field_dict["upload_create_time"] = upload_create_time
        if upload_files_server_path is not UNSET:
            field_dict["upload_files_server_path"] = upload_files_server_path
        if upload_name is not UNSET:
            field_dict["upload_name"] = upload_name
        if viewer_groups is not UNSET:
            field_dict["viewer_groups"] = viewer_groups
        if viewers is not UNSET:
            field_dict["viewers"] = viewers
        if writer_groups is not UNSET:
            field_dict["writer_groups"] = writer_groups
        if writers is not UNSET:
            field_dict["writers"] = writers

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.doi import DOI
        from ..models.included_entries import IncludedEntries

        d = dict(src_dict)
        embargo_length = d.pop("embargo_length")

        errors = cast(list[str], d.pop("errors"))

        license_ = d.pop("license")

        process_running = d.pop("process_running")

        upload_id = d.pop("upload_id")

        warnings = cast(list[str], d.pop("warnings"))

        with_embargo = d.pop("with_embargo")

        def _parse_coauthor_groups(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthor_groups_type_0 = cast(list[str], data)

                return coauthor_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        coauthor_groups = _parse_coauthor_groups(d.pop("coauthor_groups", UNSET))

        def _parse_coauthors(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthors_type_0 = cast(list[str], data)

                return coauthors_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        coauthors = _parse_coauthors(d.pop("coauthors", UNSET))

        def _parse_complete_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                complete_time_type_0 = isoparse(data)

                return complete_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        complete_time = _parse_complete_time(d.pop("complete_time", UNSET))

        def _parse_current_process(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        current_process = _parse_current_process(d.pop("current_process", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_doi(data: object) -> DOI | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                doi_type_0 = DOI.from_dict(data)

                return doi_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DOI | None | Unset, data)

        doi = _parse_doi(d.pop("doi", UNSET))

        entries = d.pop("entries", UNSET)

        def _parse_included_entries(data: object) -> IncludedEntries | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                included_entries_type_0 = IncludedEntries.from_dict(data)

                return included_entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(IncludedEntries | None | Unset, data)

        included_entries = _parse_included_entries(d.pop("included_entries", UNSET))

        def _parse_last_status_message(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        last_status_message = _parse_last_status_message(
            d.pop("last_status_message", UNSET)
        )

        def _parse_main_author(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        main_author = _parse_main_author(d.pop("main_author", UNSET))

        process_status = d.pop("process_status", UNSET)

        def _parse_publish_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                publish_time_type_0 = isoparse(data)

                return publish_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        publish_time = _parse_publish_time(d.pop("publish_time", UNSET))

        published = d.pop("published", UNSET)

        def _parse_published_to(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                published_to_type_0 = cast(list[str], data)

                return published_to_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        published_to = _parse_published_to(d.pop("published_to", UNSET))

        def _parse_reviewer_groups(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewer_groups_type_0 = cast(list[str], data)

                return reviewer_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        reviewer_groups = _parse_reviewer_groups(d.pop("reviewer_groups", UNSET))

        def _parse_reviewers(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewers_type_0 = cast(list[str], data)

                return reviewers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        reviewers = _parse_reviewers(d.pop("reviewers", UNSET))

        def _parse_upload_create_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                upload_create_time_type_0 = isoparse(data)

                return upload_create_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        upload_create_time = _parse_upload_create_time(
            d.pop("upload_create_time", UNSET)
        )

        def _parse_upload_files_server_path(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_files_server_path = _parse_upload_files_server_path(
            d.pop("upload_files_server_path", UNSET)
        )

        def _parse_upload_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_name = _parse_upload_name(d.pop("upload_name", UNSET))

        def _parse_viewer_groups(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                viewer_groups_type_0 = cast(list[str], data)

                return viewer_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        viewer_groups = _parse_viewer_groups(d.pop("viewer_groups", UNSET))

        def _parse_viewers(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                viewers_type_0 = cast(list[str], data)

                return viewers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        viewers = _parse_viewers(d.pop("viewers", UNSET))

        def _parse_writer_groups(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                writer_groups_type_0 = cast(list[str], data)

                return writer_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        writer_groups = _parse_writer_groups(d.pop("writer_groups", UNSET))

        def _parse_writers(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                writers_type_0 = cast(list[str], data)

                return writers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        writers = _parse_writers(d.pop("writers", UNSET))

        upload_proc_data = cls(
            embargo_length=embargo_length,
            errors=errors,
            license_=license_,
            process_running=process_running,
            upload_id=upload_id,
            warnings=warnings,
            with_embargo=with_embargo,
            coauthor_groups=coauthor_groups,
            coauthors=coauthors,
            complete_time=complete_time,
            current_process=current_process,
            description=description,
            doi=doi,
            entries=entries,
            included_entries=included_entries,
            last_status_message=last_status_message,
            main_author=main_author,
            process_status=process_status,
            publish_time=publish_time,
            published=published,
            published_to=published_to,
            reviewer_groups=reviewer_groups,
            reviewers=reviewers,
            upload_create_time=upload_create_time,
            upload_files_server_path=upload_files_server_path,
            upload_name=upload_name,
            viewer_groups=viewer_groups,
            viewers=viewers,
            writer_groups=writer_groups,
            writers=writers,
        )

        upload_proc_data.additional_properties = d
        return upload_proc_data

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
