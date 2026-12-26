from src.ui.design_system.icons import asset_url


class _LegacyThemeStyle:
    """
    Centralized theme management for the application.
    Enhanced with modern design tokens, typography scale,
    and comprehensive widget styling.
    """

    # ── Typography Design Tokens ──
    FONT_FAMILY = "'Segoe UI', 'Malgun Gothic', -apple-system, sans-serif"
    FONT_SIZE_XS = "8pt"
    FONT_SIZE_SM = "9pt"
    FONT_SIZE_BASE = "10pt"
    FONT_SIZE_MD = "11pt"
    FONT_SIZE_LG = "12pt"
    FONT_SIZE_XL = "13pt"
    FONT_SIZE_2XL = "16pt"

    # ── Spacing / Radius Tokens ──
    RADIUS_SM = "6px"
    RADIUS_MD = "8px"
    RADIUS_LG = "12px"
    RADIUS_XL = "16px"
    RADIUS_PILL = "999px"

    LIGHT_PALETTE = {
        # Base colors
        "bg": "#f8f9fa",
        "fg": "#1a1a2e",
        "panel": "#ffffff",
        "border": "#e1e4e8",
        # Card & Container
        "card_bg": "#ffffff",
        "card_border": "#e8eaed",
        "card_shadow": "rgba(0, 0, 0, 0.06)",
        # Accent colors - Warm tones
        "primary": "#4f46e5",  # Indigo: text, borders, icons
        "primary_hover": "#4338ca",
        "primary_light": "#eef2ff",
        "success": "#047857",
        "success_hover": "#065f46",
        "success_light": "#d1fae5",
        "danger": "#dc2626",
        "danger_hover": "#b91c1c",
        "danger_light": "#fee2e2",
        "warning": "#f59e0b",
        "warning_light": "#fef3c7",
        # Fills that carry white text (>= 4.5:1). Keep separate from the text
        # accents above: dark mode needs a light accent but a darker fill.
        "primary_fill": "#4f46e5",
        "primary_fill_hover": "#4338ca",
        "danger_fill": "#dc2626",
        "danger_fill_hover": "#b91c1c",
        "disabled_fg": "#98a2b3",
        "disabled_bg": "#eef0f3",
        # Sidebar
        "sidebar_bg": "#4338ca",
        "sidebar_fg": "#dedcf7",
        # Focus & Shadows
        "focus_ring": "rgba(79, 70, 229, 0.35)",
        "shadow_sm": "rgba(0, 0, 0, 0.05)",
        "shadow_md": "rgba(0, 0, 0, 0.1)",
        # Text
        "text_primary": "#1a1a2e",
        "text_secondary": "#5b6472",
        "text_tertiary": "#667085",
        # Interactive
        "highlight": "#f0f7ff",
        "hover": "#f3f4f6",
        "active": "#e5e7eb",
        # Components
        "header_bg": "#f1f3f5",
        "input_bg": "#ffffff",
        "input_border": "#8a919e",
        "input_focus": "#4f46e5",
        # Tree/List specific - Warmer tones
        "group_bg": "#fef7ed",  # Warm cream
        "group_fg": "#78350f",  # Warm brown
        "group_border": "#fed7aa",
        "row_alt": "#fafbfc",
        # Preview
        "preview_bg": "#f5f6f7",
        "preview_border": "#e1e4e8",
        "preview_text": "#374151",
        # Scrollbar
        "scrollbar_bg": "#f1f3f5",
        "scrollbar_handle": "#c1c9d2",
        "scrollbar_hover": "#a8b2bd",
    }

    DARK_PALETTE = {
        # Base colors
        "bg": "#0d1117",
        "fg": "#e6edf3",
        "panel": "#161b22",
        "border": "#30363d",
        # Card & Container
        "card_bg": "#1c2128",
        "card_border": "#30363d",
        "card_shadow": "rgba(0, 0, 0, 0.4)",
        # Accent colors - Warm tones
        "primary": "#a5b4fc",  # Light indigo: text, borders, icons
        "primary_hover": "#c7d2fe",
        "primary_light": "#2a2d5c",
        "success": "#3fb950",
        "success_hover": "#56d364",
        "success_light": "#1f4d2e",
        "danger": "#f85149",
        "danger_hover": "#ff7b72",
        "danger_light": "#4d1f1f",
        "warning": "#d29922",
        "warning_light": "#4d3d1f",
        # Fills that carry white text (>= 4.5:1). Keep separate from the text
        # accents above: dark mode needs a light accent but a darker fill.
        "primary_fill": "#5b5fe0",
        "primary_fill_hover": "#4f46e5",
        "danger_fill": "#cf3a3a",
        "danger_fill_hover": "#b62324",
        "disabled_fg": "#6e7681",
        "disabled_bg": "#262c34",
        # Sidebar
        "sidebar_bg": "#1e1b4b",
        "sidebar_fg": "#dedcf7",
        # Focus & Shadows
        "focus_ring": "rgba(165, 180, 252, 0.35)",
        "shadow_sm": "rgba(0, 0, 0, 0.2)",
        "shadow_md": "rgba(0, 0, 0, 0.3)",
        # Text
        "text_primary": "#e6edf3",
        "text_secondary": "#9da7b3",
        "text_tertiary": "#8b949e",
        # Interactive
        "highlight": "#1f2937",
        "hover": "#21262d",
        "active": "#30363d",
        # Components
        "header_bg": "#161b22",
        "input_bg": "#0d1117",
        "input_border": "#6e7681",
        "input_focus": "#a5b4fc",
        # Tree/List specific - Warmer tones
        "group_bg": "#292524",  # Warm stone
        "group_fg": "#fef3c7",  # Warm amber
        "group_border": "#44403c",
        "row_alt": "#161b22",
        # Preview
        "preview_bg": "#161b22",
        "preview_border": "#30363d",
        "preview_text": "#c9d1d9",
        # Scrollbar
        "scrollbar_bg": "#161b22",
        "scrollbar_handle": "#30363d",
        "scrollbar_hover": "#484f58",
    }

    @staticmethod
    def get_palette(mode="light"):
        return (
            _LegacyThemeStyle.DARK_PALETTE
            if mode == "dark"
            else _LegacyThemeStyle.LIGHT_PALETTE
        )

    @staticmethod
    def get_stylesheet(mode="light"):
        c = _LegacyThemeStyle.get_palette(mode)
        t = _LegacyThemeStyle  # shorthand for token access
        icon_mode = "dark" if mode == "dark" else "light"
        ic_check = asset_url("check-white")
        ic_down = asset_url(f"chevron-down-{icon_mode}")
        ic_up = asset_url(f"chevron-up-{icon_mode}")
        ic_right = asset_url(f"chevron-right-{icon_mode}")

        return f"""
            /* ==================== GLOBAL RESET ==================== */
            QMainWindow, QDialog {{
                background-color: {c["bg"]};
                color: {c["fg"]};
            }}

            QWidget {{
                font-family: {t.FONT_FAMILY};
                font-size: {t.FONT_SIZE_BASE};
                color: {c["text_primary"]};
            }}

            QLabel {{
                color: {c["text_primary"]};
                background: transparent;
            }}

            /* ==================== GROUPBOX (Card Style) ==================== */
            QGroupBox {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["card_border"]};
                border-radius: {t.RADIUS_LG};
                margin-top: 16px;
                padding: 16px 12px 12px 12px;
                font-weight: 600;
            }}

            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 16px;
                top: 8px;
                padding: 4px 12px;
                background-color: transparent;
                color: {c["text_primary"]};
                border-radius: {t.RADIUS_SM};
                font-size: {t.FONT_SIZE_BASE};
                font-weight: 600;
            }}

            /* ==================== BUTTONS ==================== */
            QPushButton {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 8px 18px;
                color: {c["text_primary"]};
                font-weight: 500;
                font-size: {t.FONT_SIZE_BASE};
                min-height: 20px;
            }}

            QPushButton:hover {{
                background-color: {c["hover"]};
                border-color: {c["primary"]};
            }}

            QPushButton:pressed {{
                background-color: {c["active"]};
            }}

            QPushButton:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 7px 17px;
            }}

            QPushButton:checked {{
                background-color: {c["primary_light"]};
                border-color: {c["primary"]};
                color: {c["primary"]};
            }}

            QPushButton:disabled {{
                color: {c["disabled_fg"]};
                background-color: {c["disabled_bg"]};
                border-color: {c["border"]};
            }}

            /* Primary Button: one per view */
            QPushButton#btn_primary {{
                background-color: {c["primary_fill"]};
                color: #ffffff;
                border: 2px solid {c["primary_fill"]};
                border-radius: {t.RADIUS_MD};
                font-weight: 600;
                font-size: {t.FONT_SIZE_MD};
                padding: 8px 20px;
            }}
            QPushButton#btn_primary:hover, QPushButton#btn_primary:pressed {{
                background-color: {c["primary_fill_hover"]};
                border-color: {c["primary_fill_hover"]};
            }}
            QPushButton#btn_primary:focus {{
                border-color: {c["text_primary"]};
            }}
            QPushButton#btn_primary:disabled {{
                background-color: {c["disabled_bg"]};
                border-color: {c["disabled_bg"]};
                color: {c["disabled_fg"]};
            }}

            /* Danger Button: destructive actions only */
            QPushButton#btn_danger {{
                background-color: {c["danger_fill"]};
                color: #ffffff;
                border: 2px solid {c["danger_fill"]};
                border-radius: {t.RADIUS_MD};
                font-weight: 600;
                font-size: {t.FONT_SIZE_MD};
                padding: 8px 20px;
            }}
            QPushButton#btn_danger:hover, QPushButton#btn_danger:pressed {{
                background-color: {c["danger_fill_hover"]};
                border-color: {c["danger_fill_hover"]};
            }}
            QPushButton#btn_danger:focus {{
                border-color: {c["text_primary"]};
            }}
            QPushButton#btn_danger:disabled {{
                background-color: {c["disabled_bg"]};
                border-color: {c["disabled_bg"]};
                color: {c["disabled_fg"]};
            }}

            /* Secondary Button (push + tool button share one look) */
            QPushButton#btn_secondary, QToolButton#btn_secondary {{
                background-color: {c["primary_light"]};
                border: 2px solid {c["primary_light"]};
                border-radius: {t.RADIUS_MD};
                color: {c["primary"]};
                font-weight: 600;
                font-size: {t.FONT_SIZE_BASE};
                padding: 7px 17px;
            }}
            QPushButton#btn_secondary:hover, QToolButton#btn_secondary:hover {{
                background-color: {c["hover"]};
                border-color: {c["primary"]};
            }}
            QPushButton#btn_secondary:pressed, QToolButton#btn_secondary:pressed {{
                background-color: {c["active"]};
            }}
            QPushButton#btn_secondary:focus, QToolButton#btn_secondary:focus {{
                border-color: {c["input_focus"]};
            }}
            QPushButton#btn_secondary:disabled, QToolButton#btn_secondary:disabled {{
                background-color: {c["disabled_bg"]};
                border-color: {c["disabled_bg"]};
                color: {c["disabled_fg"]};
            }}
            QToolButton#btn_secondary[popupMode="1"] {{
                padding-right: 36px;
            }}

            /* Icon Button - Compact style for toolbar-like buttons */
            QPushButton#btn_icon {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: {t.RADIUS_MD};
                padding: 8px 12px;
                min-width: 32px;
            }}
            QPushButton#btn_icon:hover {{
                background-color: {c["hover"]};
                border-color: {c["border"]};
            }}
            QPushButton#btn_icon:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 7px 11px;
            }}

            /* Filter Header Button */
            QPushButton#filter_header {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["card_border"]};
                border-radius: {t.RADIUS_MD};
                padding: 10px 14px;
                text-align: left;
                font-weight: 600;
                font-size: {t.FONT_SIZE_BASE};
                color: {c["text_primary"]};
            }}
            QPushButton#filter_header:hover {{
                border-color: {c["primary"]};
                background-color: {c["hover"]};
            }}
            QPushButton#filter_header:checked {{
                background-color: {c["primary_light"]};
                border-color: {c["primary"]};
                color: {c["text_primary"]};
                border-bottom-left-radius: 0;
                border-bottom-right-radius: 0;
            }}
            QPushButton#filter_header:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 9px 13px;
            }}

            /* ==================== INPUT FIELDS ==================== */
            QLineEdit, QSpinBox, QDoubleSpinBox {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["input_border"]};
                border-radius: {t.RADIUS_MD};
                padding: 8px 12px;
                color: {c["text_primary"]};
                font-size: {t.FONT_SIZE_BASE};
                selection-background-color: {c["primary_fill"]};
                selection-color: #ffffff;
            }}

            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 7px 11px;
            }}

            QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled,
            QComboBox:disabled {{
                background-color: {c["disabled_bg"]};
                border-color: {c["border"]};
                color: {c["disabled_fg"]};
            }}

            QSpinBox, QDoubleSpinBox {{
                padding-right: 28px;
            }}
            QSpinBox::up-button, QDoubleSpinBox::up-button {{
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 24px;
                margin: 2px 2px 0 0;
                border: none;
                border-top-right-radius: {t.RADIUS_SM};
                background: transparent;
            }}
            QSpinBox::down-button, QDoubleSpinBox::down-button {{
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 24px;
                margin: 0 2px 2px 0;
                border: none;
                border-bottom-right-radius: {t.RADIUS_SM};
                background: transparent;
            }}
            QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
            QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
                background-color: {c["hover"]};
            }}
            QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
                image: url("{ic_up}");
                width: 12px;
                height: 12px;
            }}
            QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
                image: url("{ic_down}");
                width: 12px;
                height: 12px;
            }}

            QLineEdit::placeholder {{
                color: {c["text_tertiary"]};
            }}

            /* ==================== COMBOBOX ==================== */
            QComboBox {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["input_border"]};
                border-radius: {t.RADIUS_MD};
                padding: 8px 12px;
                color: {c["text_primary"]};
                font-size: {t.FONT_SIZE_BASE};
                min-height: 20px;
            }}
            QComboBox:hover {{
                border-color: {c["primary"]};
            }}
            QComboBox:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 7px 11px;
            }}
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: center right;
                width: 28px;
                border: none;
            }}
            QComboBox::down-arrow {{
                image: url("{ic_down}");
                width: 14px;
                height: 14px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 4px;
                color: {c["text_primary"]};
                selection-background-color: {c["primary_fill"]};
                selection-color: #ffffff;
                outline: none;
            }}
            QComboBox QAbstractItemView::item {{
                padding: 8px 12px;
                border-radius: {t.RADIUS_SM};
                min-height: 28px;
            }}
            QComboBox QAbstractItemView::item:hover {{
                background-color: {c["hover"]};
            }}

            /* ==================== CHECKBOX ==================== */
            QCheckBox {{
                spacing: 8px;
                color: {c["text_primary"]};
                padding: 4px 0;
                font-size: {t.FONT_SIZE_BASE};
            }}

            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border: 2px solid {c["input_border"]};
                border-radius: {t.RADIUS_SM};
                background-color: {c["input_bg"]};
            }}

            QCheckBox::indicator:hover {{
                border-color: {c["primary"]};
            }}

            QCheckBox::indicator:checked {{
                background-color: {c["primary_fill"]};
                border-color: {c["primary_fill"]};
                image: url("{ic_check}");
            }}

            QCheckBox::indicator:focus {{
                border-color: {c["input_focus"]};
            }}

            QCheckBox::indicator:checked:focus {{
                border-color: {c["text_primary"]};
            }}

            QCheckBox:disabled, QLabel:disabled {{
                color: {c["disabled_fg"]};
            }}

            QCheckBox::indicator:disabled {{
                background-color: {c["disabled_bg"]};
                border-color: {c["border"]};
            }}

            QCheckBox::indicator:checked:disabled {{
                background-color: {c["disabled_fg"]};
                border-color: {c["disabled_fg"]};
            }}

            /* ==================== LIST WIDGET ==================== */
            QListWidget {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 4px;
                outline: none;
            }}

            QListWidget::item {{
                padding: 10px 12px;
                border-radius: {t.RADIUS_SM};
                margin: 2px 4px;
                color: {c["text_primary"]};
            }}

            QListWidget::item:selected {{
                background-color: {c["primary_fill"]};
                color: #ffffff;
            }}

            QListWidget::item:hover:!selected {{
                background-color: {c["hover"]};
            }}

            /* ==================== TABLE WIDGET ==================== */
            QTableWidget {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                gridline-color: {c["border"]};
                outline: none;
                font-size: {t.FONT_SIZE_SM};
            }}

            QTableWidget::item {{
                padding: 8px 10px;
                color: {c["text_primary"]};
                border-bottom: 1px solid {c["border"]};
            }}

            QTableWidget::item:selected {{
                background-color: {c["primary_fill"]};
                color: #ffffff;
            }}

            QTableWidget::item:hover:!selected {{
                background-color: {c["hover"]};
            }}

            QTableWidget QHeaderView::section {{
                background-color: {c["header_bg"]};
                color: {c["text_secondary"]};
                padding: 10px 12px;
                border: none;
                border-right: 1px solid {c["border"]};
                border-bottom: 2px solid {c["border"]};
                font-weight: 600;
                font-size: {t.FONT_SIZE_SM};
            }}

            QTableWidget QHeaderView::section:last {{
                border-right: none;
            }}

            /* ==================== TREE WIDGET ==================== */
            QTreeWidget {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 4px;
                outline: none;
                alternate-background-color: {c["row_alt"]};
            }}

            QTreeWidget::item {{
                padding: 8px 6px;
                border-radius: {t.RADIUS_SM};
                min-height: 32px;
            }}

            QTreeWidget::item:selected {{
                background-color: {c["primary_fill"]};
                color: #ffffff;
            }}

            QTreeWidget::item:hover:!selected {{
                background-color: {c["hover"]};
            }}

            QTreeWidget::branch {{
                background: transparent;
            }}
            QTreeWidget::branch:has-children:closed {{
                image: url("{ic_right}");
            }}
            QTreeWidget::branch:has-children:open {{
                image: url("{ic_down}");
            }}

            /* Header filler, table corner and scroll corner follow the theme */
            QHeaderView {{
                background-color: {c["header_bg"]};
                border: none;
            }}
            QTableCornerButton::section {{
                background-color: {c["header_bg"]};
                border: none;
            }}
            QAbstractScrollArea::corner {{
                background: transparent;
                border: none;
            }}

            /* Tree Header */
            QHeaderView::section {{
                background-color: {c["header_bg"]};
                color: {c["text_secondary"]};
                padding: 10px 8px;
                border: none;
                border-right: 1px solid {c["border"]};
                border-bottom: 2px solid {c["border"]};
                font-weight: 600;
                font-size: {t.FONT_SIZE_BASE};
            }}

            QHeaderView::section:last {{
                border-right: none;
            }}

            /* ==================== SCROLLBARS ==================== */
            QScrollBar:vertical {{
                background: {c["scrollbar_bg"]};
                width: 12px;
                margin: 4px 2px;
                border-radius: 6px;
            }}

            QScrollBar::handle:vertical {{
                background: {c["scrollbar_handle"]};
                min-height: 30px;
                border-radius: {t.RADIUS_SM};
                margin: 2px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: {c["scrollbar_hover"]};
            }}

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}

            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: transparent;
            }}

            QScrollBar:horizontal {{
                background: {c["scrollbar_bg"]};
                height: 12px;
                margin: 2px 4px;
                border-radius: 6px;
            }}

            QScrollBar::handle:horizontal {{
                background: {c["scrollbar_handle"]};
                min-width: 30px;
                border-radius: {t.RADIUS_SM};
                margin: 2px;
            }}

            QScrollBar::handle:horizontal:hover {{
                background: {c["scrollbar_hover"]};
            }}

            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}

            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
                background: transparent;
            }}

            /* ==================== SPLITTER ==================== */
            QSplitter::handle {{
                background-color: {c["bg"]};
            }}

            QSplitter::handle:vertical {{
                height: 8px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 transparent, stop:0.4 {c["border"]},
                    stop:0.6 {c["border"]}, stop:1 transparent);
            }}

            QSplitter::handle:horizontal {{
                width: 8px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 transparent, stop:0.4 {c["border"]},
                    stop:0.6 {c["border"]}, stop:1 transparent);
            }}

            QSplitter::handle:hover {{
                background: {c["primary"]};
                border-radius: {t.RADIUS_SM};
            }}

            /* ==================== TOOLBAR ==================== */
            QToolBar {{
                background: {c["panel"]};
                border: none;
                border-bottom: 1px solid {c["border"]};
                spacing: 6px;
                padding: 6px 12px;
            }}

            /* Overflow button: the only way to the hidden actions when narrow */
            QToolButton#qt_toolbar_ext_button {{
                background: {c["primary_light"]};
                qproperty-icon: url("{ic_down}");
                padding: 0px;
            }}

            QToolBar::separator {{
                width: 1px;
                background: {c["border"]};
                margin: 4px 6px;
            }}

            QToolButton {{
                background: transparent;
                border: none;
                border-radius: {t.RADIUS_SM};
                padding: 6px 10px;
                color: {c["text_primary"]};
                font-weight: 500;
                font-size: {t.FONT_SIZE_SM};
            }}

            QToolButton:hover {{
                background-color: {c["hover"]};
            }}

            QToolButton:pressed {{
                background-color: {c["active"]};
            }}

            QToolButton:checked {{
                background-color: {c["primary_light"]};
                color: {c["primary"]};
            }}

            QToolButton:focus {{
                border: 2px solid {c["input_focus"]};
                padding: 4px 8px;
            }}

            QToolButton:disabled {{
                color: {c["disabled_fg"]};
            }}

            QToolButton[popupMode="2"] {{
                padding-right: 26px;
            }}

            QToolButton::menu-indicator {{
                image: url("{ic_down}");
                subcontrol-origin: padding;
                subcontrol-position: center right;
                right: 6px;
                width: 12px;
                height: 12px;
            }}

            QToolButton::menu-button {{
                width: 28px;
                border: none;
                border-left: 1px solid {c["border"]};
                background: transparent;
            }}

            QToolButton::menu-arrow {{
                image: url("{ic_down}");
                width: 12px;
                height: 12px;
            }}

            /* ==================== PROGRESS BAR ==================== */
            QProgressBar {{
                border: none;
                border-radius: {t.RADIUS_SM};
                background-color: {c["active"]};
                text-align: center;
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_XS};
            }}

            QProgressBar::chunk {{
                background-color: {c["primary"]};
                border-radius: {t.RADIUS_SM};
            }}

            /* ==================== MENU ==================== */
            QMenu {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 6px;
            }}

            QMenu::item {{
                padding: 10px 32px 10px 16px;
                border-radius: {t.RADIUS_SM};
                color: {c["text_primary"]};
            }}

            QMenu::item:selected {{
                background-color: {c["hover"]};
            }}

            QMenu::item:disabled {{
                color: {c["disabled_fg"]};
            }}

            QMenu::separator {{
                height: 1px;
                background: {c["border"]};
                margin: 6px 8px;
            }}

            /* ==================== MESSAGE BOX / DIALOG ==================== */
            QMessageBox, QProgressDialog {{
                background-color: {c["card_bg"]};
            }}

            QMessageBox QLabel, QProgressDialog QLabel {{
                color: {c["text_primary"]};
                font-size: {t.FONT_SIZE_MD};
            }}

            QMessageBox QPushButton, QProgressDialog QPushButton {{
                min-width: 80px;
            }}

            /* ==================== SCROLL AREA ==================== */
            QScrollArea {{
                background-color: {c["preview_bg"]};
                border: 1px solid {c["preview_border"]};
                border-radius: {t.RADIUS_MD};
            }}

            QScrollArea > QWidget > QWidget {{
                background-color: {c["preview_bg"]};
            }}

            QScrollArea#page_scroll, QScrollArea#page_scroll > QWidget > QWidget {{
                background-color: {c["bg"]};
                border: none;
            }}

            /* ==================== TEXT EDIT (Preview) ==================== */
            QTextEdit {{
                background-color: {c["input_bg"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_MD};
                padding: 12px;
                color: {c["text_primary"]};
                selection-background-color: {c["primary_fill"]};
            }}

            /* ==================== TOOLTIP ==================== */
            QToolTip {{
                background-color: {c["card_bg"]};
                color: {c["text_primary"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_SM};
                padding: 8px 12px;
                font-size: {t.FONT_SIZE_BASE};
            }}

            /* ==================== STATUS LABEL ==================== */
            QLabel#status_label {{
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_BASE};
                padding: 4px 8px;
            }}

            QLabel#stage_badge {{
                background-color: {c["primary_light"]};
                color: {c["primary"]};
                border: 1px solid {c["primary"]};
                border-radius: {t.RADIUS_LG};
                padding: 4px 10px;
                font-size: {t.FONT_SIZE_SM};
                font-weight: 500;
            }}

            QLabel#filter_count {{
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_SM};
                padding: 2px 8px;
            }}

            /* ==================== RESULTS HEADER ==================== */
            QLabel#results_title {{
                font-weight: 700;
                font-size: {t.FONT_SIZE_MD};
                color: {c["text_primary"]};
            }}

            QLabel#results_meta {{
                background-color: {c["primary_light"]};
                color: {c["primary"]};
                border-radius: {t.RADIUS_LG};
                padding: 4px 10px;
                font-size: {t.FONT_SIZE_SM};
                font-weight: 500;
            }}

            QLabel#empty_state {{
                color: {c["text_tertiary"]};
                font-size: {t.FONT_SIZE_BASE};
                padding: 12px;
                line-height: 1.5;
            }}

            /* ==================== CARD DESCRIPTION ==================== */
            QLabel#card_desc {{
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_BASE};
                padding: 4px 0px;
                background: transparent;
                qproperty-indent: 0;
            }}

            /* Combo inside a table cell must fit the padded row */
            QTableWidget QComboBox {{
                min-height: 18px;
                padding: 4px 10px;
            }}

            /* ==================== PREVIEW PANEL ==================== */
            QWidget#preview_info {{
                background-color: {c["preview_bg"]};
                border-bottom: 1px solid {c["preview_border"]};
            }}

            QLabel#preview_name {{
                font-weight: 600;
                font-size: {t.FONT_SIZE_MD};
                color: {c["text_primary"]};
            }}

            QLabel#preview_path {{
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_SM};
            }}

            QLabel#preview_meta {{
                color: {c["text_secondary"]};
                font-size: {t.FONT_SIZE_SM};
            }}

            QLabel#preview_header {{
                font-weight: 600;
                font-size: {t.FONT_SIZE_MD};
                padding: 12px;
                border-bottom: 1px solid {c["preview_border"]};
                color: {c["text_primary"]};
                background: transparent;
            }}

            QLabel#preview_placeholder {{
                color: {c["text_tertiary"]};
                font-size: {t.FONT_SIZE_MD};
                padding: 16px;
            }}

            QWidget#preview_content {{
                background-color: {c["preview_bg"]};
            }}

            /* ==================== CARD COMPONENTS ==================== */
            QWidget#folder_card {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["card_border"]};
                border-radius: {t.RADIUS_XL};
            }}

            QWidget#filter_card {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["card_border"]};
                border-top: none;
                border-top-left-radius: 0;
                border-top-right-radius: 0;
                border-bottom-left-radius: {t.RADIUS_MD};
                border-bottom-right-radius: {t.RADIUS_MD};
            }}

            QWidget#result_card {{
                background-color: {c["card_bg"]};
                border: 1px solid {c["card_border"]};
                border-radius: {t.RADIUS_XL};
            }}

            QWidget#result_card QTreeWidget {{
                border: none;
            }}

            QWidget#preview_card {{
                background-color: {c["preview_bg"]};
                border: 1px solid {c["preview_border"]};
                border-radius: {t.RADIUS_XL};
            }}

            /* ==================== FLOATING ACTION BAR ==================== */
            QWidget#action_bar {{
                background-color: {c["panel"]};
                border: 1px solid {c["border"]};
                border-radius: {t.RADIUS_LG};
                padding: 0px;
            }}

            QWidget#action_bar QPushButton, QWidget#action_bar QToolButton {{
                min-height: 24px;
                font-weight: 600;
            }}

            /* ==================== COMPACT HEADER ==================== */
            QLabel#section_header {{
                font-weight: 600;
                font-size: {t.FONT_SIZE_BASE};
                color: {c["text_secondary"]};
                padding: 8px 0px;
                background: transparent;
            }}

            QLabel#card_title {{
                font-weight: 700;
                font-size: {t.FONT_SIZE_LG};
                color: {c["text_primary"]};
                background: transparent;
            }}

            QLabel#page_title {{
                font-weight: 700;
                font-size: {t.FONT_SIZE_XL};
                color: {c["text_primary"]};
                background: transparent;
                padding: 8px 0;
            }}

            QLabel#filter_label {{
                font-weight: 600;
                font-size: {t.FONT_SIZE_SM};
                color: {c["text_primary"]};
                background: transparent;
                border: none;
            }}

            /* ==================== ENHANCED TREE CHECKBOX ==================== */
            QTreeWidget::indicator {{
                width: 20px;
                height: 20px;
                border: 2px solid {c["input_border"]};
                border-radius: {t.RADIUS_SM};
                background: {c["input_bg"]};
            }}

            QTreeWidget::indicator:hover {{
                border-color: {c["primary"]};
            }}

            QTreeWidget::indicator:checked {{
                background-color: {c["danger_fill"]};
                border-color: {c["danger_fill"]};
                image: url("{ic_check}");
            }}

            /* ==================== STACKED WIDGET PAGES ==================== */
            QStackedWidget {{
                background: transparent;
            }}
        """


def get_palette(mode: str = "light") -> dict[str, str]:
    return dict(_LegacyThemeStyle.get_palette(mode))


def _compact_density_overrides() -> str:
    """Compact-density QSS appended after the base sheet.

    Qt resolves equal-specificity conflicts in favor of the later rule,
    so these selectors intentionally mirror the base ones.
    """
    return """
            /* ==================== DENSITY: COMPACT ==================== */
            QTreeWidget::item {
                min-height: 26px;
                padding: 5px 6px;
            }
            QTableWidget::item {
                padding: 5px 8px;
            }
            QListWidget::item {
                padding: 6px 10px;
            }
            QPushButton {
                min-height: 16px;
                padding: 6px 14px;
            }
            QPushButton:focus {
                padding: 5px 13px;
            }
            QPushButton#btn_primary, QPushButton#btn_danger {
                padding: 5px 16px;
            }
            QPushButton#btn_secondary, QToolButton#btn_secondary {
                padding: 5px 13px;
            }
            QWidget#action_bar QPushButton, QWidget#action_bar QToolButton {
                min-height: 20px;
            }
            QGroupBox {
                margin-top: 16px;
                padding: 14px 12px 12px 12px;
            }
            QMenu::item {
                padding: 7px 28px 7px 14px;
            }
            QComboBox QAbstractItemView::item {
                min-height: 24px;
                padding: 5px 10px;
            }
            QLabel#section_header {
                padding: 5px 0px;
            }
            QLabel#page_title {
                padding: 5px 0;
            }
        """


def build_stylesheet(mode: str = "light", density: str = "comfortable") -> str:
    from src.ui.design_system.fluent import build_fluent_fragment

    base = _LegacyThemeStyle.get_stylesheet(mode) + build_fluent_fragment(mode)
    if density == "compact":
        return base + _compact_density_overrides()
    return base
