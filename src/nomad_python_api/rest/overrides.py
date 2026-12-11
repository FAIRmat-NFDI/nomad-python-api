"""Route policy that NOMAD's route definitions do not carry. Hand-written; never generated.

Everything else about a route (method, path, parameters, models, scopes) comes from
``generated/routes.json`` and the generated client. Keys are ``"<group>.<name>"`` as in ``client.rest.<group>.<name>``.
"""

_MiB = 1024 * 1024

# POSTs that only read, so the pipeline may replay them after a transport failure.
RETRY_SAFE: frozenset[str] = frozenset({
    "entries.post_entries_metadata_query", "entries.post_entry_archive_query",
    "entries.post_entries_archive_query", "entries.post_entries_rawdir_query",
    "entries.post_entries_archive_download_query", "entries.post_entries_raw_query",
    "suggestions.get_suggestions", "apps.get_entry_point_search_quantities", "graph.basic_query",
})

# Path parameters holding an upload-relative file path: "/" stays literal between encoded segments.
# (Routes declared with NOMAD's ``{name:path}`` converter are detected by the generator.)
FILE_PATH_PARAMS: dict[str, frozenset[str]] = {
    "entries.get_entry_raw_file": frozenset({"path"}),
}

# Largest JSON reply accepted per route; everything else gets the pipeline's 256 KiB default.
RESPONSE_LIMITS: dict[str, int] = {
    **dict.fromkeys((
        "entries.post_entry_archive_query", "entries.post_entries_archive_query",
        "entries.get_entry_archive", "entries.get_entries_archive_query",
        "entries.get_entry_archive_download", "uploads.get_upload_entry_archive",
        "uploads.get_upload_entry_archive_mainfile", "metainfo.get_package_definition",
        "schemas.get_schema",
    ), 32 * _MiB),
    **dict.fromkeys((
        "apps.get_entry_point_search_quantities", "info.get_info", "graph.basic_query",
    ), 64 * _MiB),
}
DEFAULT_LIST_LIMIT = 16 * _MiB          # list and query pages


def response_limit(key: str, method: str, path: str) -> int:
    if key in RESPONSE_LIMITS:
        return RESPONSE_LIMITS[key]
    listing = method == "GET" and not path.rstrip("/").endswith("}") or path.endswith("/query")
    return DEFAULT_LIST_LIMIT if listing else 256 * 1024
