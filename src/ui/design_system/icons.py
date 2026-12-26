"""One SVG line-icon family for the sidebar, buttons and stylesheet.

Files live in ``src/ui/assets/icons`` (bundled through the ``datas`` entry of
``PyDuplicateFinder.spec``). Icons drawn by widgets use ``currentColor`` and are
tinted here; stylesheet images cannot be tinted, so those ship per theme.
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap

logger = logging.getLogger(__name__)

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"


def asset_url(name: str) -> str:
    """Forward-slash path usable inside a QSS ``url("...")``."""
    return (ICON_DIR / f"{name}.svg").as_posix()


def icon_pixmap(name: str, color: str, size: int = 20, dpr: float = 1.0) -> QPixmap:
    """Render ``name`` tinted with ``color``; transparent if it cannot load."""
    ratio = max(1.0, float(dpr or 1.0))
    pixmap = QPixmap(round(size * ratio), round(size * ratio))
    pixmap.fill(Qt.GlobalColor.transparent)
    try:
        from PySide6.QtSvg import QSvgRenderer

        source = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
        renderer = QSvgRenderer(
            QByteArray(source.replace("currentColor", color).encode("utf-8"))
        )
        painter = QPainter(pixmap)
        renderer.render(painter, QRectF(0, 0, pixmap.width(), pixmap.height()))
        painter.end()
    except (ImportError, OSError):
        logger.warning("Icon unavailable: %s", name, exc_info=True)
    pixmap.setDevicePixelRatio(ratio)
    return pixmap


def themed_icon(name: str, color: str, size: int = 20) -> QIcon:
    """Icon with 1x and 2x pixmaps so it stays sharp on scaled displays."""
    icon = QIcon()
    icon.addPixmap(icon_pixmap(name, color, size, 1.0))
    icon.addPixmap(icon_pixmap(name, color, size, 2.0))
    return icon


__all__ = ["ICON_DIR", "asset_url", "icon_pixmap", "themed_icon"]
