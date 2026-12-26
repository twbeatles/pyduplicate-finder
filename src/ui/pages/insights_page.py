from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.ui.design_system.components.data_table import prepare_table
from src.ui.design_system.components.metric_card import create_metric_card
from src.ui.design_system.components.page_header import create_page_header
from src.ui.design_system.components.section_card import create_card
from src.ui.design_system.flow_layout import FlowLayout
from src.ui.design_system.hidpi import fit_column_to_header
from src.ui.design_system.tokens import SPACING_LG
from src.utils.i18n import strings


def _build_metric_card(
    window, title_key: str, value_attr: str, hint_key: str
) -> QWidget:
    """Backward-compatible wrapper over the shared metric card component."""
    card, _layout, value = create_metric_card(
        strings.tr(title_key), "0", strings.tr(hint_key)
    )
    setattr(window, value_attr, value)
    return card


def build_insights_page(window) -> QWidget:
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setSpacing(SPACING_LG)
    layout.setContentsMargins(16, 12, 16, 12)

    header_wrap, header, window.lbl_insights_title = create_page_header(
        strings.tr("nav_insights"), page
    )
    window.lbl_insights_title.setObjectName("page_title")
    window.btn_insights_refresh = QPushButton(strings.tr("btn_refresh"))
    window.btn_insights_refresh.setMinimumHeight(38)
    window.btn_insights_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_insights_refresh.clicked.connect(window.refresh_insights_page)
    header.addWidget(window.btn_insights_refresh)
    layout.addWidget(header_wrap)

    window.lbl_insights_hint = QLabel(strings.tr("msg_insights_page_hint"))
    window.lbl_insights_hint.setObjectName("card_desc")
    window.lbl_insights_hint.setWordWrap(True)
    layout.addWidget(window.lbl_insights_hint)

    # Metric cards share one row on wide pages and wrap on narrow ones.
    cards = FlowLayout(h_spacing=SPACING_LG)
    cards.addWidget(
        _build_metric_card(
            window,
            "insight_scans_title",
            "lbl_insight_scans_value",
            "insight_scans_hint",
        )
    )
    cards.addWidget(
        _build_metric_card(
            window,
            "insight_savings_title",
            "lbl_insight_savings_value",
            "insight_savings_hint",
        )
    )
    cards.addWidget(
        _build_metric_card(
            window,
            "insight_fail_rate_title",
            "lbl_insight_fail_rate_value",
            "insight_fail_rate_hint",
        )
    )
    cards.addWidget(
        _build_metric_card(
            window,
            "insight_quarantine_title",
            "lbl_insight_quarantine_value",
            "insight_quarantine_hint",
        )
    )
    layout.addLayout(cards)

    sessions_card, sessions_layout = create_card(page)
    window.lbl_insights_sessions_title = QLabel(strings.tr("insight_sessions_title"))
    window.lbl_insights_sessions_title.setObjectName("card_title")
    sessions_layout.addWidget(window.lbl_insights_sessions_title)

    window.tbl_insight_sessions = QTableWidget()
    window.tbl_insight_sessions.setColumnCount(6)
    window.tbl_insight_sessions.setHorizontalHeaderLabels(
        [
            strings.tr("col_id"),
            strings.tr("col_created"),
            strings.tr("col_status"),
            strings.tr("col_groups"),
            strings.tr("col_watch_events"),
            strings.tr("col_message"),
        ]
    )
    session_header = window.tbl_insight_sessions.horizontalHeader()
    session_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
    session_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
    session_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
    session_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
    session_header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
    session_header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
    fit_column_to_header(window.tbl_insight_sessions, 0, 80)
    fit_column_to_header(window.tbl_insight_sessions, 1, 170)
    fit_column_to_header(window.tbl_insight_sessions, 2, 110)
    fit_column_to_header(window.tbl_insight_sessions, 3, 90)
    fit_column_to_header(window.tbl_insight_sessions, 4, 100)
    window.tbl_insight_sessions.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows
    )
    window.tbl_insight_sessions.setSelectionMode(
        QAbstractItemView.SelectionMode.SingleSelection
    )
    window.tbl_insight_sessions.setEditTriggers(
        QAbstractItemView.EditTrigger.NoEditTriggers
    )
    prepare_table(window.tbl_insight_sessions, "hint_sessions_empty")
    window.tbl_insight_sessions.setMinimumHeight(180)
    sessions_layout.addWidget(window.tbl_insight_sessions)

    layout.addWidget(sessions_card)

    jobs_card, jobs_layout = create_card(page)
    window.lbl_insights_jobs_title = QLabel(strings.tr("insight_jobs_title"))
    window.lbl_insights_jobs_title.setObjectName("card_title")
    jobs_layout.addWidget(window.lbl_insights_jobs_title)

    window.tbl_insight_jobs = QTableWidget()
    window.tbl_insight_jobs.setColumnCount(9)
    window.tbl_insight_jobs.setHorizontalHeaderLabels(
        [
            strings.tr("col_created"),
            strings.tr("col_job_name"),
            strings.tr("col_status"),
            strings.tr("col_groups"),
            strings.tr("col_files"),
            strings.tr("col_missing_folders"),
            strings.tr("col_export_failed"),
            strings.tr("col_watch_events"),
            strings.tr("col_message"),
        ]
    )
    job_header = window.tbl_insight_jobs.horizontalHeader()
    job_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
    job_header.setSectionResizeMode(8, QHeaderView.ResizeMode.Stretch)
    fit_column_to_header(window.tbl_insight_jobs, 0, 170)
    fit_column_to_header(window.tbl_insight_jobs, 1, 150)
    fit_column_to_header(window.tbl_insight_jobs, 2, 110)
    fit_column_to_header(window.tbl_insight_jobs, 3, 90)
    fit_column_to_header(window.tbl_insight_jobs, 4, 90)
    fit_column_to_header(window.tbl_insight_jobs, 5, 110)
    fit_column_to_header(window.tbl_insight_jobs, 6, 110)
    fit_column_to_header(window.tbl_insight_jobs, 7, 100)
    window.tbl_insight_jobs.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows
    )
    window.tbl_insight_jobs.setSelectionMode(
        QAbstractItemView.SelectionMode.SingleSelection
    )
    window.tbl_insight_jobs.setEditTriggers(
        QAbstractItemView.EditTrigger.NoEditTriggers
    )
    prepare_table(window.tbl_insight_jobs, "hint_runs_empty")
    window.tbl_insight_jobs.setMinimumHeight(180)
    jobs_layout.addWidget(window.tbl_insight_jobs)

    layout.addWidget(jobs_card)
    layout.addStretch()
    return page
