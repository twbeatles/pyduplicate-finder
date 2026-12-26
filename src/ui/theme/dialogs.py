"""Theme helper shared by every dialog (theme + density from one place)."""

from __future__ import annotations

from typing import Any


def apply_dialog_theme(dialog: Any, parent: Any) -> str:
    """Style ``dialog`` like its parent window and return the theme mode."""
    from src.ui.theme import ModernTheme

    settings = getattr(parent, "settings", None)
    if settings is None:
        return "light"
    mode = "dark" if str(settings.value("app/theme", "light")) == "dark" else "light"
    density = str(settings.value("app/density", "comfortable") or "comfortable")
    dialog.setStyleSheet(ModernTheme.get_stylesheet(mode, density=density))
    return mode


__all__ = ["apply_dialog_theme"]
