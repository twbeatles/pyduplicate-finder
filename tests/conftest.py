import os
import sys

import pytest

# Ensure the repo root is importable so `import src.*` works in all tests.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture(autouse=True)
def _isolated_app_settings(tmp_path_factory, monkeypatch):
    """Keep GUI tests away from the developer's real QSettings store.

    Windows save theme/density/folders in ``closeEvent``; without this the
    suite would overwrite the settings of the installed application.
    """
    main_window = sys.modules.get("src.ui.main_window")
    if main_window is None:
        try:
            import src.ui.main_window as main_window
        except ImportError:  # core-only environment without PySide6
            return
    from PySide6.QtCore import QSettings

    ini = tmp_path_factory.mktemp("settings") / "app.ini"
    monkeypatch.setattr(
        main_window.DuplicateFinderApp,
        "_create_settings",
        staticmethod(lambda: QSettings(str(ini), QSettings.Format.IniFormat)),
    )
