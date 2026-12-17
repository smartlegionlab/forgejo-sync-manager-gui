# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import html
import re

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QTextBrowser, QVBoxLayout
)

from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button


def escape(text) -> str:
    return html.escape(str(text))


def page(body: str) -> str:
    return f'<div style="line-height: 150%;">{body}</div>'


def title(text: str, subtitle: str = "") -> str:
    parts = [
        f'<p style="color: {ModernDarkTheme.PRIMARY_HOVER}; font-size: 20px;'
        f' font-weight: bold; margin-bottom: 2px;">{escape(text)}</p>'
    ]
    if subtitle:
        parts.append(
            f'<p style="color: {ModernDarkTheme.TEXT_MUTED}; font-size: 11px;'
            f' margin-top: 0;">{escape(subtitle)}</p>'
        )
    return "".join(parts)


def heading(text: str) -> str:
    return (
        f'<p style="color: {ModernDarkTheme.SUCCESS_COLOR}; font-size: 13px;'
        f' font-weight: bold; margin-top: 16px; margin-bottom: 6px;">{escape(text)}</p>'
    )


def paragraph(text: str) -> str:
    return (
        f'<p style="color: {ModernDarkTheme.TEXT_PRIMARY}; font-size: 12px;'
        f' margin: 4px 0;">{inline(text)}</p>'
    )


def muted(text: str) -> str:
    return (
        f'<p style="color: {ModernDarkTheme.TEXT_MUTED}; font-size: 11px;'
        f' margin: 4px 0;">{inline(text)}</p>'
    )


def bullets(items) -> str:
    rows = "".join(
        f'<li style="color: {ModernDarkTheme.TEXT_PRIMARY}; font-size: 12px;'
        f' margin-bottom: 3px;">{inline(item)}</li>'
        for item in items
    )
    return f'<ul style="margin: 4px 0 8px 18px;">{rows}</ul>'


def numbered(items) -> str:
    rows = "".join(
        f'<li style="color: {ModernDarkTheme.TEXT_PRIMARY}; font-size: 12px;'
        f' margin-bottom: 3px;">{inline(item)}</li>'
        for item in items
    )
    return f'<ol style="margin: 4px 0 8px 20px;">{rows}</ol>'


def table(rows, headers=None, raw_columns=()) -> str:
    header_html = ""
    if headers:
        header_html = "<tr>" + "".join(
            f'<th align="left" style="color: {ModernDarkTheme.TEXT_MUTED};'
            f' background-color: {ModernDarkTheme.ELEVATED_BG}; font-size: 11px;'
            f' font-weight: bold; padding: 6px 8px;">{escape(cell)}</th>'
            for cell in headers
        ) + "</tr>"

    body_html = ""
    for index, row in enumerate(rows):
        background = (
            ModernDarkTheme.CARD_BG if index % 2 == 0 else ModernDarkTheme.DARK_BG
        )
        body_html += "<tr>" + "".join(
            f'<td align="left" style="color: {ModernDarkTheme.TEXT_PRIMARY};'
            f' background-color: {background}; font-size: 12px;'
            f' padding: 5px 8px;">'
            + (str(cell) if index_column in raw_columns else inline(cell))
            + "</td>"
            for index_column, cell in enumerate(row)
        ) + "</tr>"

    return (
        f'<table cellspacing="0" cellpadding="0" width="100%"'
        f' style="border: 1px solid {ModernDarkTheme.BORDER_COLOR};">'
        f"{header_html}{body_html}</table>"
    )


def inline(text) -> str:
    result = []
    for part in re.split(r"(`[^`]*`|\*\*[^*]+\*\*)", str(text)):
        if not part:
            continue
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            snippet = escape(part[1:-1])
            result.append(
                f'<span style="background-color: {ModernDarkTheme.DARK_BG};'
                f' color: {ModernDarkTheme.WARNING_COLOR};'
                f' font-family: {ModernDarkTheme.MONOSPACE_FAMILY};">'
                f'&nbsp;{snippet}&nbsp;</span>'
            )
        elif part.startswith("**") and part.endswith("**") and len(part) > 3:
            label = escape(part[2:-2])
            result.append(
                f'<span style="color: {ModernDarkTheme.TEXT_PRIMARY};'
                f' font-weight: bold;">{label}</span>'
            )
        else:
            result.append(escape(part))
    return "".join(result)


class DocumentDialog(QDialog):
    def __init__(self, window_title: str, document: str, parent=None,
                 width: int = 780, height: int = 640):
        super().__init__(parent)
        self.setWindowTitle(window_title)
        self.resize(width, height)
        self.setMinimumSize(520, 420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)

        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setStyleSheet(ModernDarkTheme.document_style())
        self.browser.setFrameShape(QFrame.NoFrame)
        self.browser.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.browser.setHtml(document)
        card_layout.addWidget(self.browser)

        layout.addWidget(card, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()
        close_btn = make_button("Close", "primary", min_width=110)
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(close_btn)
        layout.addLayout(buttons)

    def set_document(self, document: str):
        self.browser.setHtml(document)
