# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QWidget

from ui.widgets.buttons import make_button


class TaskProgressWidget(QWidget):
    cancel_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.message_label = QLabel("")
        self.message_label.setMinimumWidth(240)
        layout.addWidget(self.message_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedWidth(160)
        self.progress_bar.setFixedHeight(12)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

        self.cancel_btn = make_button("Cancel", "ghost", min_height=22,
                                      tooltip="Stop the running task")
        self.cancel_btn.setFixedHeight(22)
        self.cancel_btn.setMinimumWidth(74)
        self.cancel_btn.clicked.connect(self.cancel_requested.emit)
        layout.addWidget(self.cancel_btn)

        self.setVisible(False)

    def start(self, message: str, maximum: int):
        self.message_label.setText(message)
        self.progress_bar.setRange(0, max(1, int(maximum)))
        self.progress_bar.setValue(0)
        self.cancel_btn.setEnabled(True)
        self.cancel_btn.setText("Cancel")
        self.cancel_btn.setVisible(True)
        self.setVisible(True)

    def set_progress(self, done: int, total: int, detail: str = ""):
        self.progress_bar.setRange(0, max(1, int(total)))
        self.progress_bar.setValue(int(done))
        if detail:
            self.message_label.setText(f"{detail} ({done}/{total})")
        else:
            self.message_label.setText(f"{done}/{total}")

    def set_message(self, message: str):
        self.message_label.setText(message)

    def mark_cancelling(self):
        self.cancel_btn.setEnabled(False)
        self.message_label.setText("Cancelling...")

    def stop(self):
        self.setVisible(False)
        self.progress_bar.setValue(0)
        self.message_label.setText("")
