# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import os
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QCheckBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QMessageBox, QVBoxLayout, QWidget, QDialog
)

from ui.paths import app_icon_path
from ui.version import __version__
from ui.widgets.buttons import make_button

ENTRY_NAME = "forgejo-sync-manager"
MENU_DIR = "~/.local/share/applications"
DESKTOP_DIR = "~/Desktop"


class DesktopEntryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Desktop Entry")
        self.setMinimumWidth(560)
        self.setModal(True)

        self.app_name = "Forgejo Sync Manager"
        self.app_path = os.path.abspath(sys.argv[0])
        self.icon_path = app_icon_path()

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        header = QLabel("Create Desktop Entry")
        header.setObjectName("titleLabel")
        layout.addWidget(header)

        subtitle = QLabel(
            "The entry points to the running copy of the application and the active "
            "Python interpreter."
        )
        subtitle.setObjectName("subtitleLabel")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        info_group = QGroupBox("Application information")
        info_layout = QVBoxLayout(info_group)
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        for row, (caption, value) in enumerate((
            ("Name", self.app_name),
            ("Version", __version__),
            ("Executable", sys.executable),
            ("Entry point", self.app_path),
            ("Icon", self.icon_path or "System fallback icon"),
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
        info_layout.addWidget(holder)
        layout.addWidget(info_group)

        options_group = QGroupBox("Create shortcuts in")
        options_layout = QVBoxLayout(options_group)
        self.app_menu_checkbox = QCheckBox(f"Application menu ({MENU_DIR})")
        self.app_menu_checkbox.setChecked(True)
        self.desktop_checkbox = QCheckBox(f"Desktop ({DESKTOP_DIR})")
        options_layout.addWidget(self.app_menu_checkbox)
        options_layout.addWidget(self.desktop_checkbox)
        layout.addWidget(options_group)

        note = QLabel(
            "The application menu entry may require a re-login or a desktop restart "
            "before it appears. Desktop shortcuts may need to be marked as trusted in "
            "the file manager."
        )
        note.setObjectName("hintLabel")
        note.setWordWrap(True)
        layout.addWidget(note)

        layout.addStretch()

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel_btn = make_button("Cancel", "ghost", min_width=110)
        cancel_btn.clicked.connect(self.reject)
        self.create_btn = make_button("Create Entry", "primary", min_width=140)
        self.create_btn.clicked.connect(self.create_desktop_entry)
        buttons.addWidget(cancel_btn)
        buttons.addWidget(self.create_btn)
        layout.addLayout(buttons)

    def create_desktop_entry(self):
        targets = []
        if self.app_menu_checkbox.isChecked():
            targets.append(MENU_DIR)
        if self.desktop_checkbox.isChecked():
            targets.append(DESKTOP_DIR)

        if not targets:
            QMessageBox.information(
                self, "Nothing to create",
                "Select at least one location for the shortcut."
            )
            return

        created = []
        errors = []
        for target in targets:
            success, result = self._write_entry(target)
            if success:
                created.append(result)
            else:
                errors.append(result)

        if created and not errors:
            QMessageBox.information(
                self, "Desktop entry created",
                "Created:\n" + "\n".join(created)
            )
            self.accept()
            return

        if created:
            QMessageBox.warning(
                self, "Partially created",
                "Created:\n" + "\n".join(created) + "\n\nErrors:\n" + "\n".join(errors)
            )
            self.accept()
            return

        QMessageBox.critical(
            self, "Not created",
            "The entries were not created:\n" + "\n".join(errors)
        )

    def _write_entry(self, target_dir: str):
        try:
            directory = os.path.expanduser(target_dir)
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, f"{ENTRY_NAME}.desktop")
            with open(path, 'w', encoding='utf-8') as handle:
                handle.write(self._desktop_content())
            os.chmod(path, 0o755)
            return True, path
        except OSError as error:
            return False, f"{target_dir}: {error}"

    def _desktop_content(self) -> str:
        exec_line = f'"{sys.executable}" "{self.app_path}"'
        icon = self.icon_path if self.icon_path else "system-run"
        return (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            f"Name={self.app_name}\n"
            "Comment=Forgejo repository synchronization\n"
            f"Exec={exec_line}\n"
            f"Icon={icon}\n"
            "Terminal=false\n"
            "Categories=Utility;Development;\n"
            "StartupNotify=true\n"
            "Keywords=forgejo;git;repository;sync;manager;\n"
        )
