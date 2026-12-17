# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from datetime import datetime
from typing import List

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QProgressBar, QTextEdit, QVBoxLayout
)

from forgejo_sync_manager_core.core.sync_manager_gui import GUISyncManager
from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button
from ui.workers.sync_worker import SyncWorker

OPERATIONS = {
    "sync": ("Synchronizing repositories",
             "Clones missing repositories and pulls updates into existing clones"),
    "reclone": ("Re-cloning repositories",
                "Deletes the local copies and clones them again"),
}

STATUS_LABELS = {
    "CLONED": "Cloned",
    "UPDATED": "Updated",
    "RECLONED": "Re-cloned",
    "FAILED": "Failed",
}


class SyncDialog(QDialog):
    repo_status_updated = pyqtSignal(str, bool)

    def __init__(self, sync_manager: GUISyncManager, repositories: List[dict],
                 operation: str = "sync", parent=None):
        super().__init__(parent)
        self.sync_manager = sync_manager
        self.repositories = repositories
        self.operation = operation
        self.worker = None

        window_title, self.description = OPERATIONS.get(operation, OPERATIONS["sync"])
        self.setWindowTitle(window_title)
        self.resize(760, 560)
        self.setMinimumSize(620, 460)

        self._build()

        self.worker = SyncWorker(self.sync_manager, self.repositories, self.operation, self)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(10)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        title_label = QLabel(OPERATIONS.get(self.operation, OPERATIONS["sync"])[0])
        title_label.setObjectName("titleLabel")
        subtitle_label = QLabel(self.description)
        subtitle_label.setObjectName("subtitleLabel")
        titles.addWidget(title_label)
        titles.addWidget(subtitle_label)
        header.addLayout(titles)
        header.addStretch()

        self.counter_label = QLabel(f"0 / {len(self.repositories)}")
        self.counter_label.setObjectName("fieldValue")
        header.addWidget(self.counter_label)
        card_layout.addLayout(header)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, max(1, len(self.repositories)))
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedHeight(18)
        card_layout.addWidget(self.progress_bar)

        self.current_label = QLabel("Preparing the queue...")
        self.current_label.setObjectName("hintLabel")
        card_layout.addWidget(self.current_label)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet(
            f"QTextEdit {{ font-family: {ModernDarkTheme.MONOSPACE_FAMILY};"
            f" font-size: 11px; }}"
        )
        card_layout.addWidget(self.log_text, 1)

        layout.addWidget(card, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.cancel_btn = make_button("Cancel", "ghost", min_width=110)
        self.cancel_btn.clicked.connect(self.cancel_sync)
        self.close_btn = make_button("Close", "primary", min_width=110)
        self.close_btn.clicked.connect(self.accept)
        buttons.addWidget(self.cancel_btn)
        buttons.addWidget(self.close_btn)
        layout.addLayout(buttons)

    def on_progress(self, current: int, total: int, repo_name: str, status: str):
        self.progress_bar.setRange(0, max(1, total))
        self.progress_bar.setValue(current)
        self.counter_label.setText(f"{current} / {total}")
        self.current_label.setText(f"Repository: {repo_name}")

        timestamp = datetime.now().strftime("%H:%M:%S")
        label = STATUS_LABELS.get(status, status)
        self.log_text.append(f"[{timestamp}] {label:<10} {repo_name}")

        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

        if status in ("CLONED", "UPDATED", "RECLONED"):
            self.repo_status_updated.emit(repo_name, True)

    def on_finished(self, results: dict):
        self.worker = None
        self.cancel_btn.setEnabled(False)
        self.close_btn.setEnabled(True)
        self.close_btn.setFocus()

        self.current_label.setText("Finished")

        summary = [
            "",
            "Summary",
            f"  Cloned:    {results.get('cloned', 0)}",
            f"  Updated:   {results.get('updated', 0)}",
            f"  Re-cloned: {results.get('recloned', 0)}",
            f"  Failed:    {results.get('failed', 0)}",
        ]
        if results.get('cancelled'):
            summary.append("  The queue was cancelled")
        self.log_text.append("\n".join(summary))

        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def cancel_sync(self):
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop()
            self.cancel_btn.setEnabled(False)
            self.current_label.setText("Stopping after the current repository...")
            return
        self.reject()

    def closeEvent(self, event):
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(5000)
        event.accept()
