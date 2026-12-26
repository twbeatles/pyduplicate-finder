from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src.ui.components.results_tree import ResultsTreeWidget
from src.ui.design_system.components.info_bar import create_info_bar
from src.ui.design_system.components.page_header import (
    create_filter_row,
    create_page_header,
)
from src.ui.design_system.tokens import (
    RESULT_CARD_MIN_WIDTH,
    SPACING_LG,
    SPACING_MD,
    SPLITTER_HANDLE,
)
from src.utils.i18n import strings


def build_results_page(window) -> QWidget:
    """
    Build Results page (review + selection + delete/export).

    Assigns widgets to the main window instance for backward-compatible logic.
    """
    page = QWidget()
    results_layout = QVBoxLayout(page)
    results_layout.setSpacing(SPACING_LG)
    results_layout.setContentsMargins(16, 12, 16, 12)

    # === Results Splitter: Tree | Preview ===
    window.splitter = QSplitter(Qt.Orientation.Horizontal)
    window.splitter.setHandleWidth(SPLITTER_HANDLE)

    # [Left] Tree Widget Container
    window.tree_container = QWidget()
    window.tree_container.setObjectName("result_card")
    tree_layout = QVBoxLayout(window.tree_container)
    tree_layout.setContentsMargins(12, 12, 12, 12)
    tree_layout.setSpacing(SPACING_MD)

    # Results header (PageHeader: title + actions + meta on one row).
    header_wrap, results_header, window.lbl_results_title = create_page_header(
        strings.tr("nav_results"), window.tree_container
    )
    window.lbl_results_title.setObjectName("results_title")
    window.lbl_results_meta = QLabel("")
    window.lbl_results_meta.setObjectName("results_meta")

    # Quick link back to Scan options.
    window.btn_show_options = QPushButton(strings.tr("btn_show_options"))
    window.btn_show_options.setMinimumHeight(28)
    window.btn_show_options.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_show_options.setObjectName("btn_icon")
    window.btn_show_options.clicked.connect(lambda: window._navigate_to("scan"))
    results_header.addWidget(window.btn_show_options)
    results_header.addWidget(window.lbl_results_meta)
    tree_layout.addWidget(header_wrap)

    # Fluent InfoBar: persistent partial-scan notice (hidden until needed).
    window.scan_notice_bar = create_info_bar(
        "warning", "", "", parent=window.tree_container
    )
    tree_layout.addWidget(window.scan_notice_bar)

    # Filter rows: search + scope on row 1, actions + count on row 2.
    # Previously a single 5-widget QHBox that overflowed at narrow widths.
    filter_row1 = create_filter_row(window.tree_container)
    window.txt_result_filter = QLineEdit()
    window.txt_result_filter.setPlaceholderText(strings.tr("ph_filter_results"))
    window.txt_result_filter.setClearButtonEnabled(True)
    if hasattr(window, "on_result_filter_text_changed"):
        window.txt_result_filter.textChanged.connect(
            window.on_result_filter_text_changed
        )
    else:
        window.txt_result_filter.textChanged.connect(window.filter_results_tree)
    filter_row1.addWidget(window.txt_result_filter, 1)
    window.cmb_delta_filter = QComboBox()
    window.cmb_delta_filter.addItem(strings.tr("opt_delta_all"), "")
    window.cmb_delta_filter.addItem(strings.tr("opt_delta_new"), "new")
    window.cmb_delta_filter.addItem(strings.tr("opt_delta_changed"), "changed")
    window.cmb_delta_filter.addItem(strings.tr("opt_delta_revalidated"), "revalidated")
    window.cmb_delta_filter.currentIndexChanged.connect(
        lambda _i: window.filter_results_tree(window.txt_result_filter.text())
    )
    filter_row1.addWidget(window.cmb_delta_filter)
    window.btn_session_compare = QPushButton(strings.tr("btn_session_compare"))
    window.btn_session_compare.setMinimumHeight(34)
    window.btn_session_compare.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_session_compare.clicked.connect(window.open_session_compare_dialog)
    filter_row1.addWidget(window.btn_session_compare)
    tree_layout.addLayout(filter_row1)

    window.lbl_filter_count = QLabel("")
    window.lbl_filter_count.setObjectName("filter_count")
    window.lbl_filter_count.hide()  # shown only while a filter is active
    tree_layout.addWidget(window.lbl_filter_count)

    # Tree widget + empty stack
    window.tree_widget = ResultsTreeWidget()
    window.tree_widget.itemDoubleClicked.connect(window.open_file)
    window.tree_widget.currentItemChanged.connect(window.update_preview)
    window.tree_widget.customContextMenuRequested.connect(window.show_context_menu)
    if hasattr(window, "on_checked_files_delta"):
        window.tree_widget.files_checked_delta.connect(window.on_checked_files_delta)
    else:
        window.tree_widget.files_checked.connect(window.on_checked_files_changed)

    from PySide6.QtWidgets import QStackedWidget

    window.results_stack = QStackedWidget()
    window.results_stack.setObjectName("results_stack")

    empty_wrap = QWidget()
    empty_layout = QVBoxLayout(empty_wrap)
    empty_layout.setContentsMargins(24, 24, 24, 24)
    window.lbl_results_empty = QLabel(strings.tr("msg_no_results"))
    window.lbl_results_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.lbl_results_empty.setWordWrap(True)
    window.lbl_results_empty.setObjectName("empty_state")
    empty_layout.addStretch()
    empty_layout.addWidget(window.lbl_results_empty)

    # Empty-state CTAs
    empty_btn_row = QHBoxLayout()
    empty_btn_row.setSpacing(SPACING_MD)
    window.btn_results_empty_add_folder = QPushButton(strings.tr("btn_add_folder"))
    window.btn_results_empty_add_folder.setMinimumHeight(40)
    window.btn_results_empty_add_folder.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_results_empty_add_folder.clicked.connect(window.add_folder_from_results)
    empty_btn_row.addWidget(window.btn_results_empty_add_folder)

    window.btn_results_empty_start_scan = QPushButton(strings.tr("btn_start_scan"))
    window.btn_results_empty_start_scan.setMinimumHeight(40)
    window.btn_results_empty_start_scan.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_results_empty_start_scan.setObjectName("btn_primary")
    window.btn_results_empty_start_scan.clicked.connect(window.start_scan_from_results)
    empty_btn_row.addWidget(window.btn_results_empty_start_scan)
    empty_btn_row.insertStretch(0)
    empty_btn_row.addStretch()
    empty_layout.addLayout(empty_btn_row)
    empty_layout.addStretch()

    window.results_stack.addWidget(empty_wrap)
    window.results_stack.addWidget(window.tree_widget)
    tree_layout.addWidget(window.results_stack, 1)

    window.splitter.addWidget(window.tree_container)

    # [Right] Preview panel
    window.preview_container = QWidget()
    window.preview_container.setObjectName("preview_card")
    preview_layout = QVBoxLayout(window.preview_container)
    preview_layout.setContentsMargins(0, 0, 0, 0)
    preview_layout.setSpacing(0)

    window.lbl_preview_header = QLabel(strings.tr("lbl_preview"))
    window.lbl_preview_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.lbl_preview_header.setObjectName("preview_header")
    preview_layout.addWidget(window.lbl_preview_header)

    window.preview_info = QWidget()
    window.preview_info.setObjectName("preview_info")
    info_layout = QVBoxLayout(window.preview_info)
    info_layout.setContentsMargins(16, 12, 16, 12)
    info_layout.setSpacing(4)

    window.lbl_preview_name = QLabel("")
    window.lbl_preview_name.setObjectName("preview_name")
    window.lbl_preview_name.setWordWrap(True)
    window.lbl_preview_path = QLabel("")
    window.lbl_preview_path.setObjectName("preview_path")
    window.lbl_preview_path.setWordWrap(True)
    window.lbl_preview_meta = QLabel("")
    window.lbl_preview_meta.setObjectName("preview_meta")

    info_layout.addWidget(window.lbl_preview_name)
    info_layout.addWidget(window.lbl_preview_path)
    info_layout.addWidget(window.lbl_preview_meta)
    preview_layout.addWidget(window.preview_info)
    window.preview_info.hide()

    window.preview_scroll = QScrollArea()
    window.preview_scroll.setWidgetResizable(True)
    window.preview_scroll.setFrameShape(QFrame.Shape.NoFrame)

    scroll_content = QWidget()
    scroll_content.setObjectName("preview_content")
    scroll_layout = QVBoxLayout(scroll_content)
    scroll_layout.setContentsMargins(16, 16, 16, 16)
    scroll_layout.setSpacing(SPACING_LG)

    window.lbl_image_preview = QLabel()
    window.lbl_image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.lbl_image_preview.hide()
    scroll_layout.addWidget(window.lbl_image_preview)

    window.txt_text_preview = QTextEdit()
    window.txt_text_preview.setReadOnly(True)
    window.txt_text_preview.hide()
    scroll_layout.addWidget(window.txt_text_preview)

    window.lbl_info_preview = QLabel(strings.tr("msg_select_file"))
    window.lbl_info_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.lbl_info_preview.setWordWrap(True)
    window.lbl_info_preview.setObjectName("preview_placeholder")
    scroll_layout.addWidget(window.lbl_info_preview)

    scroll_layout.addStretch()
    window.preview_scroll.setWidget(scroll_content)
    preview_layout.addWidget(window.preview_scroll, 1)

    window.splitter.addWidget(window.preview_container)
    window.splitter.setStretchFactor(0, 2)
    window.splitter.setStretchFactor(1, 1)
    window.splitter.setCollapsible(0, False)
    window.splitter.setCollapsible(1, True)
    window.tree_container.setMinimumWidth(RESULT_CARD_MIN_WIDTH)
    window.preview_container.setMinimumWidth(240)

    results_layout.addWidget(window.splitter, 1)

    # === Action bar (bottom) ===
    window.action_bar = QWidget()
    window.action_bar.setObjectName("action_bar")
    bottom_layout = QHBoxLayout(window.action_bar)
    bottom_layout.setSpacing(SPACING_MD)
    bottom_layout.setContentsMargins(16, 8, 16, 8)

    window.btn_select_smart = QToolButton()
    window.btn_select_smart.setText(strings.tr("btn_smart_select"))
    window.btn_select_smart.setToolTip(strings.tr("tip_smart_select"))
    window.btn_select_smart.setObjectName("btn_secondary")
    window.btn_select_smart.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_select_smart.setPopupMode(
        QToolButton.ToolButtonPopupMode.MenuButtonPopup
    )
    window.btn_select_smart.clicked.connect(window.select_duplicates_smart)

    window.menu_smart_select = QMenu(window)
    window.action_smart = QAction(strings.tr("btn_smart_select"), window)
    window.action_smart.triggered.connect(window.select_duplicates_smart)
    window.menu_smart_select.addAction(window.action_smart)
    window.menu_smart_select.addSeparator()

    window.action_newest = QAction(strings.tr("action_select_newest"), window)
    window.action_newest.setToolTip(strings.tr("tip_select_newest"))
    window.action_newest.triggered.connect(window.select_duplicates_newest)
    window.menu_smart_select.addAction(window.action_newest)

    window.action_oldest = QAction(strings.tr("action_select_oldest"), window)
    window.action_oldest.setToolTip(strings.tr("tip_select_oldest"))
    window.action_oldest.triggered.connect(window.select_duplicates_oldest)
    window.menu_smart_select.addAction(window.action_oldest)
    window.menu_smart_select.addSeparator()

    window.action_pattern = QAction(strings.tr("action_select_pattern"), window)
    window.action_pattern.triggered.connect(window.select_duplicates_by_pattern)
    window.menu_smart_select.addAction(window.action_pattern)

    window.btn_select_smart.setMenu(window.menu_smart_select)

    # Rules and pattern selection share the auto-select menu. These legacy
    # ``btn_*`` names now point at QActions: setText/setEnabled still work.
    window.btn_select_rules = QAction(strings.tr("btn_auto_select_rules"), window)
    window.btn_select_rules.triggered.connect(window.select_duplicates_by_rules)
    window.menu_smart_select.addAction(window.btn_select_rules)

    window.btn_export = QPushButton(strings.tr("btn_export"))
    window.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_export.clicked.connect(window.export_results)

    # Occasional actions live in one menu so labels are never clipped.
    window.btn_results_more = QToolButton()
    window.btn_results_more.setText(strings.tr("btn_more"))
    window.btn_results_more.setObjectName("btn_secondary")
    window.btn_results_more.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_results_more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    window.menu_results_more = QMenu(window)
    window.action_menu_export = QAction(strings.tr("btn_export"), window)
    window.action_menu_export.triggered.connect(window.export_results)
    window.menu_results_more.addAction(window.action_menu_export)
    window.menu_results_more.addSeparator()
    window.btn_save_plan = QAction(strings.tr("btn_save_operation_plan"), window)
    window.btn_save_plan.triggered.connect(window.save_operation_plan)
    window.menu_results_more.addAction(window.btn_save_plan)
    window.btn_load_plan = QAction(strings.tr("btn_load_operation_plan"), window)
    window.btn_load_plan.triggered.connect(window.load_operation_plan)
    window.menu_results_more.addAction(window.btn_load_plan)
    window.btn_results_more.setMenu(window.menu_results_more)

    window.btn_delete = QPushButton(strings.tr("btn_delete_selected"))
    window.btn_delete.setObjectName("btn_danger")
    window.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_delete.clicked.connect(window.delete_selected_files)

    bottom_layout.addWidget(window.btn_select_smart)
    bottom_layout.addWidget(window.btn_export)
    bottom_layout.addWidget(window.btn_results_more)

    window.lbl_action_meta = QLabel("")
    window.lbl_action_meta.setObjectName("filter_count")
    bottom_layout.addWidget(window.lbl_action_meta)

    bottom_layout.addStretch()
    bottom_layout.addWidget(window.btn_delete)
    results_layout.addWidget(window.action_bar, 0)

    # Default state
    window._set_results_view(False)
    window._update_results_summary(0)

    return page
