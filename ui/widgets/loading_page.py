# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget

from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button


class LoadingPage(QWidget):
    retry_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    cancel_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.show_idle()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(12)
        layout.addStretch()

        self.title_label = QLabel("")
        self.title_label.setObjectName("documentTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)

        self.message_label = QLabel("")
        self.message_label.setObjectName("hintLabel")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedHeight(16)
        self.progress_bar.setMaximumWidth(420)
        self.progress_bar.setMinimumWidth(280)

        progress_row = QHBoxLayout()
        progress_row.addStretch()
        progress_row.addWidget(self.progress_bar, 1)
        progress_row.addStretch()
        layout.addLayout(progress_row)

        button_row = QHBoxLayout()
        button_row.addStretch()
        self.retry_btn = make_button("Retry", "primary", tooltip="Connect again", min_width=110)
        self.retry_btn.clicked.connect(self.retry_requested.emit)
        self.settings_btn = make_button("Settings", "default",
                                        tooltip="Open the connection settings", min_width=110)
        self.settings_btn.clicked.connect(self.settings_requested.emit)
        self.cancel_btn = make_button("Cancel", "ghost",
                                      tooltip="Stop loading the repository list", min_width=110)
        self.cancel_btn.clicked.connect(self.cancel_requested.emit)
        button_row.addWidget(self.retry_btn)
        button_row.addWidget(self.settings_btn)
        button_row.addWidget(self.cancel_btn)
        button_row.addStretch()
        layout.addLayout(button_row)

        layout.addStretch()

    def _set_buttons(self, retry: bool, settings: bool, cancel: bool):
        self.retry_btn.setVisible(retry)
        self.settings_btn.setVisible(settings)
        self.cancel_btn.setVisible(cancel)

    def start_loading(self, message: str = "Connecting to Forgejo..."):
        self.title_label.setText("Loading repositories")
        self.title_label.setStyleSheet(f"color: {ModernDarkTheme.PRIMARY_HOVER};")
        self.message_label.setText(message)
        self.message_label.setStyleSheet("")
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self._set_buttons(False, False, True)

    def set_progress(self, message: str, percent: int):
        self.message_label.setText(message)
        if percent is not None:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(max(0, min(100, int(percent))))

    def show_error(self, message: str):
        self.title_label.setText("Connection failed")
        self.title_label.setStyleSheet(f"color: {ModernDarkTheme.ERROR_COLOR};")
        self.message_label.setText(message)
        self.message_label.setStyleSheet(f"color: {ModernDarkTheme.TEXT_SECONDARY};")
        self.progress_bar.setVisible(False)
        self._set_buttons(True, True, False)

    def show_cancelled(self):
        self.title_label.setText("Loading cancelled")
        self.title_label.setStyleSheet(f"color: {ModernDarkTheme.WARNING_COLOR};")
        self.message_label.setText(
            "The repository list was not loaded. Connect again to refresh the list."
        )
        self.message_label.setStyleSheet("")
        self.progress_bar.setVisible(False)
        self._set_buttons(True, True, False)

    def show_idle(self):
        self.title_label.setText("Connection is not configured")
        self.title_label.setStyleSheet(f"color: {ModernDarkTheme.PRIMARY_HOVER};")
        self.message_label.setText(
            "Provide the Forgejo server URL and a personal access token to load the "
            "repository list. The configuration is stored in "
            "~/forgejo-sync-manager/config.json."
        )
        self.message_label.setStyleSheet("")
        self.progress_bar.setVisible(False)
        self._set_buttons(False, True, False)
