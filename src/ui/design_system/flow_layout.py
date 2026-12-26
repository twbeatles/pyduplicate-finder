"""Wrapping layout so option rows never overflow the page horizontally.

``FlowLayout()`` places items at their natural width and wraps like text.
``FlowLayout(columns=N)`` aligns items on a grid of up to ``N`` equal columns
and drops columns when the widest item no longer fits.
"""

from __future__ import annotations

from PySide6.QtCore import QMargins, QPoint, QRect, QSize, Qt
from PySide6.QtWidgets import QLabel, QLayout, QLayoutItem, QWidget

from src.ui.design_system.tokens import SPACING_LG, SPACING_MD


class FlowLayout(QLayout):
    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        h_spacing: int = SPACING_LG,
        v_spacing: int = SPACING_MD,
        columns: int = 0,
    ) -> None:
        super().__init__(parent)
        self._items: list[QLayoutItem] = []
        self._h = h_spacing
        self._v = v_spacing
        self._columns = columns
        self.setContentsMargins(QMargins(0, 0, 0, 0))

    # -- QLayout contract -----------------------------------------------

    def addItem(self, item: QLayoutItem) -> None:  # noqa: N802
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int) -> QLayoutItem | None:  # noqa: N802
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int) -> QLayoutItem | None:  # noqa: N802
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self) -> Qt.Orientation:  # noqa: N802
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self._arrange(QRect(0, 0, width, 0), apply=False)

    def setGeometry(self, rect: QRect) -> None:  # noqa: N802
        super().setGeometry(rect)
        self._arrange(rect, apply=True)

    def sizeHint(self) -> QSize:  # noqa: N802
        items = self._visible()
        width = sum(i.sizeHint().width() for i in items)
        width += self._h * max(0, len(items) - 1)
        height = max((i.sizeHint().height() for i in items), default=0)
        return self._with_margins(QSize(width, height))

    def minimumSize(self) -> QSize:  # noqa: N802
        size = QSize()
        for item in self._visible():
            size = size.expandedTo(item.minimumSize())
        return self._with_margins(size)

    # -- arrangement -----------------------------------------------------

    def _visible(self) -> list[QLayoutItem]:
        return [i for i in self._items if not i.isEmpty()]

    def _with_margins(self, size: QSize) -> QSize:
        m = self.contentsMargins()
        return size + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _arrange(self, rect: QRect, *, apply: bool) -> int:
        m = self.contentsMargins()
        area = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        items = self._visible()
        cell = 0
        if self._columns and items:
            widest = max(i.sizeHint().width() for i in items)
            fit = (area.width() + self._h) // (widest + self._h)
            cols = max(1, min(self._columns, fit))
            cell = (area.width() - self._h * (cols - 1)) // cols

        rows: list[list[tuple[QLayoutItem, int]]] = []
        x = 0
        for item in items:
            width = cell or min(item.sizeHint().width(), max(1, area.width()))
            if not rows or x + width > area.width():
                rows.append([])
                x = 0
            rows[-1].append((item, width))
            x += width + self._h

        y = area.y()
        for row in rows:
            height = max(self._item_height(i, w) for i, w in row)
            x = area.x()
            for item, width in row:
                if apply:
                    h = self._item_height(item, width)
                    top = y + (height - h) // 2
                    item.setGeometry(QRect(QPoint(x, top), QSize(width, h)))
                x += width + self._h
            y += height + self._v
        if rows:
            y -= self._v
        return y - rect.y() + m.bottom()

    @staticmethod
    def _item_height(item: QLayoutItem, width: int) -> int:
        if item.hasHeightForWidth():
            return item.heightForWidth(width)
        return item.sizeHint().height()


def field_group(*widgets: QWidget) -> QWidget:
    """Keep a label and its input together when the surrounding flow wraps.

    The pair itself uses a small inner flow, so a narrow page stacks the
    label above its input instead of forcing a horizontal scrollbar.
    """
    group = QWidget()
    row = FlowLayout(group, h_spacing=SPACING_MD)
    for widget in widgets:
        if isinstance(widget, QLabel):
            # A single-line label reports its full text width as a minimum;
            # wrapping lets it shrink instead of pushing the card wider.
            widget.setWordWrap(True)
        row.addWidget(widget)
    return group


__all__ = ["FlowLayout", "field_group"]
