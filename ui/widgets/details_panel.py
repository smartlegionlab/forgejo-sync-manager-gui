# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from datetime import datetime
from pathlib import Path
from typing import Optional

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QVBoxLayout, QWidget
)

from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button

UNKNOWN = "N/A"


def format_size(size_kb) -> str:
    try:
        value = float(size_kb)
    except (TypeError, ValueError):
        return UNKNOWN
    if value <= 0:
        return "0 B"
    units = ["KB", "MB", "GB", "TB"]
    unit = units[0]
    value = value
    index = 0
    while value >= 1024 and index < len(units) - 1:
        value /= 1024
        index += 1
    unit = units[index]
    if unit == "KB" and value < 128:
        return f"{value:.0f} {unit}"
    return f"{value:.2f} {unit}"


def format_date(value) -> str:
    if not value:
        return UNKNOWN
    text = str(value).replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return str(value)
    return parsed.strftime("%Y-%m-%d %H:%M")


class DetailsPanel(QFrame):
    open_folder_requested = pyqtSignal(str)
    open_browser_requested = pyqtSignal(str)
    sync_requested = pyqtSignal(dict)
    delete_requested = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumWidth(260)
        self.repository = None
        self.repos_root: Optional[Path] = None
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        title = QLabel("REPOSITORY DETAILS")
        title.setObjectName("panelTitle")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_placeholder())
        self.stack.addWidget(self._build_body())
        layout.addWidget(self.stack, 1)

        layout.addWidget(self._build_actions())

    def _build_placeholder(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel("Select a repository in the list to inspect its details.")
        label.setObjectName("hintLabel")
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        layout.addWidget(label)
        layout.addStretch()
        return widget

    def _build_body(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        self.name_label = QLabel(UNKNOWN)
        self.name_label.setObjectName("titleLabel")
        self.name_label.setWordWrap(True)
        body_layout.addWidget(self.name_label)

        badges = QHBoxLayout()
        badges.setContentsMargins(0, 0, 0, 0)
        badges.setSpacing(6)
        self.type_badge = self._make_badge()
        self.state_badge = self._make_badge()
        self.fork_badge = self._make_badge()
        badges.addWidget(self.type_badge)
        badges.addWidget(self.state_badge)
        badges.addWidget(self.fork_badge)
        badges.addStretch()
        body_layout.addLayout(badges)

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedHeight(1)
        body_layout.addWidget(separator)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)

        self.value_labels = {}
        fields = [
            ("full_name", "Full name"),
            ("size", "Size"),
            ("branch", "Default branch"),
            ("updated", "Updated"),
            ("path", "Local path"),
        ]
        for row, (key, caption) in enumerate(fields):
            caption_label = QLabel(caption)
            caption_label.setObjectName("fieldLabel")
            value_label = QLabel(UNKNOWN)
            value_label.setObjectName("fieldValue")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(caption_label, row, 0, Qt.AlignTop)
            grid.addWidget(value_label, row, 1)
            self.value_labels[key] = value_label

        body_layout.addLayout(grid)

        self.description_caption = QLabel("Description")
        self.description_caption.setObjectName("fieldLabel")
        body_layout.addWidget(self.description_caption)

        self.description_label = QLabel(UNKNOWN)
        self.description_label.setObjectName("fieldValue")
        self.description_label.setWordWrap(True)
        self.description_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body_layout.addWidget(self.description_label)

        body_layout.addStretch()
        scroll.setWidget(body)
        return scroll

    def _build_actions(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        first_row = QHBoxLayout()
        first_row.setContentsMargins(0, 0, 0, 0)
        first_row.setSpacing(8)
        self.open_folder_btn = make_button("Open Folder", "default", min_height=30)
        self.open_folder_btn.clicked.connect(self._emit_open_folder)
        self.open_browser_btn = make_button("Open in Browser", "default", min_height=30)
        self.open_browser_btn.clicked.connect(self._emit_open_browser)
        first_row.addWidget(self.open_folder_btn)
        first_row.addWidget(self.open_browser_btn)

        second_row = QHBoxLayout()
        second_row.setContentsMargins(0, 0, 0, 0)
        second_row.setSpacing(8)
        self.sync_btn = make_button("Sync", "primary", min_height=30)
        self.sync_btn.setToolTip("Clone the repository if missing, otherwise pull updates")
        self.sync_btn.clicked.connect(self._emit_sync)
        self.delete_btn = make_button("Delete Local", "danger", min_height=30)
        self.delete_btn.setToolTip("Remove the local copy from the disk")
        self.delete_btn.clicked.connect(self._emit_delete)
        second_row.addWidget(self.sync_btn)
        second_row.addWidget(self.delete_btn)

        layout.addLayout(first_row)
        layout.addLayout(second_row)
        return widget

    @staticmethod
    def _make_badge() -> QLabel:
        label = QLabel("")
        label.setVisible(False)
        label.setStyleSheet(
            "QLabel { border-radius: 4px; padding: 2px 7px; font-size: 10px;"
            " font-weight: bold; background: transparent; }"
        )
        return label

    def _style_badge(self, badge: QLabel, text: str, color: str):
        if not text:
            badge.setVisible(False)
            return
        badge.setText(text)
        badge.setStyleSheet(
            f"QLabel {{ border: 1px solid {color}; border-radius: 4px;"
            f" padding: 2px 7px; font-size: 10px; font-weight: bold;"
            f" color: {color}; background: transparent; }}"
        )
        badge.setVisible(True)

    def set_repositories_root(self, root: Optional[Path]):
        self.repos_root = root
        if self.repository is not None:
            self._apply_path()

    def clear(self):
        self.set_repository(None)

    def set_repository(self, repository: Optional[dict]):
        self.repository = repository
        if not repository:
            self.stack.setCurrentIndex(0)
            self._set_actions_enabled(False, False, False, False)
            return

        self.stack.setCurrentIndex(1)

        name = repository.get('name') or UNKNOWN
        self.name_label.setText(name)
        self.name_label.setToolTip(name)

        is_private = bool(repository.get('private', False))
        local_exists = bool(repository.get('local_exists', False))
        is_fork = bool(repository.get('fork', False))

        self._style_badge(
            self.type_badge, "PRIVATE" if is_private else "PUBLIC",
            ModernDarkTheme.WARNING_COLOR if is_private else ModernDarkTheme.SUCCESS_COLOR
        )
        self._style_badge(
            self.state_badge, "CLONED" if local_exists else "NOT CLONED",
            ModernDarkTheme.SUCCESS_COLOR if local_exists else ModernDarkTheme.TEXT_MUTED
        )
        self._style_badge(
            self.fork_badge, "FORK" if is_fork else "",
            ModernDarkTheme.INFO_COLOR
        )

        self.value_labels["full_name"].setText(repository.get('full_name') or name)
        self.value_labels["size"].setText(format_size(repository.get('size', 0)))
        self.value_labels["branch"].setText(repository.get('default_branch') or UNKNOWN)
        self.value_labels["updated"].setText(format_date(repository.get('updated_at')))
        self._apply_path()

        description = (repository.get('description') or "").strip()
        if description:
            self.description_caption.setVisible(True)
            self.description_label.setVisible(True)
            self.description_label.setText(description)
        else:
            self.description_caption.setVisible(False)
            self.description_label.setVisible(False)

        self._set_actions_enabled(
            True, local_exists,
            bool(repository.get('html_url') or repository.get('clone_url')),
            local_exists
        )

    def _apply_path(self):
        path_label = self.value_labels["path"]
        if not self.repository:
            path_label.setText(UNKNOWN)
            return
        name = self.repository.get('name') or ""
        if self.repos_root is None or not name:
            path_label.setText(UNKNOWN)
            return
        path_label.setText(str(Path(self.repos_root) / name))

    def _set_actions_enabled(self, sync: bool, folder: bool, browser: bool, delete: bool):
        self.sync_btn.setEnabled(sync)
        self.open_folder_btn.setEnabled(folder)
        self.open_browser_btn.setEnabled(browser)
        self.delete_btn.setEnabled(delete)

    def set_busy(self, busy: bool):
        if busy:
            self._set_actions_enabled(False, False, False, False)
            return
        self.set_repository(self.repository)

    def _emit_open_folder(self):
        if self.repository:
            self.open_folder_requested.emit(self.repository.get('name', ''))

    def _emit_open_browser(self):
        if self.repository:
            url = self.repository.get('html_url') or self.repository.get('clone_url') or ""
            self.open_browser_requested.emit(url)

    def _emit_sync(self):
        if self.repository:
            self.sync_requested.emit(self.repository)

    def _emit_delete(self):
        if self.repository:
            self.delete_requested.emit(self.repository)
