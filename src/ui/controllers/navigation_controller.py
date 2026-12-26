from __future__ import annotations

import logging
from typing import Any, cast

from src.ui.main_window_parts.typing_contract import NavigationHost

logger = logging.getLogger(__name__)


class NavigationController:
    PAGE_INDICES = {
        "scan": 0,
        "results": 1,
        "tools": 2,
        "insights": 3,
        "settings": 4,
    }

    PAGE_LABEL_KEYS = {
        "scan": "nav_scan",
        "results": "nav_results",
        "tools": "nav_tools",
        "insights": "nav_insights",
        "settings": "nav_settings",
    }

    def on_page_changed(self, host: Any, page_name: str) -> None:
        h = cast(NavigationHost, host)
        try:
            if page_name not in self.PAGE_INDICES:
                return

            h.page_stack.setCurrentIndex(self.PAGE_INDICES[page_name])
            if page_name == "tools":
                try:
                    h.refresh_quarantine_list()
                    h.refresh_operations_list()
                    h.refresh_exemption_list()
                except Exception:
                    pass
            elif page_name == "insights":
                try:
                    h.refresh_insights_page()
                except Exception:
                    pass

            # The sidebar and page title already say where we are; the status
            # line keeps the last scan/operation message.
        except Exception:
            logger.exception("Navigation error: %s", page_name)

    def navigate_to(self, host: Any, page_name: str) -> None:
        h = cast(NavigationHost, host)
        if hasattr(h, "sidebar"):
            h.sidebar.set_page(page_name)
        self.on_page_changed(h, page_name)
