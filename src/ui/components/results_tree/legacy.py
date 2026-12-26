from __future__ import annotations

import os
import time
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QStyledItemDelegate,
    QTreeWidget,
    QTreeWidgetItem,
    QTreeWidgetItemIterator,
)

from src.core.result_groups import (
    GROUP_TYPE_FOLDER_DUP,
    GROUP_TYPE_NAME_ONLY,
    GROUP_TYPE_SIMILAR_DOCUMENT,
    GROUP_TYPE_SIMILAR_IMAGE,
    classify_result_group,
)
from src.ui.display_labels import display_code
from src.ui.theme import ModernTheme
from src.utils.i18n import strings

_ROLE_BASE = int(Qt.ItemDataRole.UserRole)
_ROLE_PATH = _ROLE_BASE
_ROLE_GROUP_KEY = _ROLE_BASE + 1
_ROLE_EXISTS = _ROLE_BASE + 2
_ROLE_GROUP_BASE_LABEL = _ROLE_BASE + 3
_ROLE_LOWER_PATH = _ROLE_BASE + 4
_ROLE_MTIME = _ROLE_BASE + 5
_ROLE_GROUP_ID = _ROLE_BASE + 6
_ROLE_DELTA = _ROLE_BASE + 7
_ROLE_GROUP_DETAILS = _ROLE_BASE + 8

# Kept on column=1 with Qt.ItemDataRole.UserRole for backward compatibility with main_window.
_ROLE_SIZE_BYTES = _ROLE_BASE


class _GroupElideDelegate(QStyledItemDelegate):
    """Cut group rows at the end (name and count first), paths in the middle."""

    def initStyleOption(self, option, index):  # noqa: N802
        super().initStyleOption(option, index)
        if not index.parent().isValid():
            option.textElideMode = Qt.TextElideMode.ElideRight


class ResultsTreeWidget(QTreeWidget):
    files_checked = Signal(list)  # backward-compatible full list
    files_checked_delta = Signal(list, list, int)  # added, removed, selected_count

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setHeaderLabels(
            [
                strings.tr("col_path"),
                strings.tr("col_size"),
                strings.tr("col_mtime"),
                strings.tr("col_ext"),
            ]
        )

        self.setColumnWidth(0, 500)
        self.setColumnWidth(1, 100)
        self.setColumnWidth(2, 140)
        self.setColumnWidth(3, 80)

        header = self.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)

        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.setAlternatingRowColors(True)
        self.setIndentation(24)
        self.setAnimated(True)
        self.setUniformRowHeights(True)
        self.setTextElideMode(Qt.TextElideMode.ElideMiddle)
        self.setItemDelegateForColumn(0, _GroupElideDelegate(self))

        self._populate_timer = QTimer(self)
        self._populate_timer.timeout.connect(self._process_batch)

        self._result_iterator = None
        self._rendered_count = 0
        self._total_results = 0
        self._selected_paths: set[str] = set()
        self._checked_paths: set[str] = set()
        self._suppress_item_changed = False
        self._file_meta_map: dict[str, tuple[int, float]] = {}
        self._existence_map: dict[str, bool] = {}
        self._group_states: dict[int, dict] = {}
        self._next_group_id = 1

        self._populate_target_ms = 8.0
        self._last_filter_query: str | None = None
        self._last_filter_counts = (0, 0)

        self.current_theme_mode = "light"

        self.itemChanged.connect(self._on_item_changed)

    def set_theme_mode(self, mode: str) -> None:
        self.current_theme_mode = mode
        colors = ModernTheme.get_palette(mode)
        bg_color = QColor(colors["group_bg"])
        fg_color = QColor(colors["group_fg"])
        root = self.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            if item is None:
                continue
            for col in range(4):
                item.setBackground(col, QBrush(bg_color))
                item.setForeground(col, QBrush(fg_color))
            for j in range(item.childCount()):
                child = item.child(j)
                if child is not None and not child.data(0, _ROLE_EXISTS):
                    for col in range(4):
                        child.setForeground(
                            col, QBrush(QColor(colors["text_tertiary"]))
                        )

    def populate(
        self,
        results,
        selected_paths=None,
        file_meta=None,
        existence_map=None,
        baseline_delta_map=None,
    ):
        self._populate_timer.stop()
        self.clear()
        if not results:
            self._checked_paths = set()
            self._selected_paths = set()
            self._group_states = {}
            self._last_filter_query = None
            self._last_filter_counts = (0, 0)
            return

        self._selected_paths = set(selected_paths or [])
        self._checked_paths = set(self._selected_paths)
        self._file_meta_map = dict(file_meta or {})
        self._existence_map = dict(existence_map or {})
        self._baseline_delta_map = {
            str(path): str(delta or "")
            for path, delta in dict(baseline_delta_map or {}).items()
            if str(delta or "") in {"new", "changed", "revalidated"}
        }
        self._group_states = {}
        self._next_group_id = 1
        self._last_filter_query = None
        self._last_filter_counts = (0, 0)

        self._suppress_item_changed = True
        self._result_iterator = iter(results.items())
        self._rendered_count = 0
        self._total_results = len(results)

        self._populate_timer.start(0)

    def _format_reclaim(self, bytes_total: int) -> str:
        return self._format_size(int(bytes_total or 0))

    def _update_group_summary(self, group_item: QTreeWidgetItem) -> None:
        if not group_item:
            return

        gid = int(group_item.data(0, _ROLE_GROUP_ID) or 0)
        state = self._group_states.get(gid)
        if not state:
            return

        total = int(state.get("total") or 0)
        if total <= 0:
            return

        checked = int(state.get("checked") or 0)
        reclaim = int(state.get("reclaim") or 0)
        missing = int(state.get("missing") or 0)
        unchecked_paths = set(state.get("unchecked_paths") or set())
        unchecked = max(0, total - checked)

        keep_name = ""
        if unchecked == 1 and checked > 0 and unchecked_paths:
            try:
                keep_name = os.path.basename(next(iter(unchecked_paths)))
            except Exception:
                keep_name = ""

        base = group_item.data(0, _ROLE_GROUP_BASE_LABEL) or group_item.text(0)
        base = str(base)

        suffix_parts = []
        if checked > 0 and reclaim > 0:
            suffix_parts.append(
                strings.tr("label_reclaim").format(size=self._format_reclaim(reclaim))
            )
        if missing > 0:
            suffix_parts.append(strings.tr("badge_missing_count").format(count=missing))
        if keep_name:
            suffix_parts.append(strings.tr("label_keep").format(name=keep_name))

        text = " · ".join([base, *suffix_parts])
        group_item.setText(0, text)
        details = str(group_item.data(0, _ROLE_GROUP_DETAILS) or "")
        group_item.setToolTip(0, f"{text}\n{details}" if details else text)

    def _process_batch(self):
        if self._result_iterator is None:
            self._populate_timer.stop()
            self._suppress_item_changed = False
            return

        count = 0
        start = time.perf_counter()
        budget = max(1.0, float(self._populate_target_ms)) / 1000.0
        max_batch = 300

        try:
            while count < max_batch:
                key, paths = next(self._result_iterator)
                self._add_group_item(key, list(paths or []))
                count += 1
                self._rendered_count += 1
                if count >= 16 and (time.perf_counter() - start) >= budget:
                    break
        except StopIteration:
            self._populate_timer.stop()
            self._suppress_item_changed = False
            root = self.invisibleRootItem()
            for i in range(root.childCount()):
                _summary_item = root.child(i)
                if _summary_item is not None:
                    self._update_group_summary(_summary_item)

    def _add_group_item(self, key, paths):
        group_info = classify_result_group(key)
        is_name_only = group_info.group_type == GROUP_TYPE_NAME_ONLY
        is_similar = group_info.group_type in (
            GROUP_TYPE_SIMILAR_IMAGE,
            GROUP_TYPE_SIMILAR_DOCUMENT,
        )
        is_folder_dup = group_info.group_type == GROUP_TYPE_FOLDER_DUP
        is_byte_compare = group_info.has_byte_compare
        hash_str = group_info.label
        if group_info.group_type == GROUP_TYPE_SIMILAR_IMAGE:
            group_id = hash_str.split("_", 1)[1] if "_" in hash_str else hash_str
            hash_str = strings.tr("label_similar_group").format(id=group_id)
        elif group_info.group_type == GROUP_TYPE_SIMILAR_DOCUMENT:
            group_id = hash_str.rsplit("_", 1)[-1] if "_" in hash_str else hash_str
            hash_str = strings.tr("label_similar_document_group").format(id=group_id)

        size_from_key = group_info.size_from_key

        sizes = []
        if (
            size_from_key is not None
            and not is_name_only
            and not is_similar
            and not is_folder_dup
        ):
            sizes = [int(size_from_key)] * len(paths)
            size_str = self._format_size(int(size_from_key))
        else:
            for p in paths:
                meta = self._file_meta_map.get(p)
                if meta and len(meta) >= 1:
                    try:
                        sizes.append(int(meta[0]))
                    except Exception:
                        sizes.append(None)
                else:
                    sizes.append(None)

            valid_sizes = [s for s in sizes if s is not None]
            size_str = "N/A"
            if valid_sizes:
                first_size = valid_sizes[0]
                if all(s == first_size for s in valid_sizes):
                    size_str = self._format_size(first_size)
                else:
                    size_str = strings.tr("term_size_varies")

        group_item = QTreeWidgetItem(self)
        gid = int(self._next_group_id)
        self._next_group_id += 1
        group_item.setData(0, _ROLE_GROUP_ID, gid)
        group_item.setData(0, _ROLE_GROUP_KEY, key)

        if is_folder_dup:
            label_group = strings.tr("term_folder_group")
        else:
            label_group = (
                strings.tr("term_name_group")
                if is_name_only
                else strings.tr("term_duplicate_group")
            )
        badges = []
        if is_name_only:
            badges.append(strings.tr("badge_name_only"))
        if is_similar:
            badges.append(
                strings.tr("badge_similar_document")
                if group_info.group_type == GROUP_TYPE_SIMILAR_DOCUMENT
                else strings.tr("badge_similar")
            )
        if is_folder_dup:
            badges.append(strings.tr("badge_folder_dup"))
        if is_byte_compare:
            badges.append(strings.tr("badge_byte_compare"))
        if group_info.risk_level == "high":
            badges.append(strings.tr("badge_risk_high"))
        elif group_info.risk_level == "medium":
            badges.append(strings.tr("badge_risk_medium"))
        else:
            badges.append(strings.tr("badge_risk_low"))
        # Risk decides what to do with a group, so it comes before the type.
        badges.insert(0, badges.pop())

        # Lead with something recognisable: the shared file name, or the
        # similarity-group number. Type and hash stay in the tooltip.
        if is_similar:
            title = hash_str
        else:
            title = os.path.basename(str(paths[0])) if paths else label_group
            title = title or label_group
        group_item.setData(0, _ROLE_GROUP_DETAILS, f"{label_group}: {hash_str}")
        if is_folder_dup:
            bytes_total = 0
            folder_file_count = 0
            if isinstance(key, (tuple, list)):
                if len(key) > 2 and isinstance(key[2], int):
                    bytes_total = int(key[2] or 0)
                if len(key) > 3 and isinstance(key[3], int):
                    folder_file_count = int(key[3] or 0)
            if bytes_total > 0:
                size_str = self._format_size(bytes_total)
            count_text = strings.tr("label_group_folders").format(count=len(paths))
            if folder_file_count > 0:
                files_text = strings.tr("label_group_files").format(
                    count=folder_file_count
                )
                count_text = f"{count_text} ({files_text})"
        else:
            count_text = strings.tr("label_group_files").format(count=len(paths))
        group_item.setText(0, " · ".join([title, count_text, *badges]))
        group_item.setText(1, size_str)
        group_item.setData(0, _ROLE_GROUP_BASE_LABEL, group_item.text(0))

        colors = ModernTheme.get_palette(self.current_theme_mode)
        bg_brush = QBrush(QColor(colors["group_bg"]))
        fg_brush = QBrush(QColor(colors["group_fg"]))

        font = group_item.font(0)
        font.setBold(True)
        font.setPointSize(font.pointSize() + 1)

        for i in range(4):
            group_item.setBackground(i, bg_brush)
            group_item.setForeground(i, fg_brush)
            group_item.setFont(i, font)
        group_item.setExpanded(True)

        state = {
            "total": len(paths),
            "checked": 0,
            "reclaim": 0,
            "missing": 0,
            "unchecked_paths": set(),
        }

        for idx, p in enumerate(paths):
            child = QTreeWidgetItem(group_item)

            if p in self._existence_map:
                exists = bool(self._existence_map.get(p))
            elif p in self._file_meta_map:
                exists = True
            else:
                exists = True

            missing_badge = f" [{strings.tr('badge_missing')}]" if not exists else ""
            delta = str(self._baseline_delta_map.get(str(p)) or "")
            delta_badge = f" [{display_code(delta)}]" if delta else ""
            child.setText(0, f"{p}{missing_badge}{delta_badge}")
            child.setToolTip(0, p)

            file_size = sizes[idx] if idx < len(sizes) else None
            child.setText(
                1, self._format_size(file_size) if file_size is not None else "N/A"
            )
            child.setData(1, _ROLE_SIZE_BYTES, int(file_size or 0))
            child.setText(3, os.path.splitext(p)[1].upper())

            mtime = None
            meta = self._file_meta_map.get(p)
            if meta and len(meta) >= 2:
                mtime = meta[1]
            if mtime is not None:
                try:
                    dt = datetime.fromtimestamp(float(mtime)).strftime("%Y-%m-%d %H:%M")
                    child.setText(2, dt)
                except Exception:
                    child.setText(2, "N/A")
            else:
                child.setText(2, "N/A")
            mtime_value = float(mtime or 0.0) if mtime is not None else 0.0
            child.setData(2, _ROLE_MTIME, mtime_value)
            child.setData(2, Qt.ItemDataRole.UserRole, mtime_value)

            if not exists:
                state["missing"] += 1
                for col in range(4):
                    child.setForeground(col, QBrush(QColor(colors["text_tertiary"])))

            child.setFlags(child.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            child.setData(0, _ROLE_PATH, p)
            child.setData(0, _ROLE_LOWER_PATH, str(p or "").lower())
            child.setData(0, _ROLE_EXISTS, 1 if exists else 0)
            child.setData(0, _ROLE_DELTA, delta)

            if p in self._selected_paths:
                child.setCheckState(0, Qt.CheckState.Checked)
                self._checked_paths.add(str(p))
                state["checked"] += 1
                state["reclaim"] += int(file_size or 0)
            else:
                child.setCheckState(0, Qt.CheckState.Unchecked)
                self._checked_paths.discard(str(p))
                state["unchecked_paths"].add(str(p))

        self._group_states[gid] = state
        self._update_group_summary(group_item)

    def begin_bulk_check_update(self):
        self._suppress_item_changed = True

    def end_bulk_check_update(self):
        self._suppress_item_changed = False
        old_checked = set(self._checked_paths)

        checked = set()
        iterator = QTreeWidgetItemIterator(
            self, QTreeWidgetItemIterator.IteratorFlag.Checked
        )
        while iterator.value():
            item = iterator.value()
            path = item.data(0, _ROLE_PATH)
            if path:
                checked.add(str(path))
            iterator += 1
        self._checked_paths = checked

        self._rebuild_group_states()

        added = sorted(checked - old_checked)
        removed = sorted(old_checked - checked)
        if added or removed:
            self.files_checked_delta.emit(added, removed, len(self._checked_paths))

        self.files_checked.emit(list(self._checked_paths))

    def get_group_paths(self, group_item) -> list[str]:
        paths: list[str] = []
        try:
            for i in range(group_item.childCount()):
                child = group_item.child(i)
                p = child.data(0, _ROLE_PATH)
                if p:
                    paths.append(str(p))
        except Exception:
            pass
        return paths

    def set_group_checked(self, group_item, checked: bool):
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        self.begin_bulk_check_update()
        try:
            for i in range(group_item.childCount()):
                child = group_item.child(i)
                child.setCheckState(0, state)
        finally:
            self.end_bulk_check_update()
        self._update_group_summary(group_item)

    def _format_size(self, size):
        if size is None:
            return "N/A"
        size = float(size)
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def resizeEvent(self, event):
        """Give the path column room by dropping secondary columns."""
        super().resizeEvent(event)
        width = self.viewport().width()
        self.setColumnHidden(3, width < 620)
        self.setColumnHidden(2, width < 480)

    def group_label(self, group_item) -> str:
        """Group title without the selection summary."""
        return str(group_item.data(0, _ROLE_GROUP_BASE_LABEL) or group_item.text(0))

    def _on_item_changed(self, item, column):
        if self._suppress_item_changed:
            return
        if column != 0:
            return

        added: list[str] = []
        removed: list[str] = []

        path = item.data(0, _ROLE_PATH)
        if path:
            path = str(path)
            now_checked = item.checkState(0) == Qt.CheckState.Checked
            was_checked = path in self._checked_paths
            if now_checked:
                self._checked_paths.add(path)
                if not was_checked:
                    added.append(path)
            else:
                self._checked_paths.discard(path)
                if was_checked:
                    removed.append(path)

        parent = item.parent()
        if parent is not None and (added or removed):
            self._update_group_state_on_item_toggle(parent, item)
            self._update_group_summary(parent)

        if added or removed:
            self.files_checked_delta.emit(added, removed, len(self._checked_paths))
        self.files_checked.emit(list(self._checked_paths))

    def get_checked_files(self):
        return list(self._checked_paths)

    def apply_filter(self, text: str, delta_filter: str = "") -> tuple[int, int]:
        query = str(text or "").strip().lower()
        normalized_delta = str(delta_filter or "").strip().lower()
        query_key = f"{query}|{normalized_delta}"
        if query_key == self._last_filter_query:
            return self._last_filter_counts

        root = self.invisibleRootItem()
        total_files = 0
        visible_files = 0
        for i in range(root.childCount()):
            group = root.child(i)
            if group is None:
                continue
            group_visible = False
            for j in range(group.childCount()):
                item = group.child(j)
                if item is None:
                    continue
                total_files += 1
                lower_path = str(item.data(0, _ROLE_LOWER_PATH) or "")
                delta = str(item.data(0, _ROLE_DELTA) or "").lower()
                matched = ((not query) or (query in lower_path)) and (
                    (not normalized_delta) or (delta == normalized_delta)
                )
                item.setHidden(not matched)
                if matched:
                    group_visible = True
                    visible_files += 1
            group.setHidden(not group_visible)

        self._last_filter_query = query_key
        self._last_filter_counts = (visible_files, total_files)
        return visible_files, total_files

    def _rebuild_group_states(self) -> None:
        states = {}
        root = self.invisibleRootItem()
        for i in range(root.childCount()):
            group = root.child(i)
            if group is None:
                continue
            gid = int(group.data(0, _ROLE_GROUP_ID) or 0)
            if gid <= 0:
                continue

            total = int(group.childCount() or 0)
            st = {
                "total": total,
                "checked": 0,
                "reclaim": 0,
                "missing": 0,
                "unchecked_paths": set(),
            }

            for j in range(total):
                child = group.child(j)
                if child is None:
                    continue
                path = str(child.data(0, _ROLE_PATH) or "")
                exists = bool(child.data(0, _ROLE_EXISTS))
                if not exists:
                    st["missing"] += 1
                if child.checkState(0) == Qt.CheckState.Checked:
                    st["checked"] += 1
                    st["reclaim"] += int(child.data(1, _ROLE_SIZE_BYTES) or 0)
                elif path:
                    st["unchecked_paths"].add(path)

            states[gid] = st

        # Summaries read ``_group_states``: publish the new counts first.
        self._group_states = states
        for i in range(root.childCount()):
            group = root.child(i)
            if group is not None:
                self._update_group_summary(group)

    def _update_group_state_on_item_toggle(
        self, group_item: QTreeWidgetItem, item: QTreeWidgetItem
    ) -> None:
        gid = int(group_item.data(0, _ROLE_GROUP_ID) or 0)
        if gid <= 0:
            return
        state = self._group_states.get(gid)
        if not state:
            return

        path = str(item.data(0, _ROLE_PATH) or "")
        if not path:
            return

        size = int(item.data(1, _ROLE_SIZE_BYTES) or 0)
        if item.checkState(0) == Qt.CheckState.Checked:
            state["unchecked_paths"].discard(path)
            state["checked"] = min(
                int(state.get("total") or 0), int(state.get("checked") or 0) + 1
            )
            state["reclaim"] = int(state.get("reclaim") or 0) + size
        else:
            state["unchecked_paths"].add(path)
            state["checked"] = max(0, int(state.get("checked") or 0) - 1)
            state["reclaim"] = max(0, int(state.get("reclaim") or 0) - size)
