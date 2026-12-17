# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import requests
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout
)

from forgejo_sync_manager_core.core.auth import ForgejoAuth
from forgejo_sync_manager_core.core.api_client import ForgejoAPIClient
from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button

SETUP_HINT = (
    "The token is stored in ~/forgejo-sync-manager/config.json and is used only for "
    "the Forgejo API and Git operations."
)


class ConnectionTestWorker(QThread):
    finished_signal = pyqtSignal(bool, str, object)

    def __init__(self, server_url: str, token: str, parent=None):
        super().__init__(parent)
        self.server_url = server_url
        self.token = token

    def run(self):
        try:
            test_auth = ForgejoAuth(server_url=self.server_url)
            test_client = ForgejoAPIClient(test_auth)
            test_client.test_connection()

            auth = ForgejoAuth(server_url=self.server_url, token=self.token)
            client = ForgejoAPIClient(auth)
            user_info = client.get_user_info()
            auth.username = user_info.get('login', '')
            self.finished_signal.emit(True, f"Connected as @{auth.username}", auth)
        except requests.exceptions.ConnectionError:
            self.finished_signal.emit(
                False, f"Cannot connect to {self.server_url}", None
            )
        except requests.exceptions.HTTPError as error:
            status = error.response.status_code if error.response is not None else ""
            if str(status) == "401":
                message = "The token was rejected (401). Check the token and its scopes."
            else:
                message = f"The server answered with an error ({status})"
            self.finished_signal.emit(False, message, None)
        except Exception as error:
            self.finished_signal.emit(False, str(error), None)


class SetupDialog(QDialog):
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.test_worker = None

        self.setWindowTitle("Forgejo Connection")
        self.setMinimumSize(560, 380)
        self.setModal(True)

        self._build()
        self._load_config()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(8)

        title = QLabel("Forgejo connection")
        title.setObjectName("titleLabel")
        card_layout.addWidget(title)

        subtitle = QLabel(
            "The server URL and a personal access token are required to load the "
            "repository list."
        )
        subtitle.setObjectName("subtitleLabel")
        subtitle.setWordWrap(True)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(6)

        server_label = QLabel("Server URL")
        server_label.setObjectName("fieldLabel")
        card_layout.addWidget(server_label)

        self.server_input = QLineEdit()
        self.server_input.setPlaceholderText("http://localhost:3000")
        self.server_input.setMinimumHeight(32)
        card_layout.addWidget(self.server_input)

        token_label = QLabel("Personal access token")
        token_label.setObjectName("fieldLabel")
        card_layout.addWidget(token_label)

        token_row = QHBoxLayout()
        token_row.setSpacing(8)
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Token with read:repository and read:user scopes")
        self.token_input.setEchoMode(QLineEdit.Password)
        self.token_input.setMinimumHeight(32)
        self.reveal_btn = make_button("Show", "ghost", min_height=32, min_width=70)
        self.reveal_btn.setCheckable(True)
        self.reveal_btn.toggled.connect(self.toggle_token_visibility)
        token_row.addWidget(self.token_input, 1)
        token_row.addWidget(self.reveal_btn)
        card_layout.addLayout(token_row)

        self.status_label = QLabel("")
        self.status_label.setObjectName("hintLabel")
        self.status_label.setWordWrap(True)
        card_layout.addWidget(self.status_label)

        hint = QLabel(SETUP_HINT)
        hint.setObjectName("hintLabel")
        hint.setWordWrap(True)
        card_layout.addWidget(hint)

        layout.addWidget(card, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.cancel_btn = make_button("Cancel", "ghost", min_width=110)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn = make_button("Save and Continue", "primary", min_width=160)
        self.save_btn.clicked.connect(self.save_and_test)
        buttons.addWidget(self.cancel_btn)
        buttons.addWidget(self.save_btn)
        layout.addLayout(buttons)

    def _load_config(self):
        try:
            config = self.config_manager.load()
        except Exception:
            config = {}
        if not config:
            return
        self.server_input.setText(config.get("server_url", "") or "")
        self.token_input.setText(config.get("token", "") or "")

    def toggle_token_visibility(self, visible: bool):
        self.token_input.setEchoMode(QLineEdit.Normal if visible else QLineEdit.Password)
        self.reveal_btn.setText("Hide" if visible else "Show")

    def show_status(self, message: str, color: str):
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"QLabel {{ color: {color}; font-size: 11px; }}")

    def save_and_test(self):
        server_url = self.server_input.text().strip().rstrip('/')
        token = self.token_input.text().strip()

        if not server_url:
            self.show_status("Enter the server URL.", ModernDarkTheme.ERROR_COLOR)
            return
        if not token:
            self.show_status("Enter the personal access token.", ModernDarkTheme.ERROR_COLOR)
            return

        self.save_btn.setEnabled(False)
        self.save_btn.setText("Checking...")
        self.show_status("Testing the connection...", ModernDarkTheme.INFO_COLOR)

        self.test_worker = ConnectionTestWorker(server_url, token, self)
        self.test_worker.finished_signal.connect(self.on_test_finished)
        self.test_worker.start()

    def on_test_finished(self, success: bool, message: str, auth):
        self.save_btn.setEnabled(True)
        self.save_btn.setText("Save and Continue")

        if not success:
            self.show_status(message, ModernDarkTheme.ERROR_COLOR)
            return

        self.config_manager.save({
            "token": auth.token,
            "server_url": auth.server_url,
            "username": auth.username
        })
        self.show_status(f"{message}. Configuration saved.", ModernDarkTheme.SUCCESS_COLOR)
        self.accept()

    def closeEvent(self, event):
        if self.test_worker is not None and self.test_worker.isRunning():
            self.test_worker.wait(3000)
        event.accept()
