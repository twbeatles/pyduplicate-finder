"""User-facing names for codes stored in the database (status, type, kind)."""

from __future__ import annotations

from src.utils.i18n import strings

KNOWN_CODES = frozenset(
    {
        # job / scan / operation status
        "enabled", "disabled", "running", "paused", "completed", "partial",
        "failed", "cancelled", "abandoned", "skipped",
        # quarantine status
        "quarantined", "restored", "purged",
        # schedule frequency
        "daily", "weekly",
        # operation type
        "delete_quarantine", "delete_trash", "restore", "purge", "undo", "redo",
        "hardlink_consolidate", "empty_folder_cleanup",
        # exemption kind / action
        "exact_path", "path_glob", "content_hash", "safelist", "ignore",
        # baseline delta
        "new", "changed", "revalidated",
        # operation item result
        "ok", "fail", "skip",
    }
)  # fmt: skip


def display_code(value: object) -> str:
    """Translated label for a stored code; unknown values pass through."""
    raw = str(value or "")
    return strings.tr(f"code_{raw}") if raw in KNOWN_CODES else raw


__all__ = ["KNOWN_CODES", "display_code"]
