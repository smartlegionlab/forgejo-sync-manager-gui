# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QWidget

from ui.theme import ModernDarkTheme


class StatsWidget(QWidget):
    local_link_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.total_label = QLabel("Total: 0")
        self.private_label = QLabel("Private: 0")
        self.local_label = QLabel("Local: 0")

        for label in (self.total_label, self.private_label):
            label.setStyleSheet(
                f"QLabel {{ color: {ModernDarkTheme.TEXT_SECONDARY}; font-size: 11px; }}"
            )
            layout.addWidget(label)
            layout.addWidget(self._make_separator())

        self.local_label.setStyleSheet(
            f"QLabel {{ color: {ModernDarkTheme.INFO_COLOR}; font-size: 11px;"
            f" font-weight: bold; }}"
        )
        self.local_label.setCursor(Qt.PointingHandCursor)
        self.local_label.setToolTip("Open the repositories folder")
        self.local_label.mousePressEvent = self._on_local_click
        layout.addWidget(self.local_label)

    @staticmethod
    def _make_separator() -> QLabel:
        separator = QLabel("|")
        separator.setStyleSheet(
            f"QLabel {{ color: {ModernDarkTheme.BORDER_STRONG}; font-size: 11px; }}"
        )
        return separator

    def set_stats(self, total: int, private_count: int, local_count: int):
        self.total_label.setText(f"Total: {total}")
        self.private_label.setText(f"Private: {private_count}")
        self.local_label.setText(f"Local: {local_count}")

    def _on_local_click(self, event):
        self.local_link_clicked.emit()
