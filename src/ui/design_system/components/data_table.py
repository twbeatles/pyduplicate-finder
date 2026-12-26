"""Shared table behaviour: no row-number column, hint text while empty."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QLabel, QTableWidget

from src.utils.i18n import strings


class EmptyTableHint(QLabel):
    """Centered message over a table viewport, visible only without rows."""

    def __init__(self, table: QTableWidget, text_key: str) -> None:
        super().__init__(table.viewport())
        self._table = table
        self._text_key = text_key
        self.setObjectName("empty_state")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        table.viewport().installEventFilter(self)
        model = table.model()
        for signal in (model.rowsInserted, model.rowsRemoved, model.modelReset):
            signal.connect(self.sync)
        self.retranslate()
        self.sync()

    def retranslate(self) -> None:
        self.setText(strings.tr(self._text_key))

    def sync(self, *_args: object) -> None:
        self.setGeometry(self._table.viewport().rect())
        self.setVisible(self._table.rowCount() == 0)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        if event.type() == QEvent.Type.Resize:
            self.sync()
        return super().eventFilter(watched, event)


def prepare_table(table: QTableWidget, empty_key: str = "") -> QTableWidget:
    """Apply the shared look; ``empty_key`` is the i18n key of the hint."""
    table.verticalHeader().setVisible(False)
    table.horizontalHeader().setDefaultAlignment(
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
    )
    table.setShowGrid(False)
    table.setWordWrap(False)
    # Tab moves to the next control; arrow keys move between rows.
    table.setTabKeyNavigation(False)
    if empty_key:
        EmptyTableHint(table, empty_key)
    return table


__all__ = ["EmptyTableHint", "prepare_table"]
