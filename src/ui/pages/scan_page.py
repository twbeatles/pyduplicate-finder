from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.ui.design_system.components.page_header import create_page_header
from src.ui.design_system.components.separators import create_vseparator
from src.ui.design_system.hidpi import fit_column_to_header
from src.ui.design_system.tokens import SPACING_LG, SPACING_MD
from src.utils.i18n import strings


def _create_separator() -> QFrame:
    """Backward-compatible alias (single shared separator implementation)."""
    return create_vseparator()


def build_scan_page(window) -> QWidget:
    """
    Build Scan page (settings + execution).

    This function intentionally assigns widgets onto the main window instance so
    the existing logic methods can keep referencing `self.<widget>` names.
    """
    page = QWidget()
    main_layout = QVBoxLayout(page)
    main_layout.setSpacing(SPACING_LG)
    main_layout.setContentsMargins(16, 12, 16, 12)

    # === Fluent page header (shared PageHeader pattern) ===
    scan_header_wrap, _scan_header_row, window.lbl_scan_title = create_page_header(
        strings.tr("nav_scan"), page
    )
    window.lbl_scan_title.setObjectName("page_title")
    main_layout.addWidget(scan_header_wrap)

    # === Settings & Scan Actions (Card style) ===
    window.top_container = QWidget()
    window.top_container.setObjectName("folder_card")
    top_main_layout = QVBoxLayout(window.top_container)
    top_main_layout.setSpacing(SPACING_LG)
    top_main_layout.setContentsMargins(16, 12, 16, 12)

    # --- Row 1: Folder Selection Header ---
    folder_header = QHBoxLayout()
    folder_header.setSpacing(SPACING_MD)

    folder_label = QLabel(strings.tr("grp_search_loc"))
    folder_label.setObjectName("card_title")
    folder_header.addWidget(folder_label)

    window.lbl_folder_count = QLabel("")
    window.lbl_folder_count.setObjectName("results_meta")
    folder_header.addWidget(window.lbl_folder_count)

    window.btn_add_folder = QPushButton(strings.tr("btn_add_folder"))
    window.btn_add_folder.setMinimumHeight(32)
    window.btn_add_folder.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_add_folder.clicked.connect(window.add_folder)

    window.btn_add_drive = QPushButton(strings.tr("btn_add_drive"))
    window.btn_add_drive.setMinimumHeight(32)
    window.btn_add_drive.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_add_drive.clicked.connect(window.add_drive_dialog)

    window.btn_remove_folder = QPushButton(strings.tr("btn_remove_folder"))
    window.btn_remove_folder.setMinimumHeight(32)
    window.btn_remove_folder.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_remove_folder.setToolTip(strings.tr("btn_remove_folder"))
    window.btn_remove_folder.clicked.connect(window.remove_selected_folder)

    window.btn_clear_folder = QPushButton(strings.tr("btn_clear"))
    window.btn_clear_folder.setMinimumHeight(32)
    window.btn_clear_folder.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_clear_folder.clicked.connect(window.clear_folders)

    folder_header.addStretch()
    folder_header.addWidget(window.btn_add_folder)
    folder_header.addWidget(window.btn_add_drive)
    folder_header.addWidget(window.btn_remove_folder)
    folder_header.addWidget(window.btn_clear_folder)
    top_main_layout.addLayout(folder_header)

    # --- Row 2: Folder Role Table ---
    window.tbl_folders = QTableWidget()
    window.tbl_folders.setColumnCount(2)
    window.tbl_folders.setHorizontalHeaderLabels(
        [strings.tr("col_path"), strings.tr("col_role")]
    )
    fhdr = window.tbl_folders.horizontalHeader()
    fhdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    fhdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
    fit_column_to_header(window.tbl_folders, 1, 140)
    window.tbl_folders.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows
    )
    window.tbl_folders.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    window.tbl_folders.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    window.tbl_folders.setMinimumHeight(80)
    window.list_folders = window.tbl_folders
    top_main_layout.addWidget(window.tbl_folders, 1)

    # --- Row 3: Collapsible Filter Options ---
    window.btn_filter_toggle = QPushButton(strings.tr("lbl_filter_options") + " ▼")
    window.btn_filter_toggle.setObjectName("filter_header")
    window.btn_filter_toggle.setCheckable(True)
    window.btn_filter_toggle.setChecked(True)
    window.btn_filter_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_filter_toggle.clicked.connect(window._toggle_filter_panel)
    top_main_layout.addWidget(window.btn_filter_toggle)

    window.filter_container = QWidget()
    window.filter_container.setObjectName("filter_card")
    filter_main_layout = QVBoxLayout(window.filter_container)
    filter_main_layout.setSpacing(SPACING_LG)
    filter_main_layout.setContentsMargins(16, 12, 16, 12)

    # Basic filters header
    window.lbl_filter_basic = QLabel(strings.tr("hdr_filters_basic"))
    window.lbl_filter_basic.setObjectName("section_header")
    filter_main_layout.addWidget(window.lbl_filter_basic)

    row1_layout = QHBoxLayout()
    row1_layout.setSpacing(SPACING_LG)

    ext_layout = QHBoxLayout()
    ext_layout.setSpacing(SPACING_MD)
    window.lbl_ext = QLabel(strings.tr("lbl_ext"))
    window.lbl_ext.setObjectName("filter_label")
    ext_layout.addWidget(window.lbl_ext)
    window.txt_extensions = QLineEdit()
    window.txt_extensions.setPlaceholderText(strings.tr("ph_ext"))
    window.txt_extensions.setMinimumWidth(120)
    window.txt_extensions.setMaximumWidth(180)
    window.txt_extensions.setMinimumHeight(32)
    ext_layout.addWidget(window.txt_extensions)
    row1_layout.addLayout(ext_layout)

    size_layout = QHBoxLayout()
    size_layout.setSpacing(SPACING_MD)
    window.lbl_min_size = QLabel(strings.tr("lbl_min_size"))
    window.lbl_min_size.setObjectName("filter_label")
    size_layout.addWidget(window.lbl_min_size)
    window.spin_min_size = QSpinBox()
    window.spin_min_size.setRange(0, 10000000)
    window.spin_min_size.setValue(0)
    window.spin_min_size.setSuffix(" KB")
    window.spin_min_size.setMinimumWidth(100)
    window.spin_min_size.setMaximumWidth(140)
    window.spin_min_size.setMinimumHeight(32)
    size_layout.addWidget(window.spin_min_size)
    row1_layout.addLayout(size_layout)

    filter_main_layout.addLayout(row1_layout)

    # Comparison header
    window.lbl_filter_compare = QLabel(strings.tr("hdr_filters_compare"))
    window.lbl_filter_compare.setObjectName("section_header")
    filter_main_layout.addWidget(window.lbl_filter_compare)

    row2_layout = QHBoxLayout()
    row2_layout.setSpacing(SPACING_LG)
    window.chk_same_name = QCheckBox(strings.tr("chk_same_name"))
    window.chk_same_name.setToolTip(strings.tr("tip_same_name"))
    window.chk_name_only = QCheckBox(strings.tr("chk_name_only"))
    window.chk_name_only.setToolTip(strings.tr("tip_name_only"))
    window.chk_byte_compare = QCheckBox(strings.tr("chk_byte_compare"))
    row2_layout.addWidget(window.chk_same_name)
    row2_layout.addWidget(window.chk_name_only)
    row2_layout.addWidget(window.chk_byte_compare)
    row2_layout.addStretch()
    filter_main_layout.addLayout(row2_layout)

    # Advanced header
    window.lbl_filter_advanced = QLabel(strings.tr("hdr_filters_advanced"))
    window.lbl_filter_advanced.setObjectName("section_header")
    filter_main_layout.addWidget(window.lbl_filter_advanced)

    # Advanced options: grouped grid (protection / similarity / patterns).
    # Previously a single 14-widget QHBox that overflowed at narrow widths.
    row3_layout = QGridLayout()
    row3_layout.setHorizontalSpacing(SPACING_LG)
    row3_layout.setVerticalSpacing(SPACING_MD)
    row3_layout.setColumnStretch(0, 1)
    row3_layout.setColumnStretch(1, 1)

    protect_row = QHBoxLayout()
    protect_row.setSpacing(SPACING_LG)
    window.chk_protect_system = QCheckBox(strings.tr("chk_protect_system"))
    window.chk_protect_system.setChecked(True)
    window.chk_use_trash = QCheckBox(strings.tr("chk_use_trash"))
    window.chk_use_trash.setToolTip(strings.tr("tip_use_trash"))
    window.chk_skip_hidden = QCheckBox(strings.tr("chk_skip_hidden"))
    window.chk_skip_hidden.setToolTip(strings.tr("tip_skip_hidden"))
    window.chk_follow_symlinks = QCheckBox(strings.tr("chk_follow_symlinks"))
    window.chk_follow_symlinks.setToolTip(strings.tr("tip_follow_symlinks"))
    protect_row.addWidget(window.chk_protect_system)
    protect_row.addWidget(window.chk_use_trash)
    protect_row.addWidget(window.chk_skip_hidden)
    protect_row.addWidget(window.chk_follow_symlinks)
    protect_row.addStretch()
    row3_layout.addLayout(protect_row, 0, 0, 1, 2)

    image_row = QHBoxLayout()
    image_row.setSpacing(SPACING_MD)
    window.chk_similar_image = QCheckBox(strings.tr("chk_similar_image"))
    window.chk_similar_image.setToolTip(strings.tr("tip_similar_image"))
    image_row.addWidget(window.chk_similar_image)
    window.lbl_similarity = QLabel(strings.tr("lbl_similarity_threshold"))
    window.spin_similarity = QDoubleSpinBox()
    window.spin_similarity.setRange(0.1, 1.0)
    window.spin_similarity.setSingleStep(0.05)
    window.spin_similarity.setValue(0.9)
    window.spin_similarity.setDecimals(2)
    window.spin_similarity.setMinimumWidth(80)
    window.spin_similarity.setEnabled(False)
    image_row.addWidget(window.lbl_similarity)
    image_row.addWidget(window.spin_similarity)
    image_row.addStretch()
    row3_layout.addLayout(image_row, 1, 0)

    doc_row = QHBoxLayout()
    doc_row.setSpacing(SPACING_MD)
    window.chk_similar_document = QCheckBox(strings.tr("chk_similar_document"))
    window.chk_similar_document.setToolTip(strings.tr("tip_similar_document"))
    doc_row.addWidget(window.chk_similar_document)
    window.lbl_document_similarity = QLabel(
        strings.tr("lbl_document_similarity_threshold")
    )
    window.spin_document_similarity = QDoubleSpinBox()
    window.spin_document_similarity.setRange(0.1, 1.0)
    window.spin_document_similarity.setSingleStep(0.05)
    window.spin_document_similarity.setValue(0.9)
    window.spin_document_similarity.setDecimals(2)
    window.spin_document_similarity.setMinimumWidth(80)
    window.spin_document_similarity.setEnabled(False)
    doc_row.addWidget(window.lbl_document_similarity)
    doc_row.addWidget(window.spin_document_similarity)
    doc_row.addStretch()
    row3_layout.addLayout(doc_row, 1, 1)

    window.btn_exclude_patterns = QPushButton(strings.tr("btn_exclude_patterns"))
    window.btn_exclude_patterns.setMinimumHeight(32)
    window.btn_exclude_patterns.setObjectName("btn_icon")
    window.btn_exclude_patterns.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_exclude_patterns.clicked.connect(window.open_exclude_patterns_dialog)

    window.btn_include_patterns = QPushButton(strings.tr("btn_include_patterns"))
    window.btn_include_patterns.setMinimumHeight(32)
    window.btn_include_patterns.setObjectName("btn_icon")
    window.btn_include_patterns.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_include_patterns.clicked.connect(window.open_include_patterns_dialog)

    patterns_row = QHBoxLayout()
    patterns_row.setSpacing(SPACING_MD)
    patterns_row.addWidget(window.btn_include_patterns)
    patterns_row.addWidget(window.btn_exclude_patterns)
    patterns_row.addStretch()
    row3_layout.addLayout(patterns_row, 2, 0, 1, 2)
    filter_main_layout.addLayout(row3_layout)

    # Scan strategy header
    window.lbl_filter_strategy = QLabel(strings.tr("hdr_filters_strategy"))
    window.lbl_filter_strategy.setObjectName("section_header")
    filter_main_layout.addWidget(window.lbl_filter_strategy)

    # Strategy row: policy + compare mode + detection toggles.
    row4_layout = QHBoxLayout()
    row4_layout.setSpacing(SPACING_MD)

    window.lbl_selection_policy = QLabel(strings.tr("lbl_selection_policy"))
    window.cmb_selection_policy = QComboBox()
    window.cmb_selection_policy.addItem(strings.tr("opt_policy_smart"), "smart")
    window.cmb_selection_policy.addItem(strings.tr("opt_policy_oldest"), "oldest")
    window.cmb_selection_policy.addItem(strings.tr("opt_policy_newest"), "newest")
    window.cmb_selection_policy.addItem(
        strings.tr("opt_policy_path_shortest"), "path_shortest"
    )
    window.cmb_selection_policy.addItem(
        strings.tr("opt_policy_extension_priority"), "extension_priority"
    )
    window.cmb_selection_policy.addItem(
        strings.tr("opt_policy_primary_keep"), "primary_keep"
    )
    row4_layout.addWidget(window.lbl_selection_policy)
    row4_layout.addWidget(window.cmb_selection_policy)

    window.lbl_compare_mode = QLabel(strings.tr("lbl_compare_mode"))
    window.cmb_compare_mode = QComboBox()
    window.cmb_compare_mode.addItem(strings.tr("opt_compare_none"), "none")
    window.cmb_compare_mode.addItem(
        strings.tr("opt_compare_collections"), "collections"
    )
    row4_layout.addWidget(window.lbl_compare_mode)
    row4_layout.addWidget(window.cmb_compare_mode)

    window.chk_mixed_mode = QCheckBox(strings.tr("chk_mixed_mode"))
    window.chk_mixed_mode.setToolTip(strings.tr("tip_mixed_mode"))
    row4_layout.addWidget(window.chk_mixed_mode)

    window.chk_detect_folder_dup = QCheckBox(strings.tr("chk_detect_folder_dup"))
    window.chk_detect_folder_dup.setToolTip(strings.tr("tip_detect_folder_dup"))
    row4_layout.addWidget(window.chk_detect_folder_dup)

    window.chk_incremental_rescan = QCheckBox(strings.tr("chk_incremental_rescan"))
    window.chk_incremental_rescan.setToolTip(strings.tr("tip_incremental_rescan"))
    row4_layout.addWidget(window.chk_incremental_rescan)

    row4_layout.addStretch()
    filter_main_layout.addLayout(row4_layout)

    # Session row: exemptions / cleanup / watch / baseline / strict mode.
    row5_layout = QHBoxLayout()
    row5_layout.setSpacing(SPACING_MD)

    window.chk_apply_exemptions = QCheckBox(strings.tr("chk_apply_exemptions"))
    window.chk_apply_exemptions.setChecked(True)
    window.chk_apply_exemptions.setToolTip(strings.tr("tip_apply_exemptions"))
    row5_layout.addWidget(window.chk_apply_exemptions)

    window.chk_post_cleanup_empty_dirs = QCheckBox(
        strings.tr("chk_post_cleanup_empty_dirs")
    )
    window.chk_post_cleanup_empty_dirs.setToolTip(
        strings.tr("tip_post_cleanup_empty_dirs")
    )
    row5_layout.addWidget(window.chk_post_cleanup_empty_dirs)

    window.chk_watch_mode = QCheckBox(strings.tr("chk_watch_mode"))
    window.chk_watch_mode.setToolTip(strings.tr("tip_watch_mode"))
    row5_layout.addWidget(window.chk_watch_mode)

    window.lbl_baseline_session = QLabel(strings.tr("lbl_baseline_session"))
    window.cmb_baseline_session = QComboBox()
    window.cmb_baseline_session.setMinimumWidth(220)
    window.cmb_baseline_session.setEnabled(False)
    row5_layout.addWidget(window.lbl_baseline_session)
    row5_layout.addWidget(window.cmb_baseline_session)

    window.chk_strict_mode = QCheckBox(strings.tr("chk_strict_mode"))
    window.chk_strict_mode.setToolTip(strings.tr("tip_strict_mode"))
    row5_layout.addWidget(window.chk_strict_mode)

    window.lbl_strict_max_errors = QLabel(strings.tr("lbl_strict_max_errors"))
    window.spin_strict_max_errors = QSpinBox()
    window.spin_strict_max_errors.setRange(0, 1000000)
    window.spin_strict_max_errors.setValue(0)
    window.spin_strict_max_errors.setMinimumWidth(90)
    window.spin_strict_max_errors.setEnabled(False)
    row5_layout.addWidget(window.lbl_strict_max_errors)
    row5_layout.addWidget(window.spin_strict_max_errors)

    row5_layout.addStretch()
    filter_main_layout.addLayout(row5_layout)

    window.chk_name_only.toggled.connect(window._sync_filter_states)
    window.chk_similar_image.toggled.connect(window._sync_filter_states)
    window.chk_similar_document.toggled.connect(window._sync_filter_states)
    window.chk_mixed_mode.toggled.connect(window._sync_filter_states)
    window.chk_incremental_rescan.toggled.connect(window._sync_filter_states)
    window.chk_incremental_rescan.toggled.connect(window.refresh_incremental_baselines)
    window.chk_strict_mode.toggled.connect(window._sync_filter_states)
    window.chk_strict_mode.toggled.connect(window.refresh_incremental_baselines)
    window.chk_same_name.toggled.connect(window.refresh_incremental_baselines)
    window.chk_name_only.toggled.connect(window.refresh_incremental_baselines)
    window.chk_byte_compare.toggled.connect(window.refresh_incremental_baselines)
    window.chk_similar_image.toggled.connect(window.refresh_incremental_baselines)
    window.chk_similar_document.toggled.connect(window.refresh_incremental_baselines)
    window.chk_mixed_mode.toggled.connect(window.refresh_incremental_baselines)
    window.chk_detect_folder_dup.toggled.connect(window.refresh_incremental_baselines)
    window.cmb_selection_policy.currentIndexChanged.connect(
        window.refresh_incremental_baselines
    )
    window.cmb_compare_mode.currentIndexChanged.connect(
        window.refresh_incremental_baselines
    )
    window.chk_apply_exemptions.toggled.connect(window.refresh_incremental_baselines)
    window.chk_post_cleanup_empty_dirs.toggled.connect(
        window.refresh_incremental_baselines
    )
    window.chk_watch_mode.toggled.connect(window.refresh_incremental_baselines)
    window.chk_skip_hidden.toggled.connect(window.refresh_incremental_baselines)
    window.chk_follow_symlinks.toggled.connect(window.refresh_incremental_baselines)
    window.txt_extensions.textChanged.connect(window.refresh_incremental_baselines)
    window.spin_min_size.valueChanged.connect(window.refresh_incremental_baselines)
    window.spin_document_similarity.valueChanged.connect(
        window.refresh_incremental_baselines
    )
    window.spin_strict_max_errors.valueChanged.connect(
        window.refresh_incremental_baselines
    )

    top_main_layout.addWidget(window.filter_container)
    window._sync_filter_states()

    # --- Row 4: Action Buttons (Primary vs Secondary, srtgo action-bar pattern) ---
    action_layout = QHBoxLayout()
    action_layout.setSpacing(SPACING_LG)

    window.btn_start_scan = QPushButton(strings.tr("btn_start_scan"))
    window.btn_start_scan.setMinimumHeight(40)
    window.btn_start_scan.setMinimumWidth(150)
    window.btn_start_scan.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_start_scan.setObjectName("btn_primary")
    window.btn_start_scan.clicked.connect(window.start_scan)

    window.btn_stop_scan = QPushButton(strings.tr("scan_stop"))
    window.btn_stop_scan.setMinimumHeight(40)
    window.btn_stop_scan.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_stop_scan.clicked.connect(window.stop_scan)
    window.btn_stop_scan.setEnabled(False)

    action_layout.addWidget(window.btn_start_scan)
    action_layout.addWidget(window.btn_stop_scan)

    window.lbl_scan_stage = QLabel(
        strings.tr("msg_scan_stage").format(stage=strings.tr("status_ready"))
    )
    window.lbl_scan_stage.setObjectName("stage_badge")
    action_layout.addWidget(window.lbl_scan_stage)
    action_layout.addStretch()
    top_main_layout.addLayout(action_layout)

    # --- Row 5: Last results summary + CTA ---
    summary_row = QHBoxLayout()
    summary_row.setSpacing(SPACING_MD)
    window.lbl_scan_summary = QLabel("")
    window.lbl_scan_summary.setObjectName("results_meta")
    summary_row.addWidget(window.lbl_scan_summary, 1)

    window.btn_go_results = QPushButton(strings.tr("nav_results"))
    window.btn_go_results.setMinimumHeight(32)
    window.btn_go_results.setCursor(Qt.CursorShape.PointingHandCursor)
    window.btn_go_results.setObjectName("btn_secondary")
    window.btn_go_results.setEnabled(False)
    window.btn_go_results.clicked.connect(lambda: window._navigate_to("results"))
    summary_row.addWidget(window.btn_go_results)
    top_main_layout.addLayout(summary_row)

    main_layout.addWidget(window.top_container, 0)

    # Drag & Drop folder support lives on the main window; the table is here.
    try:
        window.tbl_folders.itemSelectionChanged.connect(window._on_folders_changed)
    except Exception:
        pass

    return page
