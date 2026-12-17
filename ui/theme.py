# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtGui import QColor, QFont, QPalette


class ModernDarkTheme:
    PRIMARY_COLOR = "#0e65e5"
    PRIMARY_HOVER = "#1a75ff"
    PRIMARY_PRESSED = "#0a51ba"

    DARK_BG = "#121212"
    CARD_BG = "#1e1e1e"
    ELEVATED_BG = "#252525"
    HOVER_BG = "#2c2c2c"
    PRESSED_BG = "#1c1c1c"

    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#b0b0b0"
    TEXT_MUTED = "#7f8794"
    DISABLED_TEXT = "#6a6a6a"

    BORDER_COLOR = "#2d2d2d"
    BORDER_STRONG = "#3a3a3a"

    ROW_EVEN = "#1e1e1e"
    ROW_ODD = "#1a1a1a"
    ROW_HOVER = "#242424"
    ROW_SELECTED = "#0e65e5"

    SUCCESS_COLOR = "#4caf50"
    WARNING_COLOR = "#ff9800"
    ERROR_COLOR = "#f44336"
    INFO_COLOR = "#4dabf7"

    DANGER_BG = "#5a1a1a"
    DANGER_BG_HOVER = "#7a2a2a"
    DANGER_BORDER = "#8a2a2a"

    SCROLLBAR_HANDLE = "#3a3a3a"
    SCROLLBAR_HANDLE_HOVER = "#4d4d4d"

    MONOSPACE_FAMILY = "DejaVu Sans Mono, Consolas, monospace"
    BASE_FONT_POINT_SIZE = 10

    @classmethod
    def apply(cls, app):
        app.setStyle("Fusion")
        app.setFont(QFont(app.font().family(), cls.BASE_FONT_POINT_SIZE))

        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(cls.DARK_BG))
        palette.setColor(QPalette.WindowText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Base, QColor(cls.CARD_BG))
        palette.setColor(QPalette.AlternateBase, QColor(cls.ROW_ODD))
        palette.setColor(QPalette.Text, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Button, QColor(cls.ELEVATED_BG))
        palette.setColor(QPalette.ButtonText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Highlight, QColor(cls.PRIMARY_COLOR))
        palette.setColor(QPalette.HighlightedText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.ToolTipBase, QColor(cls.ELEVATED_BG))
        palette.setColor(QPalette.ToolTipText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Link, QColor(cls.INFO_COLOR))
        palette.setColor(QPalette.Disabled, QPalette.Text, QColor(cls.DISABLED_TEXT))
        palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(cls.DISABLED_TEXT))
        palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(cls.DISABLED_TEXT))
        app.setPalette(palette)

        app.setStyleSheet(cls.stylesheet())

    @classmethod
    def card_style(cls) -> str:
        return (
            f"QFrame#card {{ background-color: {cls.CARD_BG};"
            f" border: 1px solid {cls.BORDER_COLOR}; border-radius: 8px; }}"
        )

    @classmethod
    def stylesheet(cls) -> str:
        c = cls
        return f"""
        QMainWindow, QDialog {{
            background-color: {c.DARK_BG};
        }}
        QWidget {{
            color: {c.TEXT_PRIMARY};
        }}
        QLabel {{
            background: transparent;
        }}
        QFrame#card {{
            background-color: {c.CARD_BG};
            border: 1px solid {c.BORDER_COLOR};
            border-radius: 8px;
        }}
        QFrame#separator {{
            background-color: {c.BORDER_COLOR};
            border: none;
        }}
        QLabel#titleLabel {{
            color: {c.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: bold;
        }}
        QLabel#subtitleLabel {{
            color: {c.TEXT_MUTED};
            font-size: 11px;
        }}
        QLabel#panelTitle {{
            color: {c.TEXT_MUTED};
            font-size: 10px;
            font-weight: bold;
            letter-spacing: 1.5px;
        }}
        QLabel#fieldLabel {{
            color: {c.TEXT_SECONDARY};
            font-size: 11px;
        }}
        QLabel#fieldValue {{
            color: {c.TEXT_PRIMARY};
            font-size: 11px;
            font-weight: bold;
        }}
        QLabel#hintLabel {{
            color: {c.TEXT_MUTED};
            font-size: 11px;
        }}
        QLabel#linkLabel {{
            color: {c.INFO_COLOR};
            font-size: 11px;
        }}
        QLabel#linkLabel:hover {{
            color: {c.PRIMARY_HOVER};
        }}
        QLabel#documentTitle {{
            color: {c.PRIMARY_HOVER};
            font-size: 18px;
            font-weight: bold;
        }}
        QPushButton {{
            background-color: {c.ELEVATED_BG};
            color: {c.TEXT_PRIMARY};
            border: 1px solid {c.BORDER_STRONG};
            border-radius: 6px;
            padding: 7px 14px;
            font-size: 12px;
            min-height: 20px;
        }}
        QPushButton:hover {{
            background-color: {c.HOVER_BG};
            border-color: {c.PRIMARY_COLOR};
        }}
        QPushButton:pressed {{
            background-color: {c.PRESSED_BG};
        }}
        QPushButton:focus {{
            outline: none;
        }}
        QPushButton:disabled {{
            background-color: {c.PRESSED_BG};
            border-color: {c.BORDER_COLOR};
            color: {c.DISABLED_TEXT};
        }}
        QPushButton[variant="primary"] {{
            background-color: {c.PRIMARY_COLOR};
            border-color: {c.PRIMARY_COLOR};
            color: #ffffff;
            font-weight: bold;
        }}
        QPushButton[variant="primary"]:hover {{
            background-color: {c.PRIMARY_HOVER};
            border-color: {c.PRIMARY_HOVER};
        }}
        QPushButton[variant="primary"]:pressed {{
            background-color: {c.PRIMARY_PRESSED};
            border-color: {c.PRIMARY_PRESSED};
        }}
        QPushButton[variant="primary"]:disabled {{
            background-color: {c.ELEVATED_BG};
            border-color: {c.BORDER_STRONG};
            color: {c.DISABLED_TEXT};
        }}
        QPushButton[variant="danger"] {{
            background-color: {c.DANGER_BG};
            border-color: {c.DANGER_BORDER};
            color: #ffffff;
            font-weight: bold;
        }}
        QPushButton[variant="danger"]:hover {{
            background-color: {c.DANGER_BG_HOVER};
            border-color: {c.ERROR_COLOR};
        }}
        QPushButton[variant="danger"]:pressed {{
            background-color: #451414;
        }}
        QPushButton[variant="danger"]:disabled {{
            background-color: {c.PRESSED_BG};
            border-color: {c.BORDER_COLOR};
            color: {c.DISABLED_TEXT};
        }}
        QPushButton[variant="ghost"] {{
            background-color: transparent;
            border-color: {c.BORDER_COLOR};
            color: {c.TEXT_SECONDARY};
        }}
        QPushButton[variant="ghost"]:hover {{
            background-color: {c.ELEVATED_BG};
            border-color: {c.BORDER_STRONG};
            color: {c.TEXT_PRIMARY};
        }}
        QPushButton[variant="ghost"]:disabled {{
            background-color: transparent;
            border-color: {c.BORDER_COLOR};
            color: {c.DISABLED_TEXT};
        }}
        QLineEdit, QComboBox, QSpinBox {{
            background-color: {c.DARK_BG};
            border: 1px solid {c.BORDER_STRONG};
            border-radius: 6px;
            padding: 6px 10px;
            color: {c.TEXT_PRIMARY};
            selection-background-color: {c.PRIMARY_COLOR};
            selection-color: #ffffff;
        }}
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border-color: {c.PRIMARY_COLOR};
        }}
        QLineEdit:disabled, QComboBox:disabled {{
            color: {c.DISABLED_TEXT};
            border-color: {c.BORDER_COLOR};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 20px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {c.CARD_BG};
            border: 1px solid {c.BORDER_COLOR};
            color: {c.TEXT_PRIMARY};
            selection-background-color: {c.PRIMARY_COLOR};
            outline: none;
        }}
        QCheckBox {{
            color: {c.TEXT_PRIMARY};
            spacing: 8px;
        }}
        QCheckBox::indicator {{
            width: 15px;
            height: 15px;
            border: 1px solid {c.BORDER_STRONG};
            border-radius: 3px;
            background-color: {c.DARK_BG};
        }}
        QCheckBox::indicator:checked {{
            background-color: {c.PRIMARY_COLOR};
            border-color: {c.PRIMARY_COLOR};
        }}
        QGroupBox {{
            border: 1px solid {c.BORDER_COLOR};
            border-radius: 6px;
            margin-top: 12px;
            padding-top: 10px;
            font-weight: bold;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
            color: {c.TEXT_SECONDARY};
        }}
        QTableView {{
            background-color: {c.CARD_BG};
            alternate-background-color: {c.ROW_ODD};
            gridline-color: {c.BORDER_COLOR};
            border: 1px solid {c.BORDER_COLOR};
            border-radius: 6px;
            color: {c.TEXT_PRIMARY};
            selection-background-color: {c.ROW_SELECTED};
            selection-color: #ffffff;
            outline: none;
        }}
        QTableView::item {{
            padding: 5px 6px;
        }}
        QTableView::item:hover {{
            background-color: {c.ROW_HOVER};
        }}
        QHeaderView::section {{
            background-color: {c.ELEVATED_BG};
            color: {c.TEXT_MUTED};
            border: none;
            border-bottom: 1px solid {c.BORDER_COLOR};
            padding: 7px 6px;
            font-size: 11px;
            font-weight: bold;
        }}
        QSplitter::handle {{
            background-color: transparent;
        }}
        QSplitter::handle:horizontal {{
            width: 10px;
        }}
        QSplitter::handle:vertical {{
            height: 10px;
        }}
        QSplitter::handle:hover {{
            background-color: {c.BORDER_COLOR};
        }}
        QProgressBar {{
            border: 1px solid {c.BORDER_COLOR};
            border-radius: 4px;
            background-color: {c.DARK_BG};
            color: {c.TEXT_PRIMARY};
            font-size: 10px;
            text-align: center;
            min-height: 14px;
        }}
        QProgressBar::chunk {{
            background-color: {c.PRIMARY_COLOR};
            border-radius: 3px;
        }}
        QProgressBar[variant="danger"]::chunk {{
            background-color: {c.ERROR_COLOR};
        }}
        QTextEdit, QPlainTextEdit {{
            background-color: {c.DARK_BG};
            border: 1px solid {c.BORDER_COLOR};
            border-radius: 6px;
            color: {c.TEXT_SECONDARY};
            padding: 6px;
            selection-background-color: {c.PRIMARY_COLOR};
        }}
        QTextBrowser {{
            background-color: transparent;
            border: none;
            color: {c.TEXT_PRIMARY};
        }}
        QMenuBar {{
            background-color: {c.DARK_BG};
            border-bottom: 1px solid {c.BORDER_COLOR};
        }}
        QMenuBar::item {{
            background: transparent;
            padding: 6px 10px;
        }}
        QMenuBar::item:selected {{
            background-color: {c.ELEVATED_BG};
            border-radius: 4px;
        }}
        QMenu {{
            background-color: {c.CARD_BG};
            border: 1px solid {c.BORDER_COLOR};
            padding: 4px;
        }}
        QMenu::item {{
            padding: 6px 24px 6px 18px;
            border-radius: 4px;
        }}
        QMenu::item:selected {{
            background-color: {c.PRIMARY_COLOR};
            color: #ffffff;
        }}
        QMenu::item:disabled {{
            color: {c.DISABLED_TEXT};
        }}
        QMenu::separator {{
            height: 1px;
            background-color: {c.BORDER_COLOR};
            margin: 4px 8px;
        }}
        QStatusBar {{
            background-color: {c.CARD_BG};
            color: {c.TEXT_SECONDARY};
            border-top: 1px solid {c.BORDER_COLOR};
        }}
        QStatusBar::item {{
            border: none;
        }}
        QStatusBar QLabel {{
            color: {c.TEXT_SECONDARY};
            font-size: 11px;
        }}
        QToolTip {{
            background-color: {c.ELEVATED_BG};
            color: {c.TEXT_PRIMARY};
            border: 1px solid {c.BORDER_STRONG};
            padding: 5px;
            border-radius: 4px;
        }}
        QScrollArea {{
            border: none;
            background-color: transparent;
        }}
        QScrollBar:vertical {{
            border: none;
            background-color: transparent;
            width: 10px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background-color: {c.SCROLLBAR_HANDLE};
            border-radius: 5px;
            min-height: 24px;
        }}
        QScrollBar::handle:vertical:hover {{
            background-color: {c.SCROLLBAR_HANDLE_HOVER};
        }}
        QScrollBar:horizontal {{
            border: none;
            background-color: transparent;
            height: 10px;
            margin: 0;
        }}
        QScrollBar::handle:horizontal {{
            background-color: {c.SCROLLBAR_HANDLE};
            border-radius: 5px;
            min-width: 24px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background-color: {c.SCROLLBAR_HANDLE_HOVER};
        }}
        QScrollBar::add-line, QScrollBar::sub-line {{
            width: 0;
            height: 0;
            border: none;
            background: none;
        }}
        QScrollBar::add-page, QScrollBar::sub-page {{
            background: none;
        }}
        """

    @classmethod
    def document_style(cls) -> str:
        c = cls
        return f"""
        QTextBrowser {{
            background-color: transparent;
            border: none;
            color: {c.TEXT_PRIMARY};
            font-size: 12px;
            padding: 0;
        }}
        QTextBrowser h1 {{
            color: {c.PRIMARY_HOVER};
            font-size: 20px;
        }}
        QTextBrowser h2 {{
            color: {c.SUCCESS_COLOR};
            font-size: 14px;
        }}
        QTextBrowser h3 {{
            color: {c.TEXT_PRIMARY};
            font-size: 12px;
        }}
        QTextBrowser p, QTextBrowser li {{
            color: {c.TEXT_PRIMARY};
            font-size: 12px;
        }}
        QTextBrowser td, QTextBrowser th {{
            font-size: 12px;
        }}
        """
