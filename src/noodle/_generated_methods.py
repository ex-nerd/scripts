# Auto-generated from OpenAPI spec. Do not edit by hand.
from typing import Any

from noodle import _generated_models as models


class _GeneratedEndpointsMixin:
    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        **kwargs: Any,
    ) -> Any:
        raise NotImplementedError

    def get_activities(
        self,
        album_id: str,
        asset_id: str | None = None,
        level: models.ReactionLevel | None = None,
        type_: models.ReactionType | None = None,
        user_id: str | None = None,
        **kwargs: Any,
    ) -> list[models.ActivityResponseDto]:
        """List all activities"""
        _params: dict[str, Any] = {}
        _params["albumId"] = album_id
        if asset_id is not None:
            _params["assetId"] = asset_id
        if level is not None:
            _params["level"] = level
        if type_ is not None:
            _params["type"] = type_
        if user_id is not None:
            _params["userId"] = user_id
        return self._request("GET", "/activities", params=_params, **kwargs)

    def create_activity(
        self, body: models.ActivityCreateDto, **kwargs: Any
    ) -> models.ActivityResponseDto:
        """Create an activity"""
        return self._request("POST", "/activities", json=body, **kwargs)

    def get_activity_statistics(
        self, album_id: str, asset_id: str | None = None, **kwargs: Any
    ) -> models.ActivityStatisticsResponseDto:
        """Retrieve activity statistics"""
        _params: dict[str, Any] = {}
        _params["albumId"] = album_id
        if asset_id is not None:
            _params["assetId"] = asset_id
        return self._request("GET", "/activities/statistics", params=_params, **kwargs)

    def delete_activity(self, id_: str, **kwargs: Any) -> None:
        """Delete an activity"""
        return self._request("DELETE", f"/activities/{id_}", **kwargs)

    def unlink_all_o_auth_accounts_admin(self, **kwargs: Any) -> None:
        """Unlink all OAuth accounts"""
        return self._request("POST", "/admin/auth/unlink-all", **kwargs)

    def get_admin_config(self, **kwargs: Any) -> models.AdminConfigDto:
        """Get the admin configuration"""
        return self._request("GET", "/admin/config", **kwargs)

    def update_admin_config(
        self, body: models.AdminConfigDto, **kwargs: Any
    ) -> models.AdminConfigDto:
        """Update the system configuration"""
        return self._request("PUT", "/admin/config", json=body, **kwargs)

    def get_admin_config_defaults(self, **kwargs: Any) -> models.AdminConfigDto:
        """Get the system configuration defaults"""
        return self._request("GET", "/admin/config/defaults", **kwargs)

    def list_database_backups(
        self, **kwargs: Any
    ) -> models.DatabaseBackupListResponseDto:
        """List database backups"""
        return self._request("GET", "/admin/database-backups", **kwargs)

    def delete_database_backup(
        self, body: models.DatabaseBackupDeleteDto, **kwargs: Any
    ) -> Any:
        """Delete database backup"""
        return self._request("DELETE", "/admin/database-backups", json=body, **kwargs)

    def start_database_restore_flow(self, **kwargs: Any) -> Any:
        """Start database backup restore flow"""
        return self._request("POST", "/admin/database-backups/start-restore", **kwargs)

    def upload_database_backup(self, **kwargs: Any) -> Any:
        """Upload database backup"""
        return self._request("POST", "/admin/database-backups/upload", **kwargs)

    def download_database_backup(self, filename: str, **kwargs: Any) -> Any:
        """Download database backup"""
        return self._request("GET", f"/admin/database-backups/{filename}", **kwargs)

    def run_face_repair(
        self, body: models.FaceRepairRequestDto, **kwargs: Any
    ) -> models.FaceRepairResponseDto:
        """Run face re-attribution repair"""
        return self._request("POST", "/admin/face-repair", json=body, **kwargs)

    def get_face_repair_declines(
        self, **kwargs: Any
    ) -> models.FaceRepairDeclineListDto:
        """List face-repair declines"""
        return self._request("GET", "/admin/face-repair/decline", **kwargs)

    def decline_face_repair(
        self, body: models.FaceRepairDeclineRequestDto, **kwargs: Any
    ) -> models.FaceRepairDeclineCreatedDto:
        """Decline flagged faces / dismiss flagged persons"""
        return self._request("POST", "/admin/face-repair/decline", json=body, **kwargs)

    def remove_face_repair_declines(
        self, body: models.FaceRepairDeclineRemoveRequestDto, **kwargs: Any
    ) -> models.FaceRepairDeclineRemovedDto:
        """Remove face-repair declines"""
        return self._request(
            "DELETE", "/admin/face-repair/decline", json=body, **kwargs
        )

    def get_face_repair_face_preview(self, asset_face_id: str, **kwargs: Any) -> Any:
        """Get an admin face-repair source photo"""
        return self._request(
            "GET", f"/admin/face-repair/faces/{asset_face_id}/preview", **kwargs
        )

    def get_face_repair_face_thumbnail(self, asset_face_id: str, **kwargs: Any) -> Any:
        """Get an admin face-repair face thumbnail"""
        return self._request(
            "GET", f"/admin/face-repair/faces/{asset_face_id}/thumbnail", **kwargs
        )

    def get_face_repair_owner_people(
        self,
        owner_id: str,
        page: int | None = None,
        query: str | None = None,
        **kwargs: Any,
    ) -> models.FaceRepairOwnerPeopleResponseDto:
        """Search an owner's people for the move-to-chosen-person picker"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if query is not None:
            _params["query"] = query
        return self._request(
            "GET",
            f"/admin/face-repair/owner/{owner_id}/people",
            params=_params,
            **kwargs,
        )

    def create_face_repair_owner_person(
        self,
        owner_id: str,
        body: models.FaceRepairOwnerPersonCreateRequestDto,
        **kwargs: Any,
    ) -> models.FaceRepairOwnerPersonCreatedResponseDto:
        """Create a person under an owner for the move-to-chosen-person picker"""
        return self._request(
            "POST", f"/admin/face-repair/owner/{owner_id}/people", json=body, **kwargs
        )

    def get_face_repair_person_metadata(
        self, person_id: str, **kwargs: Any
    ) -> models.FaceRepairPersonMetadataResponseDto:
        """Get a person for manual review"""
        return self._request("GET", f"/admin/face-repair/person/{person_id}", **kwargs)

    def get_face_repair_resolutions(
        self, page: int | None = None, size: int | None = None, **kwargs: Any
    ) -> models.FaceRepairResolutionsListDto:
        """List face-repair resolutions (negative verdicts from both engines)"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        return self._request(
            "GET", "/admin/face-repair/resolutions", params=_params, **kwargs
        )

    def remove_face_repair_resolutions(
        self, body: models.FaceRepairResolutionsRemoveRequestDto, **kwargs: Any
    ) -> models.FaceRepairResolutionsRemovedDto:
        """Remove face-repair resolutions (undo)"""
        return self._request(
            "POST", "/admin/face-repair/resolutions/remove", json=body, **kwargs
        )

    def resolve_faces(
        self, body: models.FaceRepairResolveRequestDto, **kwargs: Any
    ) -> models.FaceRepairResolveResponseDto:
        """Resolve reviewed faces"""
        return self._request("POST", "/admin/face-repair/resolve", json=body, **kwargs)

    def trigger_scan(
        self, body: models.FaceRepairScanTriggerRequestDto, **kwargs: Any
    ) -> models.FaceRepairScanTriggerResponseDto:
        """Trigger a face-repair scan"""
        return self._request("POST", "/admin/face-repair/scan", json=body, **kwargs)

    def get_face_repair_scan_defaults(
        self, **kwargs: Any
    ) -> models.FaceRepairScanDefaultsDto:
        """Get effective face-repair scan defaults"""
        return self._request("GET", "/admin/face-repair/scan/defaults", **kwargs)

    def get_latest_scan(self, **kwargs: Any) -> models.FaceRepairScanStatusDto:
        """Get the latest face-repair scan"""
        return self._request("GET", "/admin/face-repair/scan/latest", **kwargs)

    def get_face_repair_person_faces(
        self, person_id: str, **kwargs: Any
    ) -> models.FaceRepairPersonFacesDto:
        """Get a person's flagged faces for review"""
        return self._request(
            "GET", f"/admin/face-repair/scan/person/{person_id}", **kwargs
        )

    def get_face_repair_cluster_faces(
        self,
        person_id: str,
        body: models.FaceRepairClusterFacesRequestDto,
        **kwargs: Any,
    ) -> models.FaceRepairClusterFacesResponseDto:
        """List a person's cluster faces (paginated, excluding the supplied flagged ids)"""
        return self._request(
            "POST",
            f"/admin/face-repair/scan/person/{person_id}/cluster-faces",
            json=body,
            **kwargs,
        )

    def unconfirm_face_repair_faces(
        self, body: models.FaceRepairUnconfirmRequestDto, **kwargs: Any
    ) -> models.FaceRepairResolutionsRemovedDto:
        """Un-confirm human-placed faces so a re-scan may flag them again"""
        return self._request(
            "POST", "/admin/face-repair/unconfirm", json=body, **kwargs
        )

    def get_integrity_report(
        self,
        type_: models.IntegrityReport,
        cursor: str | None = None,
        limit: int | None = None,
        **kwargs: Any,
    ) -> models.IntegrityReportResponseDto:
        """Get integrity report by type"""
        _params: dict[str, Any] = {}
        if cursor is not None:
            _params["cursor"] = cursor
        if limit is not None:
            _params["limit"] = limit
        _params["type"] = type_
        return self._request("GET", "/admin/integrity/report", params=_params, **kwargs)

    def delete_integrity_report(self, id_: str, **kwargs: Any) -> Any:
        """Delete integrity report item"""
        return self._request("DELETE", f"/admin/integrity/report/{id_}", **kwargs)

    def get_integrity_report_file(self, id_: str, **kwargs: Any) -> Any:
        """Download flagged file"""
        return self._request("GET", f"/admin/integrity/report/{id_}/file", **kwargs)

    def get_integrity_report_csv(
        self, type_: models.IntegrityReport, **kwargs: Any
    ) -> Any:
        """Export integrity report by type as CSV"""
        return self._request("GET", f"/admin/integrity/report/{type_}/csv", **kwargs)

    def get_integrity_report_summary(
        self, **kwargs: Any
    ) -> models.IntegrityReportSummaryResponseDto:
        """Get integrity report summary"""
        return self._request("GET", "/admin/integrity/summary", **kwargs)

    def set_maintenance_mode(
        self, body: models.SetMaintenanceModeDto, **kwargs: Any
    ) -> Any:
        """Set maintenance mode"""
        return self._request("POST", "/admin/maintenance", json=body, **kwargs)

    def detect_prior_install(
        self, **kwargs: Any
    ) -> models.MaintenanceDetectInstallResponseDto:
        """Detect existing install"""
        return self._request("GET", "/admin/maintenance/detect-install", **kwargs)

    def maintenance_login(
        self, body: models.MaintenanceLoginDto, **kwargs: Any
    ) -> models.MaintenanceAuthDto:
        """Log into maintenance mode"""
        return self._request("POST", "/admin/maintenance/login", json=body, **kwargs)

    def get_maintenance_status(
        self, **kwargs: Any
    ) -> models.MaintenanceStatusResponseDto:
        """Get maintenance mode status"""
        return self._request("GET", "/admin/maintenance/status", **kwargs)

    def create_notification(
        self, body: models.NotificationCreateDto, **kwargs: Any
    ) -> models.NotificationDto:
        """Create a notification"""
        return self._request("POST", "/admin/notifications", json=body, **kwargs)

    def get_notification_template_admin(
        self, name: str, body: models.TemplateDto, **kwargs: Any
    ) -> models.TemplateResponseDto:
        """Render email template"""
        return self._request(
            "POST", f"/admin/notifications/templates/{name}", json=body, **kwargs
        )

    def send_test_email_admin(
        self, body: models.AdminConfigSmtpDto, **kwargs: Any
    ) -> models.TestEmailResponseDto:
        """Send test email"""
        return self._request(
            "POST", "/admin/notifications/test-email", json=body, **kwargs
        )

    def search_users_admin(
        self, id_: str | None = None, with_deleted: bool | None = None, **kwargs: Any
    ) -> list[models.UserAdminResponseDto]:
        """Search users"""
        _params: dict[str, Any] = {}
        if id_ is not None:
            _params["id"] = id_
        if with_deleted is not None:
            _params["withDeleted"] = "true" if with_deleted else "false"
        return self._request("GET", "/admin/users", params=_params, **kwargs)

    def create_user_admin(
        self, body: models.UserAdminCreateDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Create a user"""
        return self._request("POST", "/admin/users", json=body, **kwargs)

    def get_user_admin(self, id_: str, **kwargs: Any) -> models.UserAdminResponseDto:
        """Retrieve a user"""
        return self._request("GET", f"/admin/users/{id_}", **kwargs)

    def update_user_admin(
        self, id_: str, body: models.UserAdminUpdateDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Update a user"""
        return self._request("PUT", f"/admin/users/{id_}", json=body, **kwargs)

    def delete_user_admin(
        self, id_: str, body: models.UserAdminDeleteDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Delete a user"""
        return self._request("DELETE", f"/admin/users/{id_}", json=body, **kwargs)

    def get_user_calendar_heatmap_admin(
        self,
        id_: str,
        from_: str | None = None,
        to: str | None = None,
        type_: models.CalendarHeatmapType | None = None,
        **kwargs: Any,
    ) -> models.CalendarHeatmapResponseDto:
        """Retrieve calendar heatmap activity"""
        _params: dict[str, Any] = {}
        if from_ is not None:
            _params["from"] = from_
        if to is not None:
            _params["to"] = to
        if type_ is not None:
            _params["type"] = type_
        return self._request(
            "GET", f"/admin/users/{id_}/calendar-heatmap", params=_params, **kwargs
        )

    def get_library_manifest(
        self, id_: str, cursor: str | None = None, **kwargs: Any
    ) -> models.LibraryManifestResponseDto:
        """Export a user library manifest"""
        _params: dict[str, Any] = {}
        if cursor is not None:
            _params["cursor"] = cursor
        return self._request(
            "GET", f"/admin/users/{id_}/library-manifest", params=_params, **kwargs
        )

    def get_user_preferences_admin(
        self, id_: str, **kwargs: Any
    ) -> models.UserPreferencesResponseDto:
        """Retrieve user preferences"""
        return self._request("GET", f"/admin/users/{id_}/preferences", **kwargs)

    def update_user_preferences_admin(
        self, id_: str, body: models.UserPreferencesUpdateDto, **kwargs: Any
    ) -> models.UserPreferencesResponseDto:
        """Update user preferences"""
        return self._request(
            "PUT", f"/admin/users/{id_}/preferences", json=body, **kwargs
        )

    def restore_user_admin(
        self, id_: str, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Restore a deleted user"""
        return self._request("POST", f"/admin/users/{id_}/restore", **kwargs)

    def get_user_sessions_admin(
        self, id_: str, **kwargs: Any
    ) -> list[models.SessionResponseDto]:
        """Retrieve user sessions"""
        return self._request("GET", f"/admin/users/{id_}/sessions", **kwargs)

    def get_user_statistics_admin(
        self,
        id_: str,
        is_favorite: bool | None = None,
        is_trashed: bool | None = None,
        visibility: models.AssetVisibility | None = None,
        **kwargs: Any,
    ) -> models.AssetStatsResponseDto:
        """Retrieve user statistics"""
        _params: dict[str, Any] = {}
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if visibility is not None:
            _params["visibility"] = visibility
        return self._request(
            "GET", f"/admin/users/{id_}/statistics", params=_params, **kwargs
        )

    def get_all_albums(
        self,
        asset_id: str | None = None,
        id_: str | None = None,
        is_owned: bool | None = None,
        is_shared: bool | None = None,
        name: str | None = None,
        **kwargs: Any,
    ) -> list[models.AlbumResponseDto]:
        """List all albums"""
        _params: dict[str, Any] = {}
        if asset_id is not None:
            _params["assetId"] = asset_id
        if id_ is not None:
            _params["id"] = id_
        if is_owned is not None:
            _params["isOwned"] = "true" if is_owned else "false"
        if is_shared is not None:
            _params["isShared"] = "true" if is_shared else "false"
        if name is not None:
            _params["name"] = name
        return self._request("GET", "/albums", params=_params, **kwargs)

    def create_album(
        self, body: models.CreateAlbumDto, **kwargs: Any
    ) -> models.AlbumResponseDto:
        """Create an album"""
        return self._request("POST", "/albums", json=body, **kwargs)

    def get_album_add_targets(
        self, body: models.AlbumAddTargetsDto, **kwargs: Any
    ) -> models.AlbumAddTargetsResponseDto:
        """Resolve which albums accept the given assets"""
        return self._request("POST", "/albums/add-targets", json=body, **kwargs)

    def add_assets_to_albums(
        self, body: models.AlbumsAddAssetsDto, **kwargs: Any
    ) -> models.AlbumsAddAssetsResponseDto:
        """Add assets to albums"""
        return self._request("PUT", "/albums/assets", json=body, **kwargs)

    def get_album_names(self, **kwargs: Any) -> list[models.AlbumNameDto]:
        """Retrieve album names"""
        return self._request("GET", "/albums/names", **kwargs)

    def get_album_statistics(self, **kwargs: Any) -> models.AlbumStatisticsResponseDto:
        """Retrieve album statistics"""
        return self._request("GET", "/albums/statistics", **kwargs)

    def get_album_info(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> models.AlbumResponseDto:
        """Retrieve an album"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request("GET", f"/albums/{id_}", params=_params, **kwargs)

    def update_album_info(
        self, id_: str, body: models.UpdateAlbumDto, **kwargs: Any
    ) -> models.AlbumResponseDto:
        """Update an album"""
        return self._request("PATCH", f"/albums/{id_}", json=body, **kwargs)

    def delete_album(self, id_: str, **kwargs: Any) -> None:
        """Delete an album"""
        return self._request("DELETE", f"/albums/{id_}", **kwargs)

    def add_assets_to_album(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Add assets to an album"""
        return self._request("PUT", f"/albums/{id_}/assets", json=body, **kwargs)

    def remove_asset_from_album(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Remove assets from an album"""
        return self._request("DELETE", f"/albums/{id_}/assets", json=body, **kwargs)

    def get_album_map_markers(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> list[models.MapMarkerResponseDto]:
        """Retrieve album map markers"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET", f"/albums/{id_}/map-markers", params=_params, **kwargs
        )

    def get_album_stack(
        self, id_: str, stack_id: str, **kwargs: Any
    ) -> models.StackResponseDto:
        """Retrieve a stack as an album holds it"""
        return self._request("GET", f"/albums/{id_}/stacks/{stack_id}", **kwargs)

    def update_album_user(
        self, id_: str, user_id: str, body: models.UpdateAlbumUserDto, **kwargs: Any
    ) -> None:
        """Update user role"""
        return self._request(
            "PUT", f"/albums/{id_}/user/{user_id}", json=body, **kwargs
        )

    def remove_user_from_album(self, id_: str, user_id: str, **kwargs: Any) -> None:
        """Remove user from album"""
        return self._request("DELETE", f"/albums/{id_}/user/{user_id}", **kwargs)

    def add_users_to_album(
        self, id_: str, body: models.AddUsersDto, **kwargs: Any
    ) -> models.AlbumResponseDto:
        """Share album with users"""
        return self._request("PUT", f"/albums/{id_}/users", json=body, **kwargs)

    def get_api_keys(self, **kwargs: Any) -> list[models.ApiKeyResponseDto]:
        """List all API keys"""
        return self._request("GET", "/api-keys", **kwargs)

    def create_api_key(
        self, body: models.ApiKeyCreateDto, **kwargs: Any
    ) -> models.ApiKeyCreateResponseDto:
        """Create an API key"""
        return self._request("POST", "/api-keys", json=body, **kwargs)

    def get_my_api_key(self, **kwargs: Any) -> models.ApiKeyResponseDto:
        """Retrieve the current API key"""
        return self._request("GET", "/api-keys/me", **kwargs)

    def get_api_key(self, id_: str, **kwargs: Any) -> models.ApiKeyResponseDto:
        """Retrieve an API key"""
        return self._request("GET", f"/api-keys/{id_}", **kwargs)

    def update_api_key(
        self, id_: str, body: models.ApiKeyUpdateDto, **kwargs: Any
    ) -> models.ApiKeyResponseDto:
        """Update an API key"""
        return self._request("PUT", f"/api-keys/{id_}", json=body, **kwargs)

    def delete_api_key(self, id_: str, **kwargs: Any) -> None:
        """Delete an API key"""
        return self._request("DELETE", f"/api-keys/{id_}", **kwargs)

    def rotate_api_key(self, id_: str, **kwargs: Any) -> models.ApiKeyCreateResponseDto:
        """Rotate an API key"""
        return self._request("POST", f"/api-keys/{id_}/rotate", **kwargs)

    def search_asset_files(
        self,
        asset_id: str,
        is_edited: bool | None = None,
        is_progressive: bool | None = None,
        is_transparent: bool | None = None,
        type_: models.AssetFileType | None = None,
        **kwargs: Any,
    ) -> list[models.AssetFileResponseDto]:
        """Search asset files"""
        _params: dict[str, Any] = {}
        _params["assetId"] = asset_id
        if is_edited is not None:
            _params["isEdited"] = "true" if is_edited else "false"
        if is_progressive is not None:
            _params["isProgressive"] = "true" if is_progressive else "false"
        if is_transparent is not None:
            _params["isTransparent"] = "true" if is_transparent else "false"
        if type_ is not None:
            _params["type"] = type_
        return self._request("GET", "/asset-files", params=_params, **kwargs)

    def get_asset_file(self, id_: str, **kwargs: Any) -> models.AssetFileResponseDto:
        """Retrieve an asset file"""
        return self._request("GET", f"/asset-files/{id_}", **kwargs)

    def delete_asset_file(self, id_: str, **kwargs: Any) -> None:
        """Delete an asset file"""
        return self._request("DELETE", f"/asset-files/{id_}", **kwargs)

    def download_asset_file(self, id_: str, **kwargs: Any) -> Any:
        """Download an asset file"""
        return self._request("GET", f"/asset-files/{id_}/download", **kwargs)

    def update_assets(self, body: models.AssetBulkUpdateDto, **kwargs: Any) -> None:
        """Update assets"""
        return self._request("PUT", "/assets", json=body, **kwargs)

    def upload_asset(
        self, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> models.AssetMediaResponseDto:
        """Upload asset"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request("POST", "/assets", params=_params, **kwargs)

    def delete_assets(self, body: models.AssetBulkDeleteDto, **kwargs: Any) -> None:
        """Delete assets"""
        return self._request("DELETE", "/assets", json=body, **kwargs)

    def check_bulk_upload(
        self, body: models.AssetBulkUploadCheckDto, **kwargs: Any
    ) -> models.AssetBulkUploadCheckResponseDto:
        """Check bulk upload"""
        return self._request("POST", "/assets/bulk-upload-check", json=body, **kwargs)

    def copy_asset(self, body: models.AssetCopyDto, **kwargs: Any) -> None:
        """Copy asset"""
        return self._request("PUT", "/assets/copy", json=body, **kwargs)

    def get_editable_assets(
        self, body: models.AssetEditableDto, **kwargs: Any
    ) -> models.AssetEditableResponseDto:
        """Resolve which of the given assets the caller may edit"""
        return self._request("POST", "/assets/editable", json=body, **kwargs)

    def update_asset_favorites(
        self, body: models.AssetFavoriteUpdateDto, **kwargs: Any
    ) -> None:
        """Set favorite state for the requesting user"""
        return self._request("PUT", "/assets/favorites", json=body, **kwargs)

    def run_asset_jobs(self, body: models.AssetJobsDto, **kwargs: Any) -> None:
        """Run an asset job"""
        return self._request("POST", "/assets/jobs", json=body, **kwargs)

    def update_bulk_asset_metadata(
        self, body: models.AssetMetadataBulkUpsertDto, **kwargs: Any
    ) -> list[models.AssetMetadataBulkResponseDto]:
        """Upsert asset metadata"""
        return self._request("PUT", "/assets/metadata", json=body, **kwargs)

    def delete_bulk_asset_metadata(
        self, body: models.AssetMetadataBulkDeleteDto, **kwargs: Any
    ) -> None:
        """Delete asset metadata"""
        return self._request("DELETE", "/assets/metadata", json=body, **kwargs)

    def get_asset_spaces(
        self, body: models.AssetSpacesDto, **kwargs: Any
    ) -> models.AssetSpacesResponseDto:
        """Resolve which of the caller's spaces show the given assets"""
        return self._request("POST", "/assets/spaces", json=body, **kwargs)

    def get_asset_statistics(
        self,
        is_favorite: bool | None = None,
        is_trashed: bool | None = None,
        visibility: models.AssetVisibility | None = None,
        **kwargs: Any,
    ) -> models.AssetStatsResponseDto:
        """Get asset statistics"""
        _params: dict[str, Any] = {}
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if visibility is not None:
            _params["visibility"] = visibility
        return self._request("GET", "/assets/statistics", params=_params, **kwargs)

    def get_asset_info(
        self,
        id_: str,
        key: str | None = None,
        slug: str | None = None,
        space_id: str | None = None,
        **kwargs: Any,
    ) -> models.AssetResponseDto:
        """Retrieve an asset"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        if space_id is not None:
            _params["spaceId"] = space_id
        return self._request("GET", f"/assets/{id_}", params=_params, **kwargs)

    def update_asset(
        self, id_: str, body: models.UpdateAssetDto, **kwargs: Any
    ) -> models.AssetResponseDto:
        """Update an asset"""
        return self._request("PUT", f"/assets/{id_}", json=body, **kwargs)

    def get_asset_adjust(
        self, id_: str, **kwargs: Any
    ) -> models.AssetImageAdjustResponseDto:
        """Retrieve the colour adjustment of an image"""
        return self._request("GET", f"/assets/{id_}/adjust", **kwargs)

    def update_asset_adjust(
        self, id_: str, body: models.AssetImageAdjustDto, **kwargs: Any
    ) -> models.AssetImageAdjustResponseDto:
        """Adjust the colours of an image"""
        return self._request("PUT", f"/assets/{id_}/adjust", json=body, **kwargs)

    def remove_asset_adjust(self, id_: str, **kwargs: Any) -> None:
        """Remove the colour adjustment of an image"""
        return self._request("DELETE", f"/assets/{id_}/adjust", **kwargs)

    def view_asset_depth(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> Any:
        """View the depth map of a photo"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request("GET", f"/assets/{id_}/depth", params=_params, **kwargs)

    def get_asset_edits(self, id_: str, **kwargs: Any) -> models.AssetEditsResponseDto:
        """Retrieve edits for an existing asset"""
        return self._request("GET", f"/assets/{id_}/edits", **kwargs)

    def edit_asset(
        self, id_: str, body: models.AssetEditsCreateDto, **kwargs: Any
    ) -> models.AssetEditsResponseDto:
        """Apply edits to an existing asset"""
        return self._request("PUT", f"/assets/{id_}/edits", json=body, **kwargs)

    def remove_asset_edits(self, id_: str, **kwargs: Any) -> None:
        """Remove edits from an existing asset"""
        return self._request("DELETE", f"/assets/{id_}/edits", **kwargs)

    def get_asset_metadata(
        self, id_: str, **kwargs: Any
    ) -> list[models.AssetMetadataResponseDto]:
        """Get asset metadata"""
        return self._request("GET", f"/assets/{id_}/metadata", **kwargs)

    def update_asset_metadata(
        self, id_: str, body: models.AssetMetadataUpsertDto, **kwargs: Any
    ) -> list[models.AssetMetadataResponseDto]:
        """Update asset metadata"""
        return self._request("PUT", f"/assets/{id_}/metadata", json=body, **kwargs)

    def get_asset_metadata_by_key(
        self, id_: str, key: str, **kwargs: Any
    ) -> models.AssetMetadataResponseDto:
        """Retrieve asset metadata by key"""
        return self._request("GET", f"/assets/{id_}/metadata/{key}", **kwargs)

    def delete_asset_metadata(self, id_: str, key: str, **kwargs: Any) -> None:
        """Delete asset metadata by key"""
        return self._request("DELETE", f"/assets/{id_}/metadata/{key}", **kwargs)

    def get_asset_ocr(
        self, id_: str, **kwargs: Any
    ) -> list[models.AssetOcrResponseDto]:
        """Retrieve asset OCR data"""
        return self._request("GET", f"/assets/{id_}/ocr", **kwargs)

    def download_asset(
        self,
        id_: str,
        download: bool | None = None,
        edited: bool | None = None,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Download original asset"""
        _params: dict[str, Any] = {}
        if download is not None:
            _params["download"] = "true" if download else "false"
        if edited is not None:
            _params["edited"] = "true" if edited else "false"
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request("GET", f"/assets/{id_}/original", params=_params, **kwargs)

    def view_asset(
        self,
        id_: str,
        edited: bool | None = None,
        key: str | None = None,
        size: models.AssetMediaSize | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """View asset thumbnail"""
        _params: dict[str, Any] = {}
        if edited is not None:
            _params["edited"] = "true" if edited else "false"
        if key is not None:
            _params["key"] = key
        if size is not None:
            _params["size"] = size
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET", f"/assets/{id_}/thumbnail", params=_params, **kwargs
        )

    def get_asset_trim(
        self, id_: str, **kwargs: Any
    ) -> models.AssetVideoTrimResponseDto:
        """Retrieve the trim of a video"""
        return self._request("GET", f"/assets/{id_}/trim", **kwargs)

    def update_asset_trim(
        self, id_: str, body: models.AssetVideoTrimDto, **kwargs: Any
    ) -> models.AssetVideoTrimResponseDto:
        """Trim a video"""
        return self._request("PUT", f"/assets/{id_}/trim", json=body, **kwargs)

    def remove_asset_trim(self, id_: str, **kwargs: Any) -> None:
        """Remove the trim of a video"""
        return self._request("DELETE", f"/assets/{id_}/trim", **kwargs)

    def play_asset_video_data_saver(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> Any:
        """Play the Data Saver copy of a video"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET", f"/assets/{id_}/video/data-saver", params=_params, **kwargs
        )

    def play_asset_video(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> Any:
        """Play asset video"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET", f"/assets/{id_}/video/playback", params=_params, **kwargs
        )

    def get_main_playlist(
        self, id_: str, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> Any:
        """Get HLS main playlist"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET", f"/assets/{id_}/video/stream/main.m3u8", params=_params, **kwargs
        )

    def end_session(
        self,
        id_: str,
        session_id: str,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> None:
        """End HLS streaming session"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "DELETE",
            f"/assets/{id_}/video/stream/{session_id}",
            params=_params,
            **kwargs,
        )

    def get_media_playlist(
        self,
        id_: str,
        session_id: str,
        variant_index: int,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Get HLS media playlist"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET",
            f"/assets/{id_}/video/stream/{session_id}/{variant_index}/playlist.m3u8",
            params=_params,
            **kwargs,
        )

    def get_segment(
        self,
        filename: str,
        id_: str,
        session_id: str,
        variant_index: int,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Get HLS segment or init file"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "GET",
            f"/assets/{id_}/video/stream/{session_id}/{variant_index}/{filename}",
            params=_params,
            **kwargs,
        )

    def sign_up_admin(
        self, body: models.SignUpDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Register admin"""
        return self._request("POST", "/auth/admin-sign-up", json=body, **kwargs)

    def change_password(
        self, body: models.ChangePasswordDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Change password"""
        return self._request("POST", "/auth/change-password", json=body, **kwargs)

    def login(
        self, body: models.LoginCredentialDto, **kwargs: Any
    ) -> models.LoginResponseDto:
        """Login"""
        return self._request("POST", "/auth/login", json=body, **kwargs)

    def logout(self, **kwargs: Any) -> models.LogoutResponseDto:
        """Logout"""
        return self._request("POST", "/auth/logout", **kwargs)

    def change_pin_code(self, body: models.PinCodeChangeDto, **kwargs: Any) -> None:
        """Change pin code"""
        return self._request("PUT", "/auth/pin-code", json=body, **kwargs)

    def setup_pin_code(self, body: models.PinCodeSetupDto, **kwargs: Any) -> None:
        """Setup pin code"""
        return self._request("POST", "/auth/pin-code", json=body, **kwargs)

    def reset_pin_code(self, body: models.PinCodeResetDto, **kwargs: Any) -> None:
        """Reset pin code"""
        return self._request("DELETE", "/auth/pin-code", json=body, **kwargs)

    def lock_auth_session(self, **kwargs: Any) -> None:
        """Lock auth session"""
        return self._request("POST", "/auth/session/lock", **kwargs)

    def unlock_auth_session(self, body: models.SessionUnlockDto, **kwargs: Any) -> None:
        """Unlock auth session"""
        return self._request("POST", "/auth/session/unlock", json=body, **kwargs)

    def get_auth_status(self, **kwargs: Any) -> models.AuthStatusResponseDto:
        """Retrieve auth status"""
        return self._request("GET", "/auth/status", **kwargs)

    def validate_access_token(
        self, **kwargs: Any
    ) -> models.ValidateAccessTokenResponseDto:
        """Validate access token"""
        return self._request("POST", "/auth/validateToken", **kwargs)

    def scan_classification(self, **kwargs: Any) -> None:
        """Scan all libraries for classification"""
        return self._request("POST", "/classification/scan", **kwargs)

    def get_cleanup_calendar(
        self, tz: str, **kwargs: Any
    ) -> models.CleanupCalendarResponseDto:
        """Get the cleanup calendar"""
        _params: dict[str, Any] = {}
        _params["tz"] = tz
        return self._request("GET", "/cleanup/calendar", params=_params, **kwargs)

    def commit_cleanup(
        self, body: models.CleanupCommitDto, **kwargs: Any
    ) -> models.CleanupCommitResponseDto:
        """Commit cleanup decisions"""
        return self._request("POST", "/cleanup/commit", json=body, **kwargs)

    def delete_cleanup_decisions(
        self, body: models.CleanupDecisionDeleteDto, **kwargs: Any
    ) -> None:
        """Delete cleanup decisions"""
        return self._request("DELETE", "/cleanup/decisions", json=body, **kwargs)

    def get_cleanup_assets_in_spaces(
        self, body: models.CleanupInSpacesDto, **kwargs: Any
    ) -> models.CleanupInSpacesResponseDto:
        """Get which cleanup assets are in a shared space"""
        return self._request("POST", "/cleanup/in-spaces", json=body, **kwargs)

    def get_cleanup_queue(
        self,
        queue: models.CleanupListQueue,
        cursor: str | None = None,
        hide_faces: bool | None = None,
        limit: int | None = None,
        min_size: int | None = None,
        reason: models.CleanupBlurReason | None = None,
        strictness: models.CleanupStrictness | None = None,
        type_: models.CleanupAssetTypeFilter | None = None,
        **kwargs: Any,
    ) -> models.CleanupQueuePageDto:
        """Get a cleanup queue page"""
        _params: dict[str, Any] = {}
        if cursor is not None:
            _params["cursor"] = cursor
        if hide_faces is not None:
            _params["hideFaces"] = "true" if hide_faces else "false"
        if limit is not None:
            _params["limit"] = limit
        if min_size is not None:
            _params["minSize"] = min_size
        if reason is not None:
            _params["reason"] = reason
        if strictness is not None:
            _params["strictness"] = strictness
        if type_ is not None:
            _params["type"] = type_
        return self._request(
            "GET", f"/cleanup/queues/{queue}", params=_params, **kwargs
        )

    def get_cleanup_queue_count(
        self,
        queue: models.CleanupCountQueue,
        cursor: str | None = None,
        hide_faces: bool | None = None,
        limit: int | None = None,
        min_size: int | None = None,
        reason: models.CleanupBlurReason | None = None,
        strictness: models.CleanupStrictness | None = None,
        type_: models.CleanupAssetTypeFilter | None = None,
        **kwargs: Any,
    ) -> models.CleanupCountResponseDto:
        """Get a cleanup queue count"""
        _params: dict[str, Any] = {}
        if cursor is not None:
            _params["cursor"] = cursor
        if hide_faces is not None:
            _params["hideFaces"] = "true" if hide_faces else "false"
        if limit is not None:
            _params["limit"] = limit
        if min_size is not None:
            _params["minSize"] = min_size
        if reason is not None:
            _params["reason"] = reason
        if strictness is not None:
            _params["strictness"] = strictness
        if type_ is not None:
            _params["type"] = type_
        return self._request(
            "GET", f"/cleanup/queues/{queue}/count", params=_params, **kwargs
        )

    def get_cleanup_rewind_years(
        self, month_day: int, **kwargs: Any
    ) -> models.CleanupRewindYearsResponseDto:
        """Get rewind years for a date"""
        return self._request("GET", f"/cleanup/rewind/{month_day}", **kwargs)

    def get_cleanup_rewind_assets(
        self, month_day: int, year: int, **kwargs: Any
    ) -> models.CleanupRewindAssetsResponseDto:
        """Get rewind assets for a date and year"""
        return self._request("GET", f"/cleanup/rewind/{month_day}/{year}", **kwargs)

    def get_cleanup_trash(self, **kwargs: Any) -> models.CleanupTrashResponseDto:
        """Get cleanup trash totals"""
        return self._request("GET", "/cleanup/trash", **kwargs)

    def get_cluster_group_users(
        self, id_: str, **kwargs: Any
    ) -> list[models.UserResponseDto]:
        """Retrieve the users of a cluster group"""
        return self._request("GET", f"/cluster-groups/{id_}/users", **kwargs)

    def get_user_config(self, **kwargs: Any) -> models.UserConfigDto:
        """Get the configuration with user visibility"""
        return self._request("GET", "/config", **kwargs)

    def get_user_config_defaults(self, **kwargs: Any) -> models.UserConfigDto:
        """Get the default configuration with user visibility"""
        return self._request("GET", "/config/defaults", **kwargs)

    def download_archive(
        self,
        body: models.DownloadArchiveDto,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Download asset archive"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "POST", "/download/archive", params=_params, json=body, **kwargs
        )

    def get_download_info(
        self,
        body: models.DownloadInfoDto,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> models.DownloadResponseDto:
        """Retrieve download information"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "POST", "/download/info", params=_params, json=body, **kwargs
        )

    def get_asset_duplicates(self, **kwargs: Any) -> list[models.DuplicateResponseDto]:
        """Retrieve duplicates"""
        return self._request("GET", "/duplicates", **kwargs)

    def delete_duplicates(self, body: models.BulkIdsDto, **kwargs: Any) -> None:
        """Delete duplicates"""
        return self._request("DELETE", "/duplicates", json=body, **kwargs)

    def resolve_duplicates(
        self, body: models.DuplicateResolveDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Resolve duplicate groups"""
        return self._request("POST", "/duplicates/resolve", json=body, **kwargs)

    def delete_duplicate(self, id_: str, **kwargs: Any) -> None:
        """Dismiss a duplicate group"""
        return self._request("DELETE", f"/duplicates/{id_}", **kwargs)

    def get_faces(self, id_: str, **kwargs: Any) -> list[models.AssetFaceResponseDto]:
        """Retrieve faces for asset"""
        _params: dict[str, Any] = {}
        _params["id"] = id_
        return self._request("GET", "/faces", params=_params, **kwargs)

    def create_face(self, body: models.AssetFaceCreateDto, **kwargs: Any) -> Any:
        """Create a face"""
        return self._request("POST", "/faces", json=body, **kwargs)

    def merge_video_faces(
        self, body: models.VideoFaceMergeDto, **kwargs: Any
    ) -> models.VideoFaceMergeResponseDto:
        """Combine video faces"""
        return self._request("POST", "/faces/sightings/merge", json=body, **kwargs)

    def reassign_faces_by_id(
        self, id_: str, body: models.FaceDto, **kwargs: Any
    ) -> models.PersonResponseDto:
        """Re-assign a face to another person"""
        return self._request("PUT", f"/faces/{id_}", json=body, **kwargs)

    def delete_face(
        self, id_: str, body: models.AssetFaceDeleteDto, **kwargs: Any
    ) -> None:
        """Delete a face"""
        return self._request("DELETE", f"/faces/{id_}", json=body, **kwargs)

    def get_asset_face_sightings(
        self, id_: str, **kwargs: Any
    ) -> models.VideoFaceSightingsResponseDto:
        """Get face sightings"""
        return self._request("GET", f"/faces/{id_}/sightings", **kwargs)

    def remove_asset_face_sighting(
        self, id_: str, time: float, **kwargs: Any
    ) -> models.VideoFaceSightingsResponseDto:
        """Remove a face sighting"""
        _params: dict[str, Any] = {}
        _params["time"] = time
        return self._request(
            "DELETE", f"/faces/{id_}/sightings", params=_params, **kwargs
        )

    def move_asset_face_sighting(
        self, id_: str, time: float, to_face_id: str, **kwargs: Any
    ) -> models.VideoFaceSightingMoveResponseDto:
        """Move a face sighting into another face"""
        _params: dict[str, Any] = {}
        _params["time"] = time
        _params["toFaceId"] = to_face_id
        return self._request(
            "POST", f"/faces/{id_}/sightings/move", params=_params, **kwargs
        )

    def restore_asset_face_sighting(
        self, id_: str, time: float, **kwargs: Any
    ) -> models.VideoFaceSightingsResponseDto:
        """Restore a face sighting"""
        _params: dict[str, Any] = {}
        _params["time"] = time
        return self._request(
            "POST", f"/faces/{id_}/sightings/restore", params=_params, **kwargs
        )

    def split_asset_face_sighting(
        self, id_: str, time: float, **kwargs: Any
    ) -> models.VideoFaceSightingSplitResponseDto:
        """Move a face sighting to a new face"""
        _params: dict[str, Any] = {}
        _params["time"] = time
        return self._request(
            "POST", f"/faces/{id_}/sightings/split", params=_params, **kwargs
        )

    def get_asset_face_sighting_thumbnail(
        self, id_: str, time: float, **kwargs: Any
    ) -> Any:
        """Get face sighting thumbnail"""
        _params: dict[str, Any] = {}
        _params["time"] = time
        return self._request(
            "GET", f"/faces/{id_}/sightings/thumbnail", params=_params, **kwargs
        )

    def get_asset_face_thumbnail(self, id_: str, **kwargs: Any) -> Any:
        """Get face thumbnail"""
        return self._request("GET", f"/faces/{id_}/thumbnail", **kwargs)

    def get_filtered_map_markers(
        self,
        album_id: str | None = None,
        city: str | None = None,
        country: str | None = None,
        description: str | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        lens_model: str | None = None,
        make: str | None = None,
        model: str | None = None,
        ocr: str | None = None,
        original_file_name: str | None = None,
        owner_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: float | None = None,
        space_id: str | None = None,
        state: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: models.MapMediaType | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[models.MapMarkerResponseDto]:
        """Get filtered map markers"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if description is not None:
            _params["description"] = description
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if make is not None:
            _params["make"] = make
        if model is not None:
            _params["model"] = model
        if ocr is not None:
            _params["ocr"] = ocr
        if original_file_name is not None:
            _params["originalFileName"] = original_file_name
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if space_id is not None:
            _params["spaceId"] = space_id
        if state is not None:
            _params["state"] = state
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if type_ is not None:
            _params["type"] = type_
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/gallery/map/markers", params=_params, **kwargs)

    def get_queues_legacy(self, **kwargs: Any) -> models.QueuesResponseLegacyDto:
        """Retrieve queue counts and status"""
        return self._request("GET", "/jobs", **kwargs)

    def create_job(self, body: models.JobCreateDto, **kwargs: Any) -> None:
        """Create a manual job"""
        return self._request("POST", "/jobs", json=body, **kwargs)

    def run_queue_command_legacy(
        self, name: models.QueueName, body: models.QueueCommandDto, **kwargs: Any
    ) -> models.QueueResponseLegacyDto:
        """Run jobs"""
        return self._request("PUT", f"/jobs/{name}", json=body, **kwargs)

    def get_all_libraries(self, **kwargs: Any) -> list[models.LibraryResponseDto]:
        """Retrieve libraries"""
        return self._request("GET", "/libraries", **kwargs)

    def create_library(
        self, body: models.CreateLibraryDto, **kwargs: Any
    ) -> models.LibraryResponseDto:
        """Create a library"""
        return self._request("POST", "/libraries", json=body, **kwargs)

    def get_library(self, id_: str, **kwargs: Any) -> models.LibraryResponseDto:
        """Retrieve a library"""
        return self._request("GET", f"/libraries/{id_}", **kwargs)

    def update_library(
        self, id_: str, body: models.UpdateLibraryDto, **kwargs: Any
    ) -> models.LibraryResponseDto:
        """Update a library"""
        return self._request("PUT", f"/libraries/{id_}", json=body, **kwargs)

    def delete_library(self, id_: str, **kwargs: Any) -> None:
        """Delete a library"""
        return self._request("DELETE", f"/libraries/{id_}", **kwargs)

    def scan_library(self, id_: str, **kwargs: Any) -> None:
        """Scan a library"""
        return self._request("POST", f"/libraries/{id_}/scan", **kwargs)

    def get_library_statistics(
        self, id_: str, **kwargs: Any
    ) -> models.LibraryStatsResponseDto:
        """Retrieve library statistics"""
        return self._request("GET", f"/libraries/{id_}/statistics", **kwargs)

    def validate(
        self, id_: str, body: models.ValidateLibraryDto, **kwargs: Any
    ) -> models.ValidateLibraryResponseDto:
        """Validate library settings"""
        return self._request("POST", f"/libraries/{id_}/validate", json=body, **kwargs)

    def get_map_markers(
        self,
        file_created_after: str | None = None,
        file_created_before: str | None = None,
        is_archived: bool | None = None,
        is_favorite: bool | None = None,
        with_partners: bool | None = None,
        with_shared_albums: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[models.MapMarkerResponseDto]:
        """Retrieve map markers"""
        _params: dict[str, Any] = {}
        if file_created_after is not None:
            _params["fileCreatedAfter"] = file_created_after
        if file_created_before is not None:
            _params["fileCreatedBefore"] = file_created_before
        if is_archived is not None:
            _params["isArchived"] = "true" if is_archived else "false"
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if with_partners is not None:
            _params["withPartners"] = "true" if with_partners else "false"
        if with_shared_albums is not None:
            _params["withSharedAlbums"] = "true" if with_shared_albums else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/map/markers", params=_params, **kwargs)

    def reverse_geocode(
        self, lat: float, lon: float, **kwargs: Any
    ) -> list[models.MapReverseGeocodeResponseDto]:
        """Reverse geocode coordinates"""
        _params: dict[str, Any] = {}
        _params["lat"] = lat
        _params["lon"] = lon
        return self._request("GET", "/map/reverse-geocode", params=_params, **kwargs)

    def search_memories(
        self,
        for_: str | None = None,
        id_: str | None = None,
        is_saved: bool | None = None,
        is_trashed: bool | None = None,
        is_upcoming: bool | None = None,
        order: models.MemorySearchOrder | None = None,
        page: int | None = None,
        size: int | None = None,
        type_: models.MemoryType | None = None,
        **kwargs: Any,
    ) -> list[models.MemoryResponseDto]:
        """Retrieve memories"""
        _params: dict[str, Any] = {}
        if for_ is not None:
            _params["for"] = for_
        if id_ is not None:
            _params["id"] = id_
        if is_saved is not None:
            _params["isSaved"] = "true" if is_saved else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if is_upcoming is not None:
            _params["isUpcoming"] = "true" if is_upcoming else "false"
        if order is not None:
            _params["order"] = order
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        if type_ is not None:
            _params["type"] = type_
        return self._request("GET", "/memories", params=_params, **kwargs)

    def create_memory(
        self, body: models.MemoryCreateDto, **kwargs: Any
    ) -> models.MemoryResponseDto:
        """Create a memory"""
        return self._request("POST", "/memories", json=body, **kwargs)

    def memories_statistics(
        self,
        for_: str | None = None,
        id_: str | None = None,
        is_saved: bool | None = None,
        is_trashed: bool | None = None,
        is_upcoming: bool | None = None,
        order: models.MemorySearchOrder | None = None,
        page: int | None = None,
        size: int | None = None,
        type_: models.MemoryType | None = None,
        **kwargs: Any,
    ) -> models.MemoryStatisticsResponseDto:
        """Retrieve memories statistics"""
        _params: dict[str, Any] = {}
        if for_ is not None:
            _params["for"] = for_
        if id_ is not None:
            _params["id"] = id_
        if is_saved is not None:
            _params["isSaved"] = "true" if is_saved else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if is_upcoming is not None:
            _params["isUpcoming"] = "true" if is_upcoming else "false"
        if order is not None:
            _params["order"] = order
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        if type_ is not None:
            _params["type"] = type_
        return self._request("GET", "/memories/statistics", params=_params, **kwargs)

    def get_memory(self, id_: str, **kwargs: Any) -> models.MemoryResponseDto:
        """Retrieve a memory"""
        return self._request("GET", f"/memories/{id_}", **kwargs)

    def update_memory(
        self, id_: str, body: models.MemoryUpdateDto, **kwargs: Any
    ) -> models.MemoryResponseDto:
        """Update a memory"""
        return self._request("PUT", f"/memories/{id_}", json=body, **kwargs)

    def delete_memory(self, id_: str, **kwargs: Any) -> None:
        """Delete a memory"""
        return self._request("DELETE", f"/memories/{id_}", **kwargs)

    def add_memory_assets(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Add assets to a memory"""
        return self._request("PUT", f"/memories/{id_}/assets", json=body, **kwargs)

    def remove_memory_assets(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Remove assets from a memory"""
        return self._request("DELETE", f"/memories/{id_}/assets", json=body, **kwargs)

    def get_notifications(
        self,
        id_: str | None = None,
        level: models.NotificationLevel | None = None,
        type_: models.NotificationType | None = None,
        unread: bool | None = None,
        **kwargs: Any,
    ) -> list[models.NotificationDto]:
        """Retrieve notifications"""
        _params: dict[str, Any] = {}
        if id_ is not None:
            _params["id"] = id_
        if level is not None:
            _params["level"] = level
        if type_ is not None:
            _params["type"] = type_
        if unread is not None:
            _params["unread"] = "true" if unread else "false"
        return self._request("GET", "/notifications", params=_params, **kwargs)

    def update_notifications(
        self, body: models.NotificationUpdateAllDto, **kwargs: Any
    ) -> None:
        """Update notifications"""
        return self._request("PUT", "/notifications", json=body, **kwargs)

    def delete_notifications(
        self, body: models.NotificationDeleteAllDto, **kwargs: Any
    ) -> None:
        """Delete notifications"""
        return self._request("DELETE", "/notifications", json=body, **kwargs)

    def get_notification(self, id_: str, **kwargs: Any) -> models.NotificationDto:
        """Get a notification"""
        return self._request("GET", f"/notifications/{id_}", **kwargs)

    def update_notification(
        self, id_: str, body: models.NotificationUpdateDto, **kwargs: Any
    ) -> models.NotificationDto:
        """Update a notification"""
        return self._request("PUT", f"/notifications/{id_}", json=body, **kwargs)

    def delete_notification(self, id_: str, **kwargs: Any) -> None:
        """Delete a notification"""
        return self._request("DELETE", f"/notifications/{id_}", **kwargs)

    def start_o_auth(
        self, body: models.OAuthConfigDto, **kwargs: Any
    ) -> models.OAuthAuthorizeResponseDto:
        """Start OAuth"""
        return self._request("POST", "/oauth/authorize", json=body, **kwargs)

    def logout_o_auth(self, **kwargs: Any) -> Any:
        """Backchannel OAuth logout"""
        return self._request("POST", "/oauth/backchannel-logout", **kwargs)

    def finish_o_auth(
        self, body: models.OAuthCallbackDto, **kwargs: Any
    ) -> models.LoginResponseDto:
        """Finish OAuth"""
        return self._request("POST", "/oauth/callback", json=body, **kwargs)

    def link_o_auth_account(
        self, body: models.OAuthCallbackDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Link OAuth account"""
        return self._request("POST", "/oauth/link", json=body, **kwargs)

    def redirect_o_auth_to_mobile(self, **kwargs: Any) -> Any:
        """Redirect OAuth to mobile"""
        return self._request("GET", "/oauth/mobile-redirect", **kwargs)

    def unlink_o_auth_account(self, **kwargs: Any) -> models.UserAdminResponseDto:
        """Unlink OAuth account"""
        return self._request("POST", "/oauth/unlink", **kwargs)

    def get_partners(
        self, direction: models.PartnerDirection, **kwargs: Any
    ) -> list[models.PartnerResponseDto]:
        """Retrieve partners"""
        _params: dict[str, Any] = {}
        _params["direction"] = direction
        return self._request("GET", "/partners", params=_params, **kwargs)

    def create_partner(
        self, body: models.PartnerCreateDto, **kwargs: Any
    ) -> models.PartnerResponseDto:
        """Create a partner"""
        return self._request("POST", "/partners", json=body, **kwargs)

    def update_partner(
        self, id_: str, body: models.PartnerUpdateDto, **kwargs: Any
    ) -> models.PartnerResponseDto:
        """Update a partner"""
        return self._request("PUT", f"/partners/{id_}", json=body, **kwargs)

    def create_partner_deprecated(
        self, id_: str, **kwargs: Any
    ) -> models.PartnerResponseDto:
        """Create a partner"""
        return self._request("POST", f"/partners/{id_}", **kwargs)

    def remove_partner(self, id_: str, **kwargs: Any) -> None:
        """Remove a partner"""
        return self._request("DELETE", f"/partners/{id_}", **kwargs)

    def search_passkeys(
        self, id_: str | None = None, **kwargs: Any
    ) -> list[models.PasskeyResponseDto]:
        """Search passkeys"""
        _params: dict[str, Any] = {}
        if id_ is not None:
            _params["id"] = id_
        return self._request("GET", "/passkeys", params=_params, **kwargs)

    def finish_authentication(
        self, body: models.PasskeyAuthenticationFinishDto, **kwargs: Any
    ) -> models.LoginResponseDto:
        """Finish passkey authentication"""
        return self._request(
            "POST", "/passkeys/authentication/finish", json=body, **kwargs
        )

    def start_authentication(
        self, **kwargs: Any
    ) -> models.PasskeyAuthenticationOptionsDto:
        """Start passkey authentication"""
        return self._request("POST", "/passkeys/authentication/start", **kwargs)

    def finish_registration(
        self, body: models.PasskeyRegistrationFinishDto, **kwargs: Any
    ) -> models.PasskeyResponseDto:
        """Finish passkey registration"""
        return self._request(
            "POST", "/passkeys/registration/finish", json=body, **kwargs
        )

    def start_registration(self, **kwargs: Any) -> models.PasskeyRegistrationOptionsDto:
        """Start passkey registration"""
        return self._request("POST", "/passkeys/registration/start", **kwargs)

    def get_passkey(self, id_: str, **kwargs: Any) -> models.PasskeyResponseDto:
        """Retrieve a passkey"""
        return self._request("GET", f"/passkeys/{id_}", **kwargs)

    def update_passkey(
        self, id_: str, body: models.PasskeyUpdateDto, **kwargs: Any
    ) -> models.PasskeyResponseDto:
        """Update a passkey"""
        return self._request("PATCH", f"/passkeys/{id_}", json=body, **kwargs)

    def delete_passkey(self, id_: str, **kwargs: Any) -> None:
        """Delete a passkey"""
        return self._request("DELETE", f"/passkeys/{id_}", **kwargs)

    def get_all_people(
        self,
        closest_asset_id: str | None = None,
        closest_person_id: str | None = None,
        is_favorite: bool | None = None,
        is_hidden: bool | None = None,
        name: str | None = None,
        page: int | None = None,
        shared_by_id: str | None = None,
        shared_with_id: str | None = None,
        size: int | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> models.PeopleResponseDto:
        """Get all people"""
        _params: dict[str, Any] = {}
        if closest_asset_id is not None:
            _params["closestAssetId"] = closest_asset_id
        if closest_person_id is not None:
            _params["closestPersonId"] = closest_person_id
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_hidden is not None:
            _params["isHidden"] = "true" if is_hidden else "false"
        if name is not None:
            _params["name"] = name
        if page is not None:
            _params["page"] = page
        if shared_by_id is not None:
            _params["sharedById"] = shared_by_id
        if shared_with_id is not None:
            _params["sharedWithId"] = shared_with_id
        if size is not None:
            _params["size"] = size
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/people", params=_params, **kwargs)

    def update_people(
        self, body: models.PeopleUpdateDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Update people"""
        return self._request("PUT", "/people", json=body, **kwargs)

    def create_person(
        self, body: models.PersonCreateDto, **kwargs: Any
    ) -> models.PersonResponseDto:
        """Create a person"""
        return self._request("POST", "/people", json=body, **kwargs)

    def delete_people(self, body: models.PeopleDeleteDto, **kwargs: Any) -> None:
        """Delete people"""
        return self._request("DELETE", "/people", json=body, **kwargs)

    def detach_scoped_person(
        self, body: models.DetachScopedPersonDto, **kwargs: Any
    ) -> None:
        """Detach a scoped person profile"""
        return self._request("POST", "/people/detach-profile", json=body, **kwargs)

    def get_people_face_statistics(
        self,
        closest_asset_id: str | None = None,
        closest_person_id: str | None = None,
        is_favorite: bool | None = None,
        is_hidden: bool | None = None,
        name: str | None = None,
        page: int | None = None,
        shared_by_id: str | None = None,
        shared_with_id: str | None = None,
        size: int | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> models.PeopleFaceStatisticsResponseDto:
        """Get people face statistics"""
        _params: dict[str, Any] = {}
        if closest_asset_id is not None:
            _params["closestAssetId"] = closest_asset_id
        if closest_person_id is not None:
            _params["closestPersonId"] = closest_person_id
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_hidden is not None:
            _params["isHidden"] = "true" if is_hidden else "false"
        if name is not None:
            _params["name"] = name
        if page is not None:
            _params["page"] = page
        if shared_by_id is not None:
            _params["sharedById"] = shared_by_id
        if shared_with_id is not None:
            _params["sharedWithId"] = shared_with_id
        if size is not None:
            _params["size"] = size
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/people/face-statistics", params=_params, **kwargs)

    def merge_people(
        self, body: models.MergePersonDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Merge people"""
        return self._request("POST", "/people/merge", json=body, **kwargs)

    def merge_scoped_people(
        self, body: models.MergeScopedPeopleDto, **kwargs: Any
    ) -> None:
        """Merge scoped people by identity"""
        return self._request("POST", "/people/same-person", json=body, **kwargs)

    def get_people_statistics(
        self,
        closest_asset_id: str | None = None,
        closest_person_id: str | None = None,
        is_favorite: bool | None = None,
        is_hidden: bool | None = None,
        name: str | None = None,
        page: int | None = None,
        shared_by_id: str | None = None,
        shared_with_id: str | None = None,
        size: int | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> models.PeopleStatisticsResponseDto:
        """Get people statistics"""
        _params: dict[str, Any] = {}
        if closest_asset_id is not None:
            _params["closestAssetId"] = closest_asset_id
        if closest_person_id is not None:
            _params["closestPersonId"] = closest_person_id
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_hidden is not None:
            _params["isHidden"] = "true" if is_hidden else "false"
        if name is not None:
            _params["name"] = name
        if page is not None:
            _params["page"] = page
        if shared_by_id is not None:
            _params["sharedById"] = shared_by_id
        if shared_with_id is not None:
            _params["sharedWithId"] = shared_with_id
        if size is not None:
            _params["size"] = size
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/people/statistics", params=_params, **kwargs)

    def get_users_for_people(
        self,
        direction: models.SharingDirection | None = None,
        person_id: str | None = None,
        role: models.PersonUserRole | None = None,
        shared_by_id: str | None = None,
        shared_with_id: str | None = None,
        **kwargs: Any,
    ) -> models.PersonUsersResponseDto:
        """Get people access"""
        _params: dict[str, Any] = {}
        if direction is not None:
            _params["direction"] = direction
        if person_id is not None:
            _params["personId"] = person_id
        if role is not None:
            _params["role"] = role
        if shared_by_id is not None:
            _params["sharedById"] = shared_by_id
        if shared_with_id is not None:
            _params["sharedWithId"] = shared_with_id
        return self._request("GET", "/people/users", params=_params, **kwargs)

    def upsert_people_users(
        self, body: models.PeopleUsersUpsertDto, **kwargs: Any
    ) -> Any:
        """Upsert user access"""
        return self._request("PUT", "/people/users", json=body, **kwargs)

    def remove_users_from_people(
        self, body: models.PersonUsersDeleteDto, **kwargs: Any
    ) -> Any:
        """Remove users from people"""
        return self._request("DELETE", "/people/users", json=body, **kwargs)

    def get_person(self, id_: str, **kwargs: Any) -> models.PersonResponseDto:
        """Get a person"""
        return self._request("GET", f"/people/{id_}", **kwargs)

    def update_person(
        self, id_: str, body: models.PersonUpdateDto, **kwargs: Any
    ) -> models.PersonResponseDto:
        """Update person"""
        return self._request("PUT", f"/people/{id_}", json=body, **kwargs)

    def delete_person(
        self, id_: str, body: models.PersonDeleteDto, **kwargs: Any
    ) -> None:
        """Delete person"""
        return self._request("DELETE", f"/people/{id_}", json=body, **kwargs)

    def get_person_face_suggestions(
        self, id_: str, page: int | None = None, size: int | None = None, **kwargs: Any
    ) -> models.PersonFaceSuggestionPageResponseDto:
        """Get face suggestions for a person"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        return self._request(
            "GET", f"/people/{id_}/face-suggestions", params=_params, **kwargs
        )

    def confirm_person_face_suggestion(
        self, asset_face_id: str, id_: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Confirm a face suggestion"""
        return self._request(
            "POST", f"/people/{id_}/face-suggestions/{asset_face_id}/confirm", **kwargs
        )

    def dismiss_person_face_suggestion(
        self, asset_face_id: str, id_: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Dismiss a face suggestion"""
        return self._request(
            "POST", f"/people/{id_}/face-suggestions/{asset_face_id}/dismiss", **kwargs
        )

    def ignore_person_face_suggestion(
        self, asset_face_id: str, id_: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Ignore a face suggestion"""
        return self._request(
            "POST", f"/people/{id_}/face-suggestions/{asset_face_id}/ignore", **kwargs
        )

    def reject_person_face_suggestion(
        self, asset_face_id: str, id_: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Reject a face suggestion"""
        return self._request(
            "POST", f"/people/{id_}/face-suggestions/{asset_face_id}/reject", **kwargs
        )

    def get_person_faces(
        self, id_: str, page: int | None = None, size: int | None = None, **kwargs: Any
    ) -> models.PersonFacePageResponseDto:
        """Get person faces"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        return self._request("GET", f"/people/{id_}/faces", params=_params, **kwargs)

    def get_person_face_thumbnail(self, face_id: str, id_: str, **kwargs: Any) -> Any:
        """Get person face thumbnail"""
        return self._request(
            "GET", f"/people/{id_}/faces/{face_id}/thumbnail", **kwargs
        )

    def merge_person_legacy(
        self, id_: str, body: models.MergePersonDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Merge people"""
        return self._request("POST", f"/people/{id_}/merge", json=body, **kwargs)

    def reassign_faces(
        self, id_: str, body: models.AssetFaceUpdateDto, **kwargs: Any
    ) -> list[models.PersonResponseDto]:
        """Reassign faces"""
        return self._request("PUT", f"/people/{id_}/reassign", json=body, **kwargs)

    def update_representative_face(
        self, id_: str, body: models.RepresentativeFaceUpdateDto, **kwargs: Any
    ) -> models.PersonResponseDto:
        """Update representative face"""
        return self._request(
            "PUT", f"/people/{id_}/representative-face", json=body, **kwargs
        )

    def get_person_statistics(
        self, id_: str, **kwargs: Any
    ) -> models.PersonStatisticsResponseDto:
        """Get person statistics"""
        return self._request("GET", f"/people/{id_}/statistics", **kwargs)

    def get_person_thumbnail(self, id_: str, **kwargs: Any) -> Any:
        """Get person thumbnail"""
        return self._request("GET", f"/people/{id_}/thumbnail", **kwargs)

    def search_plugins(
        self,
        description: str | None = None,
        enabled: bool | None = None,
        id_: str | None = None,
        name: str | None = None,
        title: str | None = None,
        version: str | None = None,
        **kwargs: Any,
    ) -> list[models.PluginResponseDto]:
        """List all plugins"""
        _params: dict[str, Any] = {}
        if description is not None:
            _params["description"] = description
        if enabled is not None:
            _params["enabled"] = "true" if enabled else "false"
        if id_ is not None:
            _params["id"] = id_
        if name is not None:
            _params["name"] = name
        if title is not None:
            _params["title"] = title
        if version is not None:
            _params["version"] = version
        return self._request("GET", "/plugins", params=_params, **kwargs)

    def search_plugin_methods(
        self,
        description: str | None = None,
        enabled: bool | None = None,
        id_: str | None = None,
        name: str | None = None,
        plugin_name: str | None = None,
        plugin_version: str | None = None,
        title: str | None = None,
        trigger: models.WorkflowTrigger | None = None,
        type_: models.WorkflowType | None = None,
        **kwargs: Any,
    ) -> list[models.PluginMethodResponseDto]:
        """Retrieve plugin methods"""
        _params: dict[str, Any] = {}
        if description is not None:
            _params["description"] = description
        if enabled is not None:
            _params["enabled"] = "true" if enabled else "false"
        if id_ is not None:
            _params["id"] = id_
        if name is not None:
            _params["name"] = name
        if plugin_name is not None:
            _params["pluginName"] = plugin_name
        if plugin_version is not None:
            _params["pluginVersion"] = plugin_version
        if title is not None:
            _params["title"] = title
        if trigger is not None:
            _params["trigger"] = trigger
        if type_ is not None:
            _params["type"] = type_
        return self._request("GET", "/plugins/methods", params=_params, **kwargs)

    def search_plugin_templates(
        self, **kwargs: Any
    ) -> list[models.PluginTemplateResponseDto]:
        """Retrieve workflow templates"""
        return self._request("GET", "/plugins/templates", **kwargs)

    def get_plugin(self, id_: str, **kwargs: Any) -> models.PluginResponseDto:
        """Retrieve a plugin"""
        return self._request("GET", f"/plugins/{id_}", **kwargs)

    def get_public_config(self, **kwargs: Any) -> models.PublicConfigDto:
        """Get the public configuration"""
        return self._request("GET", "/public/config", **kwargs)

    def get_public_config_defaults(self, **kwargs: Any) -> models.PublicConfigDto:
        """Get the public configuration defaults"""
        return self._request("GET", "/public/config/defaults", **kwargs)

    def get_queues(self, **kwargs: Any) -> list[models.QueueResponseDto]:
        """List all queues"""
        return self._request("GET", "/queues", **kwargs)

    def get_queue(
        self, name: models.QueueName, **kwargs: Any
    ) -> models.QueueResponseDto:
        """Retrieve a queue"""
        return self._request("GET", f"/queues/{name}", **kwargs)

    def update_queue(
        self, name: models.QueueName, body: models.QueueUpdateDto, **kwargs: Any
    ) -> models.QueueResponseDto:
        """Update a queue"""
        return self._request("PUT", f"/queues/{name}", json=body, **kwargs)

    def get_queue_jobs(
        self,
        name: models.QueueName,
        status: list[models.QueueJobStatus] | None = None,
        **kwargs: Any,
    ) -> list[models.QueueJobResponseDto]:
        """Retrieve queue jobs"""
        _params: dict[str, Any] = {}
        if status is not None:
            _params["status"] = status
        return self._request("GET", f"/queues/{name}/jobs", params=_params, **kwargs)

    def empty_queue(
        self, name: models.QueueName, body: models.QueueDeleteDto, **kwargs: Any
    ) -> None:
        """Empty a queue"""
        return self._request("DELETE", f"/queues/{name}/jobs", json=body, **kwargs)

    def get_assets_by_city(self, **kwargs: Any) -> list[models.AssetResponseDto]:
        """Retrieve assets by city"""
        return self._request("GET", "/search/cities", **kwargs)

    def get_explore_data(self, **kwargs: Any) -> list[models.SearchExploreResponseDto]:
        """Retrieve explore data"""
        return self._request("GET", "/search/explore", **kwargs)

    def search_large_assets(
        self,
        album_ids: list[str] | None = None,
        city: str | None = None,
        country: str | None = None,
        created_after: str | None = None,
        created_before: str | None = None,
        is_encoded: bool | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_motion: bool | None = None,
        is_not_in_album: bool | None = None,
        is_offline: bool | None = None,
        lens_model: str | None = None,
        library_id: str | None = None,
        library_view: models.LibraryView | None = None,
        make: str | None = None,
        min_file_size: int | None = None,
        model: str | None = None,
        ocr: str | None = None,
        owner_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        size: int | None = None,
        space_id: str | None = None,
        space_person_ids: list[str] | None = None,
        state: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        trashed_after: str | None = None,
        trashed_before: str | None = None,
        type_: models.AssetTypeEnum | None = None,
        updated_after: str | None = None,
        updated_before: str | None = None,
        visibility: models.AssetVisibility | None = None,
        with_deleted: bool | None = None,
        with_exif: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[models.AssetResponseDto]:
        """Search large assets"""
        _params: dict[str, Any] = {}
        if album_ids is not None:
            _params["albumIds"] = album_ids
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if created_after is not None:
            _params["createdAfter"] = created_after
        if created_before is not None:
            _params["createdBefore"] = created_before
        if is_encoded is not None:
            _params["isEncoded"] = "true" if is_encoded else "false"
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_motion is not None:
            _params["isMotion"] = "true" if is_motion else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if is_offline is not None:
            _params["isOffline"] = "true" if is_offline else "false"
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if library_id is not None:
            _params["libraryId"] = library_id
        if library_view is not None:
            _params["libraryView"] = library_view
        if make is not None:
            _params["make"] = make
        if min_file_size is not None:
            _params["minFileSize"] = min_file_size
        if model is not None:
            _params["model"] = model
        if ocr is not None:
            _params["ocr"] = ocr
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if size is not None:
            _params["size"] = size
        if space_id is not None:
            _params["spaceId"] = space_id
        if space_person_ids is not None:
            _params["spacePersonIds"] = space_person_ids
        if state is not None:
            _params["state"] = state
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if trashed_after is not None:
            _params["trashedAfter"] = trashed_after
        if trashed_before is not None:
            _params["trashedBefore"] = trashed_before
        if type_ is not None:
            _params["type"] = type_
        if updated_after is not None:
            _params["updatedAfter"] = updated_after
        if updated_before is not None:
            _params["updatedBefore"] = updated_before
        if visibility is not None:
            _params["visibility"] = visibility
        if with_deleted is not None:
            _params["withDeleted"] = "true" if with_deleted else "false"
        if with_exif is not None:
            _params["withExif"] = "true" if with_exif else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("POST", "/search/large-assets", params=_params, **kwargs)

    def search_assets(
        self,
        body: models.MetadataSearchDto,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> models.SearchResponseDto:
        """Search assets by metadata"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "POST", "/search/metadata", params=_params, json=body, **kwargs
        )

    def get_search_options(
        self, body: models.SearchOptionsRequestDto, **kwargs: Any
    ) -> models.SearchOptionsResponseDto:
        """Search filter options with counts"""
        return self._request("POST", "/search/options", json=body, **kwargs)

    def search_person(
        self,
        name: str,
        with_hidden: bool | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[models.PersonResponseDto]:
        """Search people"""
        _params: dict[str, Any] = {}
        _params["name"] = name
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/search/person", params=_params, **kwargs)

    def search_places(self, name: str, **kwargs: Any) -> list[models.PlacesResponseDto]:
        """Search places"""
        _params: dict[str, Any] = {}
        _params["name"] = name
        return self._request("GET", "/search/places", params=_params, **kwargs)

    def search_random(
        self, body: models.RandomSearchDto, **kwargs: Any
    ) -> list[models.AssetResponseDto]:
        """Search random assets"""
        return self._request("POST", "/search/random", json=body, **kwargs)

    def search_smart(
        self, body: models.SmartSearchDto, **kwargs: Any
    ) -> models.SearchResponseDto:
        """Smart asset search"""
        return self._request("POST", "/search/smart", json=body, **kwargs)

    def search_smart_facets(
        self, body: models.SmartSearchFacetsDto, **kwargs: Any
    ) -> models.SmartSearchFacetsResponseDto:
        """Smart asset search facets"""
        return self._request("POST", "/search/smart/facets", json=body, **kwargs)

    def search_asset_statistics(
        self, body: models.StatisticsSearchDto, **kwargs: Any
    ) -> models.SearchStatisticsResponseDto:
        """Search asset statistics"""
        return self._request("POST", "/search/statistics", json=body, **kwargs)

    def get_search_suggestions(
        self,
        type_: models.SearchSuggestionType,
        album_id: str | None = None,
        city: str | None = None,
        country: str | None = None,
        include_null: bool | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        lens_model: str | None = None,
        make: str | None = None,
        media_type: models.AssetTypeEnum | None = None,
        model: str | None = None,
        owner_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        space_id: str | None = None,
        state: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[str]:
        """Retrieve search suggestions"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if include_null is not None:
            _params["includeNull"] = "true" if include_null else "false"
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if make is not None:
            _params["make"] = make
        if media_type is not None:
            _params["mediaType"] = media_type
        if model is not None:
            _params["model"] = model
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if space_id is not None:
            _params["spaceId"] = space_id
        if state is not None:
            _params["state"] = state
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        _params["type"] = type_
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request("GET", "/search/suggestions", params=_params, **kwargs)

    def get_filter_suggestions(
        self,
        album_id: str | None = None,
        city: str | None = None,
        country: str | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        lens_model: str | None = None,
        make: str | None = None,
        media_type: models.AssetTypeEnum | None = None,
        model: str | None = None,
        owner_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        space_id: str | None = None,
        state: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> models.FilterSuggestionsResponseDto:
        """Retrieve dynamic filter suggestions"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if make is not None:
            _params["make"] = make
        if media_type is not None:
            _params["mediaType"] = media_type
        if model is not None:
            _params["model"] = model
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if space_id is not None:
            _params["spaceId"] = space_id
        if state is not None:
            _params["state"] = state
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request(
            "GET", "/search/suggestions/filters", params=_params, **kwargs
        )

    def get_tag_suggestions(
        self,
        space_id: str | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        with_shared_spaces: bool | None = None,
        **kwargs: Any,
    ) -> list[models.TagSuggestionResponseDto]:
        """Retrieve tag suggestions"""
        _params: dict[str, Any] = {}
        if space_id is not None:
            _params["spaceId"] = space_id
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        return self._request(
            "GET", "/search/suggestions/tags", params=_params, **kwargs
        )

    def get_about_info(self, **kwargs: Any) -> models.ServerAboutResponseDto:
        """Get server information"""
        return self._request("GET", "/server/about", **kwargs)

    def get_apk_links(self, **kwargs: Any) -> models.ServerApkLinksDto:
        """Get APK links"""
        return self._request("GET", "/server/apk-links", **kwargs)

    def get_server_config(self, **kwargs: Any) -> models.ServerConfigDto:
        """Get config"""
        return self._request("GET", "/server/config", **kwargs)

    def get_server_features(self, **kwargs: Any) -> models.ServerFeaturesDto:
        """Get features"""
        return self._request("GET", "/server/features", **kwargs)

    def get_server_license(self, **kwargs: Any) -> models.LicenseResponseDto:
        """Get product key"""
        return self._request("GET", "/server/license", **kwargs)

    def set_server_license(
        self, body: models.LicenseKeyDto, **kwargs: Any
    ) -> models.LicenseResponseDto:
        """Set server product key"""
        return self._request("PUT", "/server/license", json=body, **kwargs)

    def delete_server_license(self, **kwargs: Any) -> None:
        """Delete server product key"""
        return self._request("DELETE", "/server/license", **kwargs)

    def get_supported_media_types(
        self, **kwargs: Any
    ) -> models.ServerMediaTypesResponseDto:
        """Get supported media types"""
        return self._request("GET", "/server/media-types", **kwargs)

    def get_ml_health(self, **kwargs: Any) -> models.ServerMlHealthResponseDto:
        """Smart search health"""
        return self._request("GET", "/server/ml-health", **kwargs)

    def ping_server(self, **kwargs: Any) -> models.ServerPingResponse:
        """Ping"""
        return self._request("GET", "/server/ping", **kwargs)

    def get_server_statistics(self, **kwargs: Any) -> models.ServerStatsResponseDto:
        """Get statistics"""
        return self._request("GET", "/server/statistics", **kwargs)

    def get_storage(self, **kwargs: Any) -> models.ServerStorageResponseDto:
        """Get storage"""
        return self._request("GET", "/server/storage", **kwargs)

    def get_server_version(self, **kwargs: Any) -> models.ServerVersionResponseDto:
        """Get server version"""
        return self._request("GET", "/server/version", **kwargs)

    def get_version_check(self, **kwargs: Any) -> models.VersionCheckStateResponseDto:
        """Get version check status"""
        return self._request("GET", "/server/version-check", **kwargs)

    def get_version_history(
        self, **kwargs: Any
    ) -> list[models.ServerVersionHistoryResponseDto]:
        """Get version history"""
        return self._request("GET", "/server/version-history", **kwargs)

    def get_sessions(self, **kwargs: Any) -> list[models.SessionResponseDto]:
        """Retrieve sessions"""
        return self._request("GET", "/sessions", **kwargs)

    def create_session(
        self, body: models.SessionCreateDto, **kwargs: Any
    ) -> models.SessionCreateResponseDto:
        """Create a session"""
        return self._request("POST", "/sessions", json=body, **kwargs)

    def delete_all_sessions(self, **kwargs: Any) -> None:
        """Delete all sessions"""
        return self._request("DELETE", "/sessions", **kwargs)

    def update_session(
        self, id_: str, body: models.SessionUpdateDto, **kwargs: Any
    ) -> models.SessionResponseDto:
        """Update a session"""
        return self._request("PUT", f"/sessions/{id_}", json=body, **kwargs)

    def delete_session(self, id_: str, **kwargs: Any) -> None:
        """Delete a session"""
        return self._request("DELETE", f"/sessions/{id_}", **kwargs)

    def lock_session(self, id_: str, **kwargs: Any) -> None:
        """Lock a session"""
        return self._request("POST", f"/sessions/{id_}/lock", **kwargs)

    def get_all_shared_links(
        self, album_id: str | None = None, id_: str | None = None, **kwargs: Any
    ) -> list[models.SharedLinkResponseDto]:
        """Retrieve all shared links"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if id_ is not None:
            _params["id"] = id_
        return self._request("GET", "/shared-links", params=_params, **kwargs)

    def create_shared_link(
        self, body: models.SharedLinkCreateDto, **kwargs: Any
    ) -> models.SharedLinkResponseDto:
        """Create a shared link"""
        return self._request("POST", "/shared-links", json=body, **kwargs)

    def shared_link_login(
        self,
        body: models.SharedLinkLoginDto,
        key: str | None = None,
        slug: str | None = None,
        **kwargs: Any,
    ) -> models.SharedLinkResponseDto:
        """Shared link login"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request(
            "POST", "/shared-links/login", params=_params, json=body, **kwargs
        )

    def get_my_shared_link(
        self, key: str | None = None, slug: str | None = None, **kwargs: Any
    ) -> models.SharedLinkResponseDto:
        """Retrieve current shared link"""
        _params: dict[str, Any] = {}
        if key is not None:
            _params["key"] = key
        if slug is not None:
            _params["slug"] = slug
        return self._request("GET", "/shared-links/me", params=_params, **kwargs)

    def get_shared_link_by_id(
        self, id_: str, **kwargs: Any
    ) -> models.SharedLinkResponseDto:
        """Retrieve a shared link"""
        return self._request("GET", f"/shared-links/{id_}", **kwargs)

    def update_shared_link(
        self, id_: str, body: models.SharedLinkEditDto, **kwargs: Any
    ) -> models.SharedLinkResponseDto:
        """Update a shared link"""
        return self._request("PATCH", f"/shared-links/{id_}", json=body, **kwargs)

    def remove_shared_link(self, id_: str, **kwargs: Any) -> None:
        """Delete a shared link"""
        return self._request("DELETE", f"/shared-links/{id_}", **kwargs)

    def add_shared_link_assets(
        self, id_: str, body: models.AssetIdsDto, **kwargs: Any
    ) -> list[models.AssetIdsResponseDto]:
        """Add assets to a shared link"""
        return self._request("PUT", f"/shared-links/{id_}/assets", json=body, **kwargs)

    def remove_shared_link_assets(
        self, id_: str, body: models.AssetIdsDto, **kwargs: Any
    ) -> list[models.AssetIdsResponseDto]:
        """Remove assets from a shared link"""
        return self._request(
            "DELETE", f"/shared-links/{id_}/assets", json=body, **kwargs
        )

    def get_all_spaces(self, **kwargs: Any) -> list[models.SharedSpaceResponseDto]:
        """Get all shared spaces"""
        return self._request("GET", "/shared-spaces", **kwargs)

    def create_space(
        self, body: models.SharedSpaceCreateDto, **kwargs: Any
    ) -> models.SharedSpaceResponseDto:
        """Create a shared space"""
        return self._request("POST", "/shared-spaces", json=body, **kwargs)

    def get_space(self, id_: str, **kwargs: Any) -> models.SharedSpaceResponseDto:
        """Get a shared space"""
        return self._request("GET", f"/shared-spaces/{id_}", **kwargs)

    def update_space(
        self, id_: str, body: models.SharedSpaceUpdateDto, **kwargs: Any
    ) -> models.SharedSpaceResponseDto:
        """Update a shared space"""
        return self._request("PATCH", f"/shared-spaces/{id_}", json=body, **kwargs)

    def remove_space(self, id_: str, **kwargs: Any) -> None:
        """Delete a shared space"""
        return self._request("DELETE", f"/shared-spaces/{id_}", **kwargs)

    def get_space_activities(
        self,
        id_: str,
        limit: int | None = None,
        offset: int | None = None,
        **kwargs: Any,
    ) -> list[models.SharedSpaceActivityResponseDto]:
        """Get space activity feed"""
        _params: dict[str, Any] = {}
        if limit is not None:
            _params["limit"] = limit
        if offset is not None:
            _params["offset"] = offset
        return self._request(
            "GET", f"/shared-spaces/{id_}/activities", params=_params, **kwargs
        )

    def get_shared_space_album_folders(
        self, id_: str, **kwargs: Any
    ) -> list[models.SharedSpaceAlbumFolderDto]:
        """List the album folders of a shared space"""
        return self._request("GET", f"/shared-spaces/{id_}/album-folders", **kwargs)

    def create_shared_space_album_folder(
        self, id_: str, body: models.SharedSpaceAlbumFolderCreateDto, **kwargs: Any
    ) -> models.SharedSpaceAlbumFolderDto:
        """Create an album folder in a shared space"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/album-folders", json=body, **kwargs
        )

    def update_shared_space_album_folder(
        self,
        folder_id: str,
        id_: str,
        body: models.SharedSpaceAlbumFolderUpdateDto,
        **kwargs: Any,
    ) -> None:
        """Rename or move an album folder"""
        return self._request(
            "PATCH",
            f"/shared-spaces/{id_}/album-folders/{folder_id}",
            json=body,
            **kwargs,
        )

    def delete_shared_space_album_folder(
        self, folder_id: str, id_: str, **kwargs: Any
    ) -> None:
        """Delete an album folder"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/album-folders/{folder_id}", **kwargs
        )

    def get_shared_space_albums(
        self, id_: str, **kwargs: Any
    ) -> list[models.SharedSpaceLinkedAlbumDto]:
        """List albums linked to a shared space"""
        return self._request("GET", f"/shared-spaces/{id_}/albums", **kwargs)

    def link_album(
        self, album_id: str, id_: str, folder_id: str | None = None, **kwargs: Any
    ) -> None:
        """Link an album to a shared space"""
        _params: dict[str, Any] = {}
        if folder_id is not None:
            _params["folderId"] = folder_id
        return self._request(
            "PUT", f"/shared-spaces/{id_}/albums/{album_id}", params=_params, **kwargs
        )

    def update_shared_space_album(
        self,
        album_id: str,
        id_: str,
        body: models.SharedSpaceAlbumLinkUpdateDto,
        **kwargs: Any,
    ) -> None:
        """Update a space-album link (showInTimeline)"""
        return self._request(
            "PATCH", f"/shared-spaces/{id_}/albums/{album_id}", json=body, **kwargs
        )

    def unlink_album(self, album_id: str, id_: str, **kwargs: Any) -> None:
        """Unlink an album from a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/albums/{album_id}", **kwargs
        )

    def set_shared_space_album_folder(
        self,
        album_id: str,
        id_: str,
        body: models.SharedSpaceAlbumFolderMoveAlbumDto,
        **kwargs: Any,
    ) -> None:
        """Move a linked album into a folder"""
        return self._request(
            "PUT", f"/shared-spaces/{id_}/albums/{album_id}/folder", json=body, **kwargs
        )

    def update_album_timeline_for_member(
        self,
        album_id: str,
        id_: str,
        body: models.SharedSpaceAlbumMemberTimelineDto,
        **kwargs: Any,
    ) -> None:
        """Hide or show a linked album in the caller's own timeline"""
        return self._request(
            "PATCH",
            f"/shared-spaces/{id_}/albums/{album_id}/me/timeline",
            json=body,
            **kwargs,
        )

    def get_album_timeline_hide_preview(
        self, album_id: str, id_: str, **kwargs: Any
    ) -> models.SharedSpaceTimelineHidePreviewDto:
        """Preview how many of the caller's own photos hiding this album would remove"""
        return self._request(
            "GET",
            f"/shared-spaces/{id_}/albums/{album_id}/timeline-hide-preview",
            **kwargs,
        )

    def add_assets(
        self, id_: str, body: models.SharedSpaceAssetAddDto, **kwargs: Any
    ) -> None:
        """Add assets to a shared space"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/assets", json=body, **kwargs
        )

    def remove_assets(
        self, id_: str, body: models.SharedSpaceAssetRemoveDto, **kwargs: Any
    ) -> list[str]:
        """Remove assets from a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/assets", json=body, **kwargs
        )

    def bulk_add_assets(self, id_: str, **kwargs: Any) -> Any:
        """Add all user assets to a shared space"""
        return self._request("POST", f"/shared-spaces/{id_}/assets/bulk-add", **kwargs)

    def get_shared_space_asset_linked_albums(
        self, id_: str, body: models.SharedSpaceAssetRemoveDto, **kwargs: Any
    ) -> list[models.SharedSpaceAssetLinkedAlbumDto]:
        """List linked albums that contain the given assets"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/assets/linked-albums", json=body, **kwargs
        )

    def get_space_asset_faces(
        self, asset_id: str, id_: str, **kwargs: Any
    ) -> list[models.SpaceAssetFaceResponseDto]:
        """Get the faces on an asset, space-scoped"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/assets/{asset_id}/faces", **kwargs
        )

    def create_space_asset_face(
        self,
        asset_id: str,
        id_: str,
        body: models.SpaceAssetFaceCreateDto,
        **kwargs: Any,
    ) -> models.SpaceAssetFaceResponseDto:
        """Draw a face box on an asset, space-scoped"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/assets/{asset_id}/faces", json=body, **kwargs
        )

    def delete_space_asset_face(
        self, asset_face_id: str, id_: str, **kwargs: Any
    ) -> None:
        """Delete a face box an editor drew in a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/faces/{asset_face_id}", **kwargs
        )

    def link_library(
        self, id_: str, body: models.SharedSpaceLibraryLinkDto, **kwargs: Any
    ) -> None:
        """Link a library to a shared space"""
        return self._request(
            "PUT", f"/shared-spaces/{id_}/libraries", json=body, **kwargs
        )

    def unlink_library(self, id_: str, library_id: str, **kwargs: Any) -> None:
        """Unlink a library from a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/libraries/{library_id}", **kwargs
        )

    def get_space_map_markers(
        self, id_: str, **kwargs: Any
    ) -> list[models.MapMarkerResponseDto]:
        """Get map markers for a shared space"""
        return self._request("GET", f"/shared-spaces/{id_}/map-markers", **kwargs)

    def get_members(
        self, id_: str, **kwargs: Any
    ) -> list[models.SharedSpaceMemberResponseDto]:
        """Get members of a shared space"""
        return self._request("GET", f"/shared-spaces/{id_}/members", **kwargs)

    def add_member(
        self, id_: str, body: models.SharedSpaceMemberCreateDto, **kwargs: Any
    ) -> models.SharedSpaceMemberResponseDto:
        """Add a member to a shared space"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/members", json=body, **kwargs
        )

    def update_member_preferences(
        self, id_: str, body: models.SharedSpaceMemberPreferencesDto, **kwargs: Any
    ) -> models.SharedSpaceMemberResponseDto:
        """Update current member preferences"""
        return self._request(
            "PATCH", f"/shared-spaces/{id_}/members/me/preferences", json=body, **kwargs
        )

    def update_member_timeline(
        self, id_: str, body: models.SharedSpaceMemberTimelineDto, **kwargs: Any
    ) -> models.SharedSpaceMemberResponseDto:
        """Update timeline visibility for current member"""
        return self._request(
            "PATCH", f"/shared-spaces/{id_}/members/me/timeline", json=body, **kwargs
        )

    def update_member(
        self,
        id_: str,
        user_id: str,
        body: models.SharedSpaceMemberUpdateDto,
        **kwargs: Any,
    ) -> models.SharedSpaceMemberResponseDto:
        """Update a member in a shared space"""
        return self._request(
            "PATCH", f"/shared-spaces/{id_}/members/{user_id}", json=body, **kwargs
        )

    def remove_member(self, id_: str, user_id: str, **kwargs: Any) -> None:
        """Remove a member from a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/members/{user_id}", **kwargs
        )

    def update_member_metadata_contribution(
        self,
        id_: str,
        user_id: str,
        body: models.SharedSpaceMemberMetadataContributionDto,
        **kwargs: Any,
    ) -> models.SharedSpaceMemberResponseDto:
        """Disable member person metadata contribution"""
        return self._request(
            "PATCH",
            f"/shared-spaces/{id_}/members/{user_id}/metadata-contribution",
            json=body,
            **kwargs,
        )

    def get_space_people(
        self,
        id_: str,
        limit: int | None = None,
        name: str | None = None,
        named: bool | None = None,
        offset: int | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        **kwargs: Any,
    ) -> list[models.SharedSpacePersonResponseDto]:
        """Get people in a shared space"""
        _params: dict[str, Any] = {}
        if limit is not None:
            _params["limit"] = limit
        if name is not None:
            _params["name"] = name
        if named is not None:
            _params["named"] = "true" if named else "false"
        if offset is not None:
            _params["offset"] = offset
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        return self._request(
            "GET", f"/shared-spaces/{id_}/people", params=_params, **kwargs
        )

    def create_space_person(
        self, id_: str, body: models.SharedSpacePersonCreateDto, **kwargs: Any
    ) -> models.SharedSpacePersonResponseDto:
        """Create a person in a shared space"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/people", json=body, **kwargs
        )

    def deduplicate_space_people(self, id_: str, **kwargs: Any) -> None:
        """Deduplicate people in a shared space"""
        return self._request(
            "POST", f"/shared-spaces/{id_}/people/deduplicate", **kwargs
        )

    def get_space_people_face_statistics(
        self,
        id_: str,
        limit: int | None = None,
        name: str | None = None,
        named: bool | None = None,
        offset: int | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        **kwargs: Any,
    ) -> models.PeopleFaceStatisticsResponseDto:
        """Get people face statistics in a shared space"""
        _params: dict[str, Any] = {}
        if limit is not None:
            _params["limit"] = limit
        if name is not None:
            _params["name"] = name
        if named is not None:
            _params["named"] = "true" if named else "false"
        if offset is not None:
            _params["offset"] = offset
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        return self._request(
            "GET",
            f"/shared-spaces/{id_}/people/face-statistics",
            params=_params,
            **kwargs,
        )

    def get_space_people_statistics(
        self,
        id_: str,
        limit: int | None = None,
        name: str | None = None,
        named: bool | None = None,
        offset: int | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: str | None = None,
        with_hidden: bool | None = None,
        **kwargs: Any,
    ) -> models.SharedSpacePeopleStatisticsResponseDto:
        """Get people statistics in a shared space"""
        _params: dict[str, Any] = {}
        if limit is not None:
            _params["limit"] = limit
        if name is not None:
            _params["name"] = name
        if named is not None:
            _params["named"] = "true" if named else "false"
        if offset is not None:
            _params["offset"] = offset
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if type_ is not None:
            _params["type"] = type_
        if with_hidden is not None:
            _params["withHidden"] = "true" if with_hidden else "false"
        return self._request(
            "GET", f"/shared-spaces/{id_}/people/statistics", params=_params, **kwargs
        )

    def get_space_person(
        self, id_: str, person_id: str, **kwargs: Any
    ) -> models.SharedSpacePersonResponseDto:
        """Get a person in a shared space"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/people/{person_id}", **kwargs
        )

    def update_space_person(
        self,
        id_: str,
        person_id: str,
        body: models.SharedSpacePersonUpdateDto,
        **kwargs: Any,
    ) -> models.SharedSpacePersonResponseDto:
        """Update a person in a shared space"""
        return self._request(
            "PUT", f"/shared-spaces/{id_}/people/{person_id}", json=body, **kwargs
        )

    def delete_space_person(self, id_: str, person_id: str, **kwargs: Any) -> None:
        """Delete a person from a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/people/{person_id}", **kwargs
        )

    def set_space_person_alias(
        self,
        id_: str,
        person_id: str,
        body: models.SharedSpacePersonAliasDto,
        **kwargs: Any,
    ) -> None:
        """Set a person alias in a shared space"""
        return self._request(
            "PUT", f"/shared-spaces/{id_}/people/{person_id}/alias", json=body, **kwargs
        )

    def delete_space_person_alias(
        self, id_: str, person_id: str, **kwargs: Any
    ) -> None:
        """Delete a person alias in a shared space"""
        return self._request(
            "DELETE", f"/shared-spaces/{id_}/people/{person_id}/alias", **kwargs
        )

    def get_space_person_assets(
        self, id_: str, person_id: str, **kwargs: Any
    ) -> list[str]:
        """Get assets for a person in a shared space"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/people/{person_id}/assets", **kwargs
        )

    def get_space_person_face_suggestions(
        self,
        id_: str,
        person_id: str,
        page: int | None = None,
        size: int | None = None,
        **kwargs: Any,
    ) -> models.PersonFaceSuggestionPageResponseDto:
        """Get face suggestions for a person in a shared space"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        return self._request(
            "GET",
            f"/shared-spaces/{id_}/people/{person_id}/face-suggestions",
            params=_params,
            **kwargs,
        )

    def confirm_space_person_face_suggestion(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Confirm a face suggestion for a person in a shared space"""
        return self._request(
            "POST",
            f"/shared-spaces/{id_}/people/{person_id}/face-suggestions/{asset_face_id}/confirm",
            **kwargs,
        )

    def dismiss_space_person_face_suggestion(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Dismiss a face suggestion for a person in a shared space"""
        return self._request(
            "POST",
            f"/shared-spaces/{id_}/people/{person_id}/face-suggestions/{asset_face_id}/dismiss",
            **kwargs,
        )

    def ignore_space_person_face_suggestion(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Ignore a face suggestion for a person in a shared space"""
        return self._request(
            "POST",
            f"/shared-spaces/{id_}/people/{person_id}/face-suggestions/{asset_face_id}/ignore",
            **kwargs,
        )

    def reject_space_person_face_suggestion(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Reject a face suggestion for a person in a shared space"""
        return self._request(
            "POST",
            f"/shared-spaces/{id_}/people/{person_id}/face-suggestions/{asset_face_id}/reject",
            **kwargs,
        )

    def get_space_person_faces(
        self,
        id_: str,
        person_id: str,
        page: int | None = None,
        size: int | None = None,
        **kwargs: Any,
    ) -> models.PersonFacePageResponseDto:
        """Get space person faces"""
        _params: dict[str, Any] = {}
        if page is not None:
            _params["page"] = page
        if size is not None:
            _params["size"] = size
        return self._request(
            "GET",
            f"/shared-spaces/{id_}/people/{person_id}/faces",
            params=_params,
            **kwargs,
        )

    def attach_space_person_face(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Assign a face to a person in a shared space"""
        return self._request(
            "PUT",
            f"/shared-spaces/{id_}/people/{person_id}/faces/{asset_face_id}",
            **kwargs,
        )

    def detach_space_person_face(
        self, asset_face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> models.FaceSuggestionActionResponseDto:
        """Detach a face from a person in a shared space"""
        return self._request(
            "DELETE",
            f"/shared-spaces/{id_}/people/{person_id}/faces/{asset_face_id}",
            **kwargs,
        )

    def get_space_person_face_thumbnail(
        self, face_id: str, id_: str, person_id: str, **kwargs: Any
    ) -> Any:
        """Get space person face thumbnail"""
        return self._request(
            "GET",
            f"/shared-spaces/{id_}/people/{person_id}/faces/{face_id}/thumbnail",
            **kwargs,
        )

    def merge_space_people(
        self,
        id_: str,
        person_id: str,
        body: models.SharedSpacePersonMergeDto,
        **kwargs: Any,
    ) -> None:
        """Merge people in a shared space"""
        return self._request(
            "POST",
            f"/shared-spaces/{id_}/people/{person_id}/merge",
            json=body,
            **kwargs,
        )

    def update_space_person_representative_face(
        self,
        id_: str,
        person_id: str,
        body: models.SpaceRepresentativeFaceUpdateDto,
        **kwargs: Any,
    ) -> models.SharedSpacePersonResponseDto:
        """Update space person representative face"""
        return self._request(
            "PUT",
            f"/shared-spaces/{id_}/people/{person_id}/representative-face",
            json=body,
            **kwargs,
        )

    def get_space_person_statistics(
        self, id_: str, person_id: str, **kwargs: Any
    ) -> models.PersonStatisticsResponseDto:
        """Get space person statistics"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/people/{person_id}/statistics", **kwargs
        )

    def get_space_person_thumbnail(
        self, id_: str, person_id: str, **kwargs: Any
    ) -> Any:
        """Get a space person thumbnail"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/people/{person_id}/thumbnail", **kwargs
        )

    def get_timeline_hide_preview(
        self, id_: str, **kwargs: Any
    ) -> models.SharedSpaceTimelineHidePreviewDto:
        """Preview how many of the caller's own photos hiding this space would remove"""
        return self._request(
            "GET", f"/shared-spaces/{id_}/timeline-hide-preview", **kwargs
        )

    def mark_space_viewed(self, id_: str, **kwargs: Any) -> None:
        """Mark space as viewed"""
        return self._request("PATCH", f"/shared-spaces/{id_}/view", **kwargs)

    def search_stacks(
        self, primary_asset_id: str | None = None, **kwargs: Any
    ) -> list[models.StackResponseDto]:
        """Retrieve stacks"""
        _params: dict[str, Any] = {}
        if primary_asset_id is not None:
            _params["primaryAssetId"] = primary_asset_id
        return self._request("GET", "/stacks", params=_params, **kwargs)

    def create_stack(
        self, body: models.StackCreateDto, **kwargs: Any
    ) -> models.StackResponseDto:
        """Create a stack"""
        return self._request("POST", "/stacks", json=body, **kwargs)

    def delete_stacks(self, body: models.BulkIdsDto, **kwargs: Any) -> None:
        """Delete stacks"""
        return self._request("DELETE", "/stacks", json=body, **kwargs)

    def get_stack(self, id_: str, **kwargs: Any) -> models.StackResponseDto:
        """Retrieve a stack"""
        return self._request("GET", f"/stacks/{id_}", **kwargs)

    def update_stack(
        self, id_: str, body: models.StackUpdateDto, **kwargs: Any
    ) -> models.StackResponseDto:
        """Update a stack"""
        return self._request("PUT", f"/stacks/{id_}", json=body, **kwargs)

    def delete_stack(self, id_: str, **kwargs: Any) -> None:
        """Delete a stack"""
        return self._request("DELETE", f"/stacks/{id_}", **kwargs)

    def remove_asset_from_stack(self, asset_id: str, id_: str, **kwargs: Any) -> None:
        """Remove an asset from a stack"""
        return self._request("DELETE", f"/stacks/{id_}/assets/{asset_id}", **kwargs)

    def get_estimate(
        self, direction: models.StorageMigrationDirection, **kwargs: Any
    ) -> Any:
        """Get storage migration estimate"""
        _params: dict[str, Any] = {}
        _params["direction"] = direction
        return self._request(
            "GET", "/storage-migration/estimate", params=_params, **kwargs
        )

    def rollback(self, batch_id: str, **kwargs: Any) -> Any:
        """Rollback a storage migration batch"""
        return self._request(
            "POST", f"/storage-migration/rollback/{batch_id}", **kwargs
        )

    def start(self, body: models.StorageMigrationStartDto, **kwargs: Any) -> Any:
        """Start storage migration"""
        return self._request("POST", "/storage-migration/start", json=body, **kwargs)

    def get_status(self, **kwargs: Any) -> Any:
        """Get storage migration status"""
        return self._request("GET", "/storage-migration/status", **kwargs)

    def get_sync_ack(self, **kwargs: Any) -> list[models.SyncAckDto]:
        """Retrieve acknowledgements"""
        return self._request("GET", "/sync/ack", **kwargs)

    def send_sync_ack(self, body: models.SyncAckSetDto, **kwargs: Any) -> None:
        """Acknowledge changes"""
        return self._request("POST", "/sync/ack", json=body, **kwargs)

    def delete_sync_ack(self, body: models.SyncAckDeleteDto, **kwargs: Any) -> None:
        """Delete acknowledgements"""
        return self._request("DELETE", "/sync/ack", json=body, **kwargs)

    def get_sync_stream(self, body: models.SyncStreamDto, **kwargs: Any) -> Any:
        """Stream sync changes"""
        return self._request("POST", "/sync/stream", json=body, **kwargs)

    def get_config(self, **kwargs: Any) -> models.AdminConfigDto:
        """Get system configuration"""
        return self._request("GET", "/system-config", **kwargs)

    def update_config(
        self, body: models.AdminConfigDto, **kwargs: Any
    ) -> models.AdminConfigDto:
        """Update system configuration"""
        return self._request("PUT", "/system-config", json=body, **kwargs)

    def get_config_defaults(self, **kwargs: Any) -> models.AdminConfigDto:
        """Get system configuration defaults"""
        return self._request("GET", "/system-config/defaults", **kwargs)

    def get_storage_template_options(
        self, **kwargs: Any
    ) -> models.SystemConfigTemplateStorageOptionDto:
        """Get storage template options"""
        return self._request("GET", "/system-config/storage-template-options", **kwargs)

    def get_admin_onboarding(self, **kwargs: Any) -> models.AdminOnboardingUpdateDto:
        """Retrieve admin onboarding"""
        return self._request("GET", "/system-metadata/admin-onboarding", **kwargs)

    def update_admin_onboarding(
        self, body: models.AdminOnboardingUpdateDto, **kwargs: Any
    ) -> None:
        """Update admin onboarding"""
        return self._request(
            "POST", "/system-metadata/admin-onboarding", json=body, **kwargs
        )

    def get_reverse_geocoding_state(
        self, **kwargs: Any
    ) -> models.ReverseGeocodingStateResponseDto:
        """Retrieve reverse geocoding state"""
        return self._request(
            "GET", "/system-metadata/reverse-geocoding-state", **kwargs
        )

    def get_version_check_state(
        self, **kwargs: Any
    ) -> models.VersionCheckStateResponseDto:
        """Retrieve version check state"""
        return self._request("GET", "/system-metadata/version-check-state", **kwargs)

    def get_all_tags(self, **kwargs: Any) -> list[models.TagResponseDto]:
        """Retrieve tags"""
        return self._request("GET", "/tags", **kwargs)

    def upsert_tags(
        self, body: models.TagUpsertDto, **kwargs: Any
    ) -> list[models.TagResponseDto]:
        """Upsert tags"""
        return self._request("PUT", "/tags", json=body, **kwargs)

    def create_tag(
        self, body: models.TagCreateDto, **kwargs: Any
    ) -> models.TagResponseDto:
        """Create a tag"""
        return self._request("POST", "/tags", json=body, **kwargs)

    def bulk_tag_assets(
        self, body: models.TagBulkAssetsDto, **kwargs: Any
    ) -> models.TagBulkAssetsResponseDto:
        """Tag assets"""
        return self._request("PUT", "/tags/assets", json=body, **kwargs)

    def get_tag_by_id(self, id_: str, **kwargs: Any) -> models.TagResponseDto:
        """Retrieve a tag"""
        return self._request("GET", f"/tags/{id_}", **kwargs)

    def update_tag(
        self, id_: str, body: models.TagUpdateDto, **kwargs: Any
    ) -> models.TagResponseDto:
        """Update a tag"""
        return self._request("PUT", f"/tags/{id_}", json=body, **kwargs)

    def delete_tag(self, id_: str, **kwargs: Any) -> None:
        """Delete a tag"""
        return self._request("DELETE", f"/tags/{id_}", **kwargs)

    def tag_assets(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Tag assets"""
        return self._request("PUT", f"/tags/{id_}/assets", json=body, **kwargs)

    def untag_assets(
        self, id_: str, body: models.BulkIdsDto, **kwargs: Any
    ) -> list[models.BulkIdResponseDto]:
        """Untag assets"""
        return self._request("DELETE", f"/tags/{id_}/assets", json=body, **kwargs)

    def get_time_bucket(
        self,
        time_bucket: str,
        album_id: str | None = None,
        bbox: str | None = None,
        bucket_size: models.TimeBucketSize | None = None,
        city: str | None = None,
        country: str | None = None,
        description: str | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        is_trashed: bool | None = None,
        key: str | None = None,
        lens_model: str | None = None,
        library_view: models.LibraryView | None = None,
        make: str | None = None,
        model: str | None = None,
        ocr: str | None = None,
        order: models.AssetOrder | None = None,
        order_by: models.AssetOrderBy | None = None,
        original_file_name: str | None = None,
        owner_id: str | None = None,
        person_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        slug: str | None = None,
        space_id: str | None = None,
        space_person_id: str | None = None,
        space_person_ids: list[str] | None = None,
        stack_count_in_album: bool | None = None,
        state: str | None = None,
        tag_id: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: models.AssetTypeEnum | None = None,
        user_id: str | None = None,
        visibility: models.AssetVisibility | None = None,
        with_coordinates: bool | None = None,
        with_partners: bool | None = None,
        with_shared_spaces: bool | None = None,
        with_stacked: bool | None = None,
        **kwargs: Any,
    ) -> models.TimeBucketAssetResponseDto:
        """Get time bucket"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if bbox is not None:
            _params["bbox"] = bbox
        if bucket_size is not None:
            _params["bucketSize"] = bucket_size
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if description is not None:
            _params["description"] = description
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if key is not None:
            _params["key"] = key
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if library_view is not None:
            _params["libraryView"] = library_view
        if make is not None:
            _params["make"] = make
        if model is not None:
            _params["model"] = model
        if ocr is not None:
            _params["ocr"] = ocr
        if order is not None:
            _params["order"] = order
        if order_by is not None:
            _params["orderBy"] = order_by
        if original_file_name is not None:
            _params["originalFileName"] = original_file_name
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_id is not None:
            _params["personId"] = person_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if slug is not None:
            _params["slug"] = slug
        if space_id is not None:
            _params["spaceId"] = space_id
        if space_person_id is not None:
            _params["spacePersonId"] = space_person_id
        if space_person_ids is not None:
            _params["spacePersonIds"] = space_person_ids
        if stack_count_in_album is not None:
            _params["stackCountInAlbum"] = "true" if stack_count_in_album else "false"
        if state is not None:
            _params["state"] = state
        if tag_id is not None:
            _params["tagId"] = tag_id
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        _params["timeBucket"] = time_bucket
        if type_ is not None:
            _params["type"] = type_
        if user_id is not None:
            _params["userId"] = user_id
        if visibility is not None:
            _params["visibility"] = visibility
        if with_coordinates is not None:
            _params["withCoordinates"] = "true" if with_coordinates else "false"
        if with_partners is not None:
            _params["withPartners"] = "true" if with_partners else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        if with_stacked is not None:
            _params["withStacked"] = "true" if with_stacked else "false"
        return self._request("GET", "/timeline/bucket", params=_params, **kwargs)

    def get_time_bucket_covers(
        self,
        album_id: str | None = None,
        bbox: str | None = None,
        bucket_size: models.TimeBucketSize | None = None,
        city: str | None = None,
        country: str | None = None,
        description: str | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        is_trashed: bool | None = None,
        key: str | None = None,
        lens_model: str | None = None,
        library_view: models.LibraryView | None = None,
        make: str | None = None,
        model: str | None = None,
        ocr: str | None = None,
        order: models.AssetOrder | None = None,
        order_by: models.AssetOrderBy | None = None,
        original_file_name: str | None = None,
        owner_id: str | None = None,
        person_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        slug: str | None = None,
        space_id: str | None = None,
        space_person_id: str | None = None,
        space_person_ids: list[str] | None = None,
        stack_count_in_album: bool | None = None,
        state: str | None = None,
        tag_id: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        time_buckets: list[str] | None = None,
        type_: models.AssetTypeEnum | None = None,
        user_id: str | None = None,
        visibility: models.AssetVisibility | None = None,
        with_coordinates: bool | None = None,
        with_partners: bool | None = None,
        with_shared_spaces: bool | None = None,
        with_stacked: bool | None = None,
        **kwargs: Any,
    ) -> list[models.TimeBucketCoverResponseDto]:
        """Get time bucket covers"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if bbox is not None:
            _params["bbox"] = bbox
        if bucket_size is not None:
            _params["bucketSize"] = bucket_size
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if description is not None:
            _params["description"] = description
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if key is not None:
            _params["key"] = key
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if library_view is not None:
            _params["libraryView"] = library_view
        if make is not None:
            _params["make"] = make
        if model is not None:
            _params["model"] = model
        if ocr is not None:
            _params["ocr"] = ocr
        if order is not None:
            _params["order"] = order
        if order_by is not None:
            _params["orderBy"] = order_by
        if original_file_name is not None:
            _params["originalFileName"] = original_file_name
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_id is not None:
            _params["personId"] = person_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if slug is not None:
            _params["slug"] = slug
        if space_id is not None:
            _params["spaceId"] = space_id
        if space_person_id is not None:
            _params["spacePersonId"] = space_person_id
        if space_person_ids is not None:
            _params["spacePersonIds"] = space_person_ids
        if stack_count_in_album is not None:
            _params["stackCountInAlbum"] = "true" if stack_count_in_album else "false"
        if state is not None:
            _params["state"] = state
        if tag_id is not None:
            _params["tagId"] = tag_id
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if time_buckets is not None:
            _params["timeBuckets"] = time_buckets
        if type_ is not None:
            _params["type"] = type_
        if user_id is not None:
            _params["userId"] = user_id
        if visibility is not None:
            _params["visibility"] = visibility
        if with_coordinates is not None:
            _params["withCoordinates"] = "true" if with_coordinates else "false"
        if with_partners is not None:
            _params["withPartners"] = "true" if with_partners else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        if with_stacked is not None:
            _params["withStacked"] = "true" if with_stacked else "false"
        return self._request("GET", "/timeline/bucket-covers", params=_params, **kwargs)

    def get_time_buckets(
        self,
        album_id: str | None = None,
        bbox: str | None = None,
        bucket_size: models.TimeBucketSize | None = None,
        city: str | None = None,
        country: str | None = None,
        description: str | None = None,
        is_favorite: bool | None = None,
        is_in_album: bool | None = None,
        is_not_in_album: bool | None = None,
        is_trashed: bool | None = None,
        key: str | None = None,
        lens_model: str | None = None,
        library_view: models.LibraryView | None = None,
        make: str | None = None,
        model: str | None = None,
        ocr: str | None = None,
        order: models.AssetOrder | None = None,
        order_by: models.AssetOrderBy | None = None,
        original_file_name: str | None = None,
        owner_id: str | None = None,
        person_id: str | None = None,
        person_ids: list[str] | None = None,
        rating: int | None = None,
        slug: str | None = None,
        space_id: str | None = None,
        space_person_id: str | None = None,
        space_person_ids: list[str] | None = None,
        stack_count_in_album: bool | None = None,
        state: str | None = None,
        tag_id: str | None = None,
        tag_ids: list[str] | None = None,
        taken_after: str | None = None,
        taken_before: str | None = None,
        type_: models.AssetTypeEnum | None = None,
        user_id: str | None = None,
        visibility: models.AssetVisibility | None = None,
        with_coordinates: bool | None = None,
        with_partners: bool | None = None,
        with_shared_spaces: bool | None = None,
        with_stacked: bool | None = None,
        **kwargs: Any,
    ) -> list[models.TimeBucketsResponseDto]:
        """Get time buckets"""
        _params: dict[str, Any] = {}
        if album_id is not None:
            _params["albumId"] = album_id
        if bbox is not None:
            _params["bbox"] = bbox
        if bucket_size is not None:
            _params["bucketSize"] = bucket_size
        if city is not None:
            _params["city"] = city
        if country is not None:
            _params["country"] = country
        if description is not None:
            _params["description"] = description
        if is_favorite is not None:
            _params["isFavorite"] = "true" if is_favorite else "false"
        if is_in_album is not None:
            _params["isInAlbum"] = "true" if is_in_album else "false"
        if is_not_in_album is not None:
            _params["isNotInAlbum"] = "true" if is_not_in_album else "false"
        if is_trashed is not None:
            _params["isTrashed"] = "true" if is_trashed else "false"
        if key is not None:
            _params["key"] = key
        if lens_model is not None:
            _params["lensModel"] = lens_model
        if library_view is not None:
            _params["libraryView"] = library_view
        if make is not None:
            _params["make"] = make
        if model is not None:
            _params["model"] = model
        if ocr is not None:
            _params["ocr"] = ocr
        if order is not None:
            _params["order"] = order
        if order_by is not None:
            _params["orderBy"] = order_by
        if original_file_name is not None:
            _params["originalFileName"] = original_file_name
        if owner_id is not None:
            _params["ownerId"] = owner_id
        if person_id is not None:
            _params["personId"] = person_id
        if person_ids is not None:
            _params["personIds"] = person_ids
        if rating is not None:
            _params["rating"] = rating
        if slug is not None:
            _params["slug"] = slug
        if space_id is not None:
            _params["spaceId"] = space_id
        if space_person_id is not None:
            _params["spacePersonId"] = space_person_id
        if space_person_ids is not None:
            _params["spacePersonIds"] = space_person_ids
        if stack_count_in_album is not None:
            _params["stackCountInAlbum"] = "true" if stack_count_in_album else "false"
        if state is not None:
            _params["state"] = state
        if tag_id is not None:
            _params["tagId"] = tag_id
        if tag_ids is not None:
            _params["tagIds"] = tag_ids
        if taken_after is not None:
            _params["takenAfter"] = taken_after
        if taken_before is not None:
            _params["takenBefore"] = taken_before
        if type_ is not None:
            _params["type"] = type_
        if user_id is not None:
            _params["userId"] = user_id
        if visibility is not None:
            _params["visibility"] = visibility
        if with_coordinates is not None:
            _params["withCoordinates"] = "true" if with_coordinates else "false"
        if with_partners is not None:
            _params["withPartners"] = "true" if with_partners else "false"
        if with_shared_spaces is not None:
            _params["withSharedSpaces"] = "true" if with_shared_spaces else "false"
        if with_stacked is not None:
            _params["withStacked"] = "true" if with_stacked else "false"
        return self._request("GET", "/timeline/buckets", params=_params, **kwargs)

    def empty_trash(self, **kwargs: Any) -> models.TrashResponseDto:
        """Empty trash"""
        return self._request("POST", "/trash/empty", **kwargs)

    def restore_trash(self, **kwargs: Any) -> models.TrashResponseDto:
        """Restore trash"""
        return self._request("POST", "/trash/restore", **kwargs)

    def restore_assets(
        self, body: models.BulkIdsDto, **kwargs: Any
    ) -> models.TrashResponseDto:
        """Restore assets"""
        return self._request("POST", "/trash/restore/assets", json=body, **kwargs)

    def get_all_groups(self, **kwargs: Any) -> list[models.UserGroupResponseDto]:
        """Get all user groups"""
        return self._request("GET", "/user-groups", **kwargs)

    def create_group(
        self, body: models.UserGroupCreateDto, **kwargs: Any
    ) -> models.UserGroupResponseDto:
        """Create a user group"""
        return self._request("POST", "/user-groups", json=body, **kwargs)

    def get_group(self, id_: str, **kwargs: Any) -> models.UserGroupResponseDto:
        """Get a user group"""
        return self._request("GET", f"/user-groups/{id_}", **kwargs)

    def update_group(
        self, id_: str, body: models.UserGroupUpdateDto, **kwargs: Any
    ) -> models.UserGroupResponseDto:
        """Update a user group"""
        return self._request("PATCH", f"/user-groups/{id_}", json=body, **kwargs)

    def remove_group(self, id_: str, **kwargs: Any) -> None:
        """Delete a user group"""
        return self._request("DELETE", f"/user-groups/{id_}", **kwargs)

    def set_members(
        self, id_: str, body: models.UserGroupMemberSetDto, **kwargs: Any
    ) -> list[models.UserGroupMemberResponseDto]:
        """Set group members"""
        return self._request("PUT", f"/user-groups/{id_}/members", json=body, **kwargs)

    def search_users(self, **kwargs: Any) -> list[models.UserResponseDto]:
        """Get all users"""
        return self._request("GET", "/users", **kwargs)

    def get_my_user(self, **kwargs: Any) -> models.UserAdminResponseDto:
        """Get current user"""
        return self._request("GET", "/users/me", **kwargs)

    def update_my_user(
        self, body: models.UserUpdateMeDto, **kwargs: Any
    ) -> models.UserAdminResponseDto:
        """Update current user"""
        return self._request("PUT", "/users/me", json=body, **kwargs)

    def get_my_calendar_heatmap(
        self,
        from_: str | None = None,
        to: str | None = None,
        type_: models.CalendarHeatmapType | None = None,
        **kwargs: Any,
    ) -> models.CalendarHeatmapResponseDto:
        """Retrieve calendar heatmap activity"""
        _params: dict[str, Any] = {}
        if from_ is not None:
            _params["from"] = from_
        if to is not None:
            _params["to"] = to
        if type_ is not None:
            _params["type"] = type_
        return self._request(
            "GET", "/users/me/calendar-heatmap", params=_params, **kwargs
        )

    def get_user_license(self, **kwargs: Any) -> models.LicenseResponseDto:
        """Retrieve user product key"""
        return self._request("GET", "/users/me/license", **kwargs)

    def set_user_license(
        self, body: models.LicenseKeyDto, **kwargs: Any
    ) -> models.LicenseResponseDto:
        """Set user product key"""
        return self._request("PUT", "/users/me/license", json=body, **kwargs)

    def delete_user_license(self, **kwargs: Any) -> None:
        """Delete user product key"""
        return self._request("DELETE", "/users/me/license", **kwargs)

    def get_user_onboarding(self, **kwargs: Any) -> models.OnboardingResponseDto:
        """Retrieve user onboarding"""
        return self._request("GET", "/users/me/onboarding", **kwargs)

    def set_user_onboarding(
        self, body: models.OnboardingDto, **kwargs: Any
    ) -> models.OnboardingResponseDto:
        """Update user onboarding"""
        return self._request("PUT", "/users/me/onboarding", json=body, **kwargs)

    def delete_user_onboarding(self, **kwargs: Any) -> None:
        """Delete user onboarding"""
        return self._request("DELETE", "/users/me/onboarding", **kwargs)

    def get_my_preferences(self, **kwargs: Any) -> models.UserPreferencesResponseDto:
        """Get my preferences"""
        return self._request("GET", "/users/me/preferences", **kwargs)

    def update_my_preferences(
        self, body: models.UserPreferencesUpdateDto, **kwargs: Any
    ) -> models.UserPreferencesResponseDto:
        """Update my preferences"""
        return self._request("PUT", "/users/me/preferences", json=body, **kwargs)

    def create_profile_image(
        self, **kwargs: Any
    ) -> models.CreateProfileImageResponseDto:
        """Create user profile image"""
        return self._request("POST", "/users/profile-image", **kwargs)

    def delete_profile_image(self, **kwargs: Any) -> None:
        """Delete user profile image"""
        return self._request("DELETE", "/users/profile-image", **kwargs)

    def get_user(self, id_: str, **kwargs: Any) -> models.UserResponseDto:
        """Retrieve a user"""
        return self._request("GET", f"/users/{id_}", **kwargs)

    def get_profile_image(self, id_: str, **kwargs: Any) -> Any:
        """Retrieve user profile image"""
        return self._request("GET", f"/users/{id_}/profile-image", **kwargs)

    def get_assets_by_original_path(
        self, path: str, **kwargs: Any
    ) -> list[models.AssetResponseDto]:
        """Retrieve assets by original path"""
        _params: dict[str, Any] = {}
        _params["path"] = path
        return self._request("GET", "/view/folder", params=_params, **kwargs)

    def get_unique_original_paths(self, **kwargs: Any) -> list[str]:
        """Retrieve unique paths"""
        return self._request("GET", "/view/folder/unique-paths", **kwargs)

    def search_workflows(
        self,
        description: str | None = None,
        enabled: bool | None = None,
        id_: str | None = None,
        logging: bool | None = None,
        name: str | None = None,
        trigger: models.WorkflowTrigger | None = None,
        **kwargs: Any,
    ) -> list[models.WorkflowResponseDto]:
        """List all workflows"""
        _params: dict[str, Any] = {}
        if description is not None:
            _params["description"] = description
        if enabled is not None:
            _params["enabled"] = "true" if enabled else "false"
        if id_ is not None:
            _params["id"] = id_
        if logging is not None:
            _params["logging"] = "true" if logging else "false"
        if name is not None:
            _params["name"] = name
        if trigger is not None:
            _params["trigger"] = trigger
        return self._request("GET", "/workflows", params=_params, **kwargs)

    def create_workflow(
        self, body: models.WorkflowCreateDto, **kwargs: Any
    ) -> models.WorkflowResponseDto:
        """Create a workflow"""
        return self._request("POST", "/workflows", json=body, **kwargs)

    def get_workflow_triggers(
        self, **kwargs: Any
    ) -> list[models.WorkflowTriggerResponseDto]:
        """List all workflow triggers"""
        return self._request("GET", "/workflows/triggers", **kwargs)

    def get_workflow(self, id_: str, **kwargs: Any) -> models.WorkflowResponseDto:
        """Retrieve a workflow"""
        return self._request("GET", f"/workflows/{id_}", **kwargs)

    def update_workflow(
        self, id_: str, body: models.WorkflowUpdateDto, **kwargs: Any
    ) -> models.WorkflowResponseDto:
        """Update a workflow"""
        return self._request("PUT", f"/workflows/{id_}", json=body, **kwargs)

    def delete_workflow(self, id_: str, **kwargs: Any) -> None:
        """Delete a workflow"""
        return self._request("DELETE", f"/workflows/{id_}", **kwargs)

    def get_workflow_logs(
        self,
        id_: str,
        before: str | None = None,
        limit: int | None = None,
        result: models.WorkflowResult | None = None,
        **kwargs: Any,
    ) -> list[models.WorkflowLogEntryDto]:
        """Retrieve workflow logs"""
        _params: dict[str, Any] = {}
        if before is not None:
            _params["before"] = before
        if limit is not None:
            _params["limit"] = limit
        if result is not None:
            _params["result"] = result
        return self._request("GET", f"/workflows/{id_}/logs", params=_params, **kwargs)

    def get_workflow_for_share(
        self, id_: str, **kwargs: Any
    ) -> models.WorkflowShareResponseDto:
        """Retrieve a workflow"""
        return self._request("GET", f"/workflows/{id_}/share", **kwargs)
