# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QPushButton


def make_button(text: str, variant: str = "default", parent=None,
                tooltip: str = None, min_width: int = 0,
                min_height: int = 32) -> QPushButton:
    button = QPushButton(text, parent)
    button.setProperty("variant", variant)
    button.setCursor(Qt.PointingHandCursor)
    if tooltip:
        button.setToolTip(tooltip)
    if min_width:
        button.setMinimumWidth(min_width)
    if min_height:
        button.setMinimumHeight(min_height)
    return button


def set_variant(button: QPushButton, variant: str):
    button.setProperty("variant", variant)
    button.style().unpolish(button)
    button.style().polish(button)
