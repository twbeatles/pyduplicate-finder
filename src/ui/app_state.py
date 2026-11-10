from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AppState:
    """
    Shared UI state snapshot.

    Note: The existing app stores many values directly on the main window.
    This dataclass provides a consistent place to consolidate state over time.
    """

    selected_folders: list[str] = field(default_factory=list)
    scan_config: dict = field(default_factory=dict)
    scan_results: dict = field(default_factory=dict)
    current_session_id: int | None = None

    is_scanning: bool = False

    selection_rules: list[dict] = field(default_factory=list)
    exclude_patterns: list[str] = field(default_factory=list)
    custom_shortcuts: dict[str, str] = field(default_factory=dict)

    theme: str = "light"
    language: str = "ko"

