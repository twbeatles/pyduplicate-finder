"""
Sidebar Navigation Component (Fluent NavigationView styling, pure PySide6).

Notes:
- Sidebar styling is theme-aware (light/dark) and uses ModernTheme tokens.
- Uses QPropertyAnimation for smooth expand/collapse transitions.
- Active page indicated by a light pill + selected surface fill + bold label.
- Icons come from the shared SVG family (``design_system.icons``).
- Hover/pressed fills come from the shared Fluent surface tokens
  (``src.ui.design_system.fluent``) for a reveal-like NavigationView feel.
"""

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QPropertyAnimation,
    QSize,
    Qt,
    Signal,
)
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)

from src.ui.design_system import fluent
from src.ui.design_system.icons import icon_pixmap, themed_icon
from src.ui.theme import ModernTheme
from src.utils.i18n import strings


class SidebarButton(QPushButton):
    """Custom sidebar button with icon and label — styled explicitly"""

    _accent_pill = "#ffffff"
    _icon_color = "#ffffff"
    ICON_SIZE = 20

    def __init__(self, icon: str, label: str, name: str, parent=None):
        super().__init__(parent)
        self.icon_name = icon
        self.label_text = label
        self.setObjectName(name)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(label)
        self.setAccessibleName(label)

        # Fixed-width icon cell + left-aligned text label so every row shares
        # the same label start column.
        self._inner = QHBoxLayout(self)
        self._inner.setSpacing(8)
        self._icon_label = QLabel(self)
        self._icon_label.setFixedWidth(self.ICON_SIZE)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._text_label = QLabel(label, self)
        self._text_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._text_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )
        self._inner.addWidget(self._icon_label)
        self._inner.addWidget(self._text_label)

        self._expanded = True
        self.setProperty("sidebar_btn", True)
        self._update_display()

    def _update_display(self):
        """Update button display based on expanded state"""
        self._text_label.setText(self.label_text)
        if self._expanded:
            self._inner.setContentsMargins(12, 6, 8, 6)
            self._inner.setAlignment(self._icon_label, Qt.AlignmentFlag.AlignLeft)
            self._text_label.show()
            self.setMinimumHeight(42)
        else:
            self._inner.setContentsMargins(0, 6, 0, 6)
            self._text_label.hide()
            self._inner.setAlignment(self._icon_label, Qt.AlignmentFlag.AlignCenter)
            self.setMinimumSize(44, 44)
        self.setProperty("sidebar_btn", True)

    def set_expanded(self, expanded: bool):
        self._expanded = expanded
        self._update_display()

    def set_accent_pill(self, color: str):
        """Fluent selection indicator color for the current theme mode."""
        self._accent_pill = color
        self.update()

    def set_icon_color(self, color: str):
        """Tint the SVG icon for the current theme mode."""
        self._icon_color = color
        self._icon_label.setPixmap(
            icon_pixmap(
                self.icon_name,
                color,
                self.ICON_SIZE,
                max(2.0, self.devicePixelRatioF()),
            )
        )

    def paintEvent(self, event):
        """Paint the selection indicator pill on the left edge."""
        super().paintEvent(event)
        if self.isChecked():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(self._accent_pill))
            # draw a small rounded bar on the left edge
            bar_h = 20
            bar_w = 3
            y = (self.height() - bar_h) // 2
            painter.drawRoundedRect(2, y, bar_w, bar_h, 2, 2)
            painter.end()


class Sidebar(QFrame):
    """Collapsible sidebar navigation with smooth animation"""

    page_changed = Signal(str)

    EXPANDED_WIDTH = 128
    COLLAPSED_WIDTH = 56

    NAV_ITEMS = [
        ("scan", "nav_scan", "scan"),
        ("results", "nav_results", "results"),
        ("tools", "nav_tools", "tools"),
        ("insights", "nav_insights", "insights"),
    ]

    BOTTOM_ITEMS = [
        ("settings", "nav_settings", "settings"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self._expanded = True
        self.setFixedWidth(self.EXPANDED_WIDTH)
        self.current_page = "scan"
        self._icon_color = "#ffffff"

        # Animation for smooth expand/collapse
        self._anim = QPropertyAnimation(self, b"fixedWidth")
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self._setup_ui()
        self.apply_theme("light")

    # Property for QPropertyAnimation to animate width
    def _get_fixed_width(self) -> int:
        return self.width()

    def _set_fixed_width(self, w: int):
        self.setFixedWidth(w)

    fixedWidth = Property(int, _get_fixed_width, _set_fixed_width)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 16, 6, 16)
        layout.setSpacing(4)

        # Toggle button at top
        self.btn_toggle = QPushButton(self._get_toggle_text())
        self.btn_toggle.setObjectName("sidebar_toggle")
        self.btn_toggle.setMinimumHeight(32)
        self.btn_toggle.setIconSize(QSize(14, 14))
        self.btn_toggle.setAccessibleName(strings.tr("sidebar_toggle_tooltip"))
        self.btn_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle.setToolTip(strings.tr("sidebar_toggle_tooltip"))
        self.btn_toggle.clicked.connect(self.toggle_expand)
        layout.addWidget(self.btn_toggle, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addSpacing(12)

        # Button group
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.buttons = {}

        # Main nav items
        for icon, i18n_key, name in self.NAV_ITEMS:
            label = strings.tr(i18n_key)
            btn = SidebarButton(icon, label, f"nav_{name}", self)
            btn.clicked.connect(lambda checked, n=name: self._on_nav_clicked(n))
            self.button_group.addButton(btn)
            self.buttons[name] = btn
            layout.addWidget(btn)

        layout.addStretch()

        # Bottom items (settings)
        for icon, i18n_key, name in self.BOTTOM_ITEMS:
            label = strings.tr(i18n_key)
            btn = SidebarButton(icon, label, f"nav_{name}", self)
            btn.clicked.connect(lambda checked, n=name: self._on_nav_clicked(n))
            self.button_group.addButton(btn)
            self.buttons[name] = btn
            layout.addWidget(btn)

        # Default selection
        if "scan" in self.buttons:
            self.buttons["scan"].setChecked(True)

    def apply_theme(self, mode: str = "light"):
        """Fluent NavigationView styling for the sidebar and its buttons."""
        c = ModernTheme.get_palette(mode)
        surface = fluent.surface_for(mode)
        self._icon_color = c["sidebar_fg"]
        for btn in self.buttons.values():
            btn.set_accent_pill("#ffffff")
            btn.set_icon_color("#ffffff")
        self._sync_toggle()

        self.setStyleSheet(
            f"""
            QFrame#sidebar {{
                background-color: {c["sidebar_bg"]};
                border: none;
            }}

            QPushButton[sidebar_btn="true"] {{
                background: {surface["nav_rest"]};
                border: 2px solid transparent;
                border-radius: {ModernTheme.RADIUS_MD};
                min-height: 38px;
                padding: 0px;
            }}
            QPushButton[sidebar_btn="true"] QLabel {{
                background: transparent;
                border: none;
                color: {c["sidebar_fg"]};
                font-size: {ModernTheme.FONT_SIZE_MD};
            }}
            QPushButton[sidebar_btn="true"]:hover {{
                background: {surface["nav_hover"]};
            }}
            QPushButton[sidebar_btn="true"]:hover QLabel {{
                color: #ffffff;
            }}
            QPushButton[sidebar_btn="true"]:pressed {{
                background: {surface["nav_pressed"]};
            }}
            QPushButton[sidebar_btn="true"]:checked {{
                background: {surface["nav_selected"]};
            }}
            QPushButton[sidebar_btn="true"]:checked QLabel {{
                color: #ffffff;
                font-weight: 600;
            }}
            QPushButton[sidebar_btn="true"]:focus,
            QPushButton#sidebar_toggle:focus {{
                border: 2px solid #ffffff;
            }}

            QPushButton#sidebar_toggle {{
                background: transparent;
                border: 2px solid transparent;
                border-radius: {ModernTheme.RADIUS_SM};
                color: {c["sidebar_fg"]};
                min-height: 20px;
                padding: 2px 8px;
                font-size: {ModernTheme.FONT_SIZE_SM};
            }}
            QPushButton#sidebar_toggle:hover {{
                background: {surface["nav_hover"]};
                color: #ffffff;
            }}
            """
        )

    def _sync_toggle(self):
        """Label + chevron of the collapse button (icon only when collapsed)."""
        self.btn_toggle.setText(self._get_toggle_text())
        self.btn_toggle.setIcon(
            themed_icon(
                "chevron-left" if self._expanded else "chevron-right",
                self._icon_color,
                14,
            )
        )

    def toggle_expand(self):
        """Toggle expanded/collapsed state with animation"""
        self._expanded = not self._expanded

        target_width = self.EXPANDED_WIDTH if self._expanded else self.COLLAPSED_WIDTH
        self._anim.stop()
        self._anim.setStartValue(self.width())
        self._anim.setEndValue(target_width)
        self._anim.start()

        self._sync_toggle()

        for btn in self.buttons.values():
            btn.set_expanded(self._expanded)

    def _on_nav_clicked(self, name: str):
        if name != self.current_page:
            self.current_page = name
            self.page_changed.emit(name)

    def set_page(self, name: str):
        if name in self.buttons:
            self.buttons[name].setChecked(True)
            self.current_page = name

    def retranslate(self):
        self.btn_toggle.setToolTip(strings.tr("sidebar_toggle_tooltip"))
        self._sync_toggle()
        for _icon, i18n_key, name in self.NAV_ITEMS + self.BOTTOM_ITEMS:
            if name in self.buttons:
                label = strings.tr(i18n_key)
                btn = self.buttons[name]
                btn.label_text = label
                btn.setToolTip(label)
                btn.setAccessibleName(label)
                btn._update_display()

    def _get_toggle_text(self):
        return strings.tr("sidebar_collapse") if self._expanded else ""
