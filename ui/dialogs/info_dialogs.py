# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget
)

from forgejo_sync_manager_core.core.config import ConfigManager
from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button
from ui.widgets.details_panel import format_date, format_size


class InfoDialog(QDialog):
    def __init__(self, window_title: str, parent=None, width: int = 520, height: int = 380):
        super().__init__(parent)
        self.setWindowTitle(window_title)
        self.resize(width, height)
        self.setMinimumWidth(420)
        self.setModal(True)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(16, 16, 16, 12)
        self.layout.setSpacing(10)

        self.card = QFrame()
        self.card.setObjectName("card")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(10)
        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        card_layout.addLayout(self.body)
        card_layout.addStretch()
        self.layout.addWidget(self.card, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()
        close_btn = make_button("Close", "primary", min_width=110)
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(close_btn)
        self.layout.addLayout(buttons)

    def add_title(self, text: str, subtitle: str = ""):
        title = QLabel(text)
        title.setObjectName("documentTitle")
        title.setWordWrap(True)
        self.body.addWidget(title)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("hintLabel")
            sub.setWordWrap(True)
            self.body.addWidget(sub)

    def add_separator(self):
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedHeight(1)
        self.body.addWidget(separator)

    def add_fields(self, items):
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        for row, (caption, value) in enumerate(items):
            caption_label = QLabel(caption)
            caption_label.setObjectName("fieldLabel")
            value_label = QLabel(str(value))
            value_label.setObjectName("fieldValue")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(caption_label, row, 0, Qt.AlignTop)
            grid.addWidget(value_label, row, 1)
        container = QWidget()
        container.setLayout(grid)
        self.body.addWidget(container)


class UserInfoDialog(InfoDialog):
    def __init__(self, auth, repositories, parent=None):
        super().__init__("User Information", parent)

        private_count = sum(1 for repo in repositories if repo.get('private', False))
        local_count = sum(1 for repo in repositories if repo.get('local_exists', False))

        self.add_title(f"@{auth.username}", "Authenticated Forgejo account")
        self.add_separator()
        self.add_fields([
            ("Server", auth.server_url),
            ("Repositories", len(repositories)),
            ("Private", private_count),
            ("Public", len(repositories) - private_count),
            ("Local copies", local_count),
        ])


class RepositoryDetailsDialog(InfoDialog):
    def __init__(self, repository: dict, parent=None):
        super().__init__(f"Repository: {repository.get('name', 'Unknown')}", parent)

        name = repository.get('name') or 'Unknown'
        is_private = bool(repository.get('private', False))
        is_fork = bool(repository.get('fork', False))
        local_exists = bool(repository.get('local_exists', False))

        self.add_title(name, repository.get('full_name') or "")
        self.add_separator()
        self.add_fields([
            ("Type", "Private" if is_private else "Public"),
            ("Fork", "Yes" if is_fork else "No"),
            ("Size", format_size(repository.get('size', 0))),
            ("Default branch", repository.get('default_branch') or "N/A"),
            ("Local copy", "Cloned" if local_exists else "Not cloned"),
            ("Created", format_date(repository.get('created_at'))),
            ("Updated", format_date(repository.get('updated_at'))),
            ("Web address", repository.get('html_url') or "N/A"),
        ])

        description = (repository.get('description') or "").strip()
        if description:
            self.add_separator()
            caption = QLabel("Description")
            caption.setObjectName("fieldLabel")
            self.body.addWidget(caption)
            text = QLabel(description)
            text.setWordWrap(True)
            text.setObjectName("fieldValue")
            text.setTextInteractionFlags(Qt.TextSelectableByMouse)
            self.body.addWidget(text)


class DeleteConfirmationDialog(QDialog):
    def __init__(self, count: int, folder: str, reported_size: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Delete Local Repositories")
        self.setModal(True)
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(8)

        title = QLabel("Delete local repository copies")
        title.setObjectName("documentTitle")
        title.setStyleSheet(f"color: {ModernDarkTheme.ERROR_COLOR};")
        card_layout.addWidget(title)

        warning = QLabel(
            f"{count} local copies will be removed from the disk. "
            "Commits that were never pushed are lost permanently."
        )
        warning.setWordWrap(True)
        warning.setObjectName("fieldValue")
        card_layout.addWidget(warning)

        card_layout.addWidget(self._separator())

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        for row, (caption, value) in enumerate((
            ("Repositories", count),
            ("Folder", folder),
            ("Reported size", reported_size),
        )):
            caption_label = QLabel(caption)
            caption_label.setObjectName("fieldLabel")
            value_label = QLabel(str(value))
            value_label.setObjectName("fieldValue")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(caption_label, row, 0, Qt.AlignTop)
            grid.addWidget(value_label, row, 1)
        holder = QWidget()
        holder.setLayout(grid)
        card_layout.addWidget(holder)

        layout.addWidget(card)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel_btn = make_button("Cancel", "ghost", min_width=110)
        cancel_btn.clicked.connect(self.reject)
        delete_btn = make_button("Delete", "danger", min_width=110)
        delete_btn.clicked.connect(self.accept)
        buttons.addWidget(cancel_btn)
        buttons.addWidget(delete_btn)
        layout.addLayout(buttons)

    @staticmethod
    def _separator() -> QFrame:
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedHeight(1)
        return separator
