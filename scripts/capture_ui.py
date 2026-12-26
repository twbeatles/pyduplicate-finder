"""Render every page to PNG with isolated settings/DB (UI review evidence).

Usage:
    python scripts/capture_ui.py OUT_DIR [--theme light|dark] [--lang ko|en]
        [--size 1100x800] [--density comfortable|compact] [--fluent] [--full]

The user's QSettings, cache DB and home directory are never touched: settings
go to a temporary INI file and the DB to a temporary folder. The window is laid
out with the real platform fonts but is not shown on screen.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

GB = 1024**3
MB = 1024**2
PAGES = ("scan", "results", "tools", "insights", "settings")


def _sample_results():
    base = "D:/사진 보관함"
    now = time.time()
    results, meta = {}, {}

    def add(key, paths, size):
        results[key] = paths
        for i, path in enumerate(paths):
            meta[path] = (size, now - 86400 * (i * 37 + 3))

    add(
        ("9f2c4e1ab07d5566", 4 * MB),
        [
            f"{base}/2024/제주 여행/IMG_2041.jpg",
            f"{base}/백업/2024-08/IMG_2041.jpg",
            "C:/Users/me/Downloads/IMG_2041 (1).jpg",
        ],
        4 * MB,
    )
    add(
        ("77ab01ce45d2f901", 1 * GB, "byte"),
        [
            "D:/Video/가족 모임 원본.mp4",
            "E:/NAS sync/very/long/path/that/keeps/going/project/archive/2023/가족 모임 원본.mp4",
        ],
        1 * GB,
    )
    add(
        ("NAME_ONLY", "report.pdf"),
        ["D:/Work/report.pdf", "D:/Work/old/report.pdf"],
        220 * 1024,
    )
    add(("similar_3", 0), [f"{base}/a.png", f"{base}/a_resized.png"], 900 * 1024)
    return results, meta


def _dialogs(win):
    from src.core.preflight import PreflightIssue, PreflightReport
    from src.ui.dialogs.exclude_patterns_dialog import ExcludePatternsDialog
    from src.ui.dialogs.operation_log_dialog import OperationLogDialog
    from src.ui.dialogs.preflight_dialog import PreflightDialog
    from src.ui.dialogs.preset_dialog import PresetDialog
    from src.ui.dialogs.selection_rules_dialog import SelectionRulesDialog
    from src.ui.dialogs.session_compare_dialog import SessionCompareDialog
    from src.ui.dialogs.shortcut_settings_dialog import ShortcutSettingsDialog
    from src.ui.empty_folder_dialog import EmptyFolderDialog

    path = "D:/Work/report.pdf"
    issues = [
        PreflightIssue(path, "block", "locked", "File is locked"),
        PreflightIssue(path, "warn", "missing", "File is missing"),
    ]
    report = PreflightReport("delete_quarantine", issues, [path], 220 * 1024)
    op = {"id": 1, "op_type": "delete_quarantine", "status": "completed"}
    rules = [{"pattern": "*/Downloads/*", "action": "delete"}]
    yield "preflight", PreflightDialog(report, win)
    yield "operation", OperationLogDialog(win.cache_manager, op, win)
    yield "rules", SelectionRulesDialog(rules, win)
    yield "exclude", ExcludePatternsDialog(["*.tmp", ".git"], win)
    yield "shortcuts", ShortcutSettingsDialog({}, win)
    yield "presets", PresetDialog(win.preset_manager, {}, win)
    yield (
        "compare",
        SessionCompareDialog(
            delta_map={path: "new", "D:/a.txt": "changed"}, parent=win
        ),
    )
    yield "empty_folders", EmptyFolderDialog(win.selected_folders, win)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--theme", default="light")
    ap.add_argument("--lang", default="ko")
    ap.add_argument("--size", default="1100x800")
    ap.add_argument("--density", default="comfortable")
    ap.add_argument("--fluent", action="store_true")
    ap.add_argument(
        "--full", action="store_true", help="also grab whole scrolled pages"
    )
    ap.add_argument("--dialogs", action="store_true", help="also grab the dialogs")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    width, height = (int(v) for v in args.size.split("x"))

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.environ["PYDUPLICATEFINDER_DB_PATH"] = str(Path(tmp) / "scan_cache.db")
        os.environ["LOCALAPPDATA"] = tmp
        os.environ["USERPROFILE"] = tmp
        os.environ["HOME"] = tmp

        from PySide6.QtCore import QSettings, Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QScrollArea

        from src.ui.app import create_application
        from src.ui.main_window import DuplicateFinderApp

        app = create_application(["capture"])
        if not args.fluent:
            app.setStyle("Fusion")
        settings = QSettings(str(Path(tmp) / "ui.ini"), QSettings.Format.IniFormat)
        settings.setValue("app/theme", args.theme)
        settings.setValue("app/follow_system_theme", False)
        settings.setValue("app/language", args.lang)
        settings.setValue("app/density", args.density)
        DuplicateFinderApp._create_settings = staticmethod(lambda: settings)

        if args.fluent:
            from src.ui.shell.fluent_window import FluentDuplicateFinderApp as Shell
        else:
            Shell = DuplicateFinderApp
        win = Shell()
        win.toast_manager.show_toast = lambda *a, **k: None
        win.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        win.resize(width, height)
        win.show()

        def grab(name, widget=None):
            # The Fluent shell animates page changes; wait until it settles.
            QTest.qWait(500 if args.fluent else 120)
            (widget or win).grab().save(str(out / f"{name}.png"))

        grab("scan_empty")
        win._navigate_to("results")
        grab("results_empty")

        for folder in (tmp, str(ROOT / "docs")):
            win.add_path_to_list(folder)
        results, meta = _sample_results()
        win.scan_results = results
        first = next(iter(results.values()))
        win._render_results(results, selected_paths=first[1:], file_meta=meta)
        QTest.qWait(200)
        win._set_results_view(True)
        win._update_results_summary(2)
        for page in PAGES:
            win._navigate_to(page)
            grab(page)
            area = getattr(win, f"{page}_page").parentWidget()
            while area is not None and not isinstance(area, QScrollArea):
                area = area.parentWidget()
            if area is not None:
                hbar = area.horizontalScrollBar().maximum()
                print(f"{page}: horizontal overflow={hbar}px")
                if args.full:
                    grab(f"{page}_full", getattr(win, f"{page}_page"))
        if args.dialogs:
            for name, dialog in _dialogs(win):
                dialog.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
                dialog.show()
                grab(f"dialog_{name}", dialog)
                dialog.close()
        win._scheduler_timer.stop()
        win.cache_manager.close_all()
        # Skip closeEvent and interpreter teardown: nothing here is persisted.
        sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
