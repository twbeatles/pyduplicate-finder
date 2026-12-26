"""Guards for the defects fixed in docs/ui-audit/2026-12-26-ui-ux-audit-and-plan.md."""

import re
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox, QScrollArea

from src.ui.design_system.icons import ICON_DIR
from src.ui.display_labels import KNOWN_CODES
from src.ui.main_window import DuplicateFinderApp
from src.ui.theme import ModernTheme
from src.utils.i18n import strings

ROOT = Path(__file__).resolve().parent.parent
MB = 1024 * 1024
RESULTS = {
    ("aa11", MB): ["/a/IMG_1.jpg", "/b/IMG_1.jpg", "/c/IMG_1 (1).jpg"],
    ("NAME_ONLY", "r.pdf"): ["/a/r.pdf", "/b/r.pdf"],
}
META = {path: (MB, 1_700_000_000.0) for paths in RESULTS.values() for path in paths}


@pytest.fixture
def make_window(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    monkeypatch.setenv("PYDUPLICATEFINDER_DB_PATH", str(tmp_path / "cache.db"))
    for name in ("HOME", "USERPROFILE", "LOCALAPPDATA"):
        monkeypatch.setenv(name, str(tmp_path))
    language = type(strings).current_lang
    windows = []

    def factory(lang="ko", size=(1100, 800)):
        settings = DuplicateFinderApp._create_settings()
        settings.setValue("app/language", lang)
        settings.setValue("app/follow_system_theme", False)
        settings.sync()
        win = DuplicateFinderApp()
        win.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        win.resize(*size)
        win.show()
        app.processEvents()
        windows.append(win)
        return win

    yield factory
    for win in windows:
        win._scheduler_timer.stop()
        win.close()
        win.deleteLater()
    app.processEvents()
    strings.set_language(language)


def _show_results(win):
    win.scan_results = RESULTS
    win._render_results(RESULTS, selected_paths=[], file_meta=META)
    QTest.qWait(80)
    win._set_results_view(True)
    win._navigate_to("results")
    QTest.qWait(20)


def test_every_used_translation_key_exists_in_both_languages():
    catalogs = strings.translations
    assert set(catalogs["ko"]) == set(catalogs["en"])
    used = set()
    for path in (ROOT / "src").rglob("*.py"):
        used |= set(re.findall(r'\btr\(\s*"([\w.]+)"', path.read_text("utf-8")))
    assert used - set(catalogs["ko"]) == set()
    assert {f"code_{code}" for code in KNOWN_CODES} <= set(catalogs["ko"])


def test_messages_do_not_show_escaped_newlines():
    for catalog in strings.translations.values():
        assert [key for key, text in catalog.items() if "\\n" in text] == []


def _contrast(a, b):
    def luminance(color):
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in channels
        )
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_palette_contrast(mode):
    c = {**ModernTheme.get_palette(mode), "white": "#ffffff"}
    text_pairs = [
        (fg, bg)
        for fg in ("text_primary", "text_secondary", "text_tertiary", "primary")
        for bg in ("bg", "panel", "card_bg", "input_bg")
    ] + [
        ("white", "primary_fill"),
        ("white", "danger_fill"),
        ("primary", "primary_light"),
        ("sidebar_fg", "sidebar_bg"),
        ("group_fg", "group_bg"),
    ]
    low = {p: _contrast(c[p[0]], c[p[1]]) for p in text_pairs}
    assert {p: r for p, r in low.items() if r < 4.5} == {}
    assert _contrast(c["input_border"], c["input_bg"]) >= 3.0


def test_stylesheet_assets_exist():
    for mode in ("light", "dark"):
        urls = re.findall(r'url\("([^"]+)"\)', ModernTheme.get_stylesheet(mode))
        assert urls
        assert [url for url in urls if not Path(url).is_file()] == []
    assert list(ICON_DIR.glob("*.svg"))


@pytest.mark.parametrize("lang", ["ko", "en"])
@pytest.mark.parametrize("size", [(1100, 800), (640, 560)])
def test_pages_fit_without_horizontal_scroll(make_window, lang, size):
    win = make_window(lang, size)
    for page in ("scan", "tools", "insights", "settings"):
        win._navigate_to(page)
        QTest.qWait(20)
        area = getattr(win, f"{page}_page").parentWidget()
        while not isinstance(area, QScrollArea):
            area = area.parentWidget()
        assert area.horizontalScrollBar().maximum() == 0, page
    assert win.width() == size[0]


def test_sidebar_labels_are_not_clipped(make_window):
    win = make_window()
    for button in win.sidebar.buttons.values():
        assert button.height() >= 40
        assert button._text_label.height() >= button._text_label.sizeHint().height()


def test_small_window_keeps_result_rows_visible(make_window):
    win = make_window(size=(640, 560))
    _show_results(win)
    assert win.splitter.orientation() == Qt.Orientation.Vertical
    assert win.splitter.sizes()[1] == 0
    row = win.tree_widget.visualItemRect(win.tree_widget.topLevelItem(0)).height()
    assert win.tree_widget.viewport().height() >= row * 3

    win.resize(1100, 800)
    QTest.qWait(20)
    assert win.splitter.orientation() == Qt.Orientation.Horizontal
    assert win.splitter.sizes()[1] > 0


def test_startup_language_reaches_status_texts(make_window):
    win = make_window("en")
    assert win.status_label.text() == "Ready"
    assert "Ready" in win.lbl_scan_stage.text()


def test_group_summary_follows_bulk_selection(make_window):
    win = make_window()
    _show_results(win)
    group = win.tree_widget.topLevelItem(0)
    before = group.text(0)
    win.tree_widget.begin_bulk_check_update()
    for index in range(1, group.childCount()):
        group.child(index).setCheckState(0, Qt.CheckState.Checked)
    win.tree_widget.end_bulk_check_update()
    assert group.text(0) != before
    assert win.tree_widget._format_size(2 * MB) in group.text(0)


def test_cancelling_the_delete_summary_starts_nothing(make_window, monkeypatch):
    win = make_window()
    _show_results(win)
    group = win.tree_widget.topLevelItem(0)
    group.child(1).setCheckState(0, Qt.CheckState.Checked)
    started = []
    monkeypatch.setattr(win, "_start_operation", started.append)
    monkeypatch.setattr(win.file_lock_checker, "get_locked_files", lambda paths: [])
    answer = QMessageBox.StandardButton.Cancel
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: answer)
    win.delete_selected_files()
    assert started == []

    answer = QMessageBox.StandardButton.Yes
    win.delete_selected_files()
    assert len(started) == 1
    assert started[0].paths == ["/b/IMG_1.jpg"]


def test_delete_shortcut_only_lives_on_the_results_page(make_window):
    win = make_window()
    delete = [a for a in win.results_page.actions() if a.shortcut().toString() == "Del"]
    assert len(delete) == 1
    assert delete[0] not in win.actions()
    assert delete[0].shortcutContext() == (
        Qt.ShortcutContext.WidgetWithChildrenShortcut
    )


def test_disabled_schedule_does_not_lock_the_job_list(make_window):
    win = make_window()
    win._navigate_to("settings")
    win.chk_schedule_enabled.setChecked(True)
    win.chk_schedule_enabled.setChecked(False)
    assert win.tbl_schedule_jobs.isEnabled()
    assert not win.cmb_schedule_frequency.isEnabled()
