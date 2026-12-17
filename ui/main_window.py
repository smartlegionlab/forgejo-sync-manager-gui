# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import os
import subprocess
import webbrowser

from PyQt5.QtCore import QSettings, Qt, QTimer
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QAction, QApplication, QDialog, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QSplitter, QStackedWidget, QStatusBar, QVBoxLayout, QWidget
)

from forgejo_sync_manager_core.core.config import ConfigManager
from forgejo_sync_manager_core.core.sync_manager_gui import GUISyncManager

from ui.dialogs.about_dialog import AboutDialog
from ui.dialogs.help_dialog import HelpDialog
from ui.dialogs.info_dialogs import (
    DeleteConfirmationDialog, RepositoryDetailsDialog, UserInfoDialog
)
from ui.dialogs.setup_dialog import SetupDialog
from ui.dialogs.shortcuts_dialog import ShortcutsDialog
from ui.dialogs.sync_dialog import SyncDialog
from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button
from ui.widgets.details_panel import DetailsPanel, format_size
from ui.widgets.loading_page import LoadingPage
from ui.widgets.repo_table import RepoTable
from ui.widgets.stats_widget import StatsWidget
from ui.widgets.task_progress import TaskProgressWidget
from ui.workers.delete_worker import DeleteWorker
from ui.workers.load_worker import LoadWorker

SETTINGS_ORGANIZATION = "smartlegionlab"
SETTINGS_APPLICATION = "forgejo-sync-manager-gui"

DEFAULT_SPLITTER_SIZES = [760, 380]
DELETE_FLUSH_INTERVAL_MS = 120


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.settings = QSettings(SETTINGS_ORGANIZATION, SETTINGS_APPLICATION)

        self.auth = None
        self.client = None
        self.sync_manager = None
        self.repositories = []
        self._repos_by_name = {}
        self.load_worker = None
        self.delete_worker = None
        self._load_cancelled = False
        self._data_ready = False
        self._busy = False
        self._pending_deleted = []
        self._shortcut_groups = {}
        self._data_action_list = []

        self._delete_flush_timer = QTimer(self)
        self._delete_flush_timer.setSingleShot(True)
        self._delete_flush_timer.setInterval(DELETE_FLUSH_INTERVAL_MS)
        self._delete_flush_timer.timeout.connect(self._flush_deleted_rows)

        self.setWindowTitle(ConfigManager.APP_FULL_NAME)
        self.setMinimumSize(900, 600)

        self.setup_ui()
        self.setup_menu()
        self.restore_ui_state()
        self.center_on_screen()

        self._initialize_timer = QTimer(self)
        self._initialize_timer.setSingleShot(True)
        self._initialize_timer.setInterval(60)
        self._initialize_timer.timeout.connect(self.initialize)
        self._initialize_timer.start()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(12, 12, 12, 8)
        layout.setSpacing(10)

        self.header = self.create_header()
        layout.addWidget(self.header)

        self.stack = QStackedWidget()
        self.loading_page = LoadingPage()
        self.loading_page.retry_requested.connect(self.initialize)
        self.loading_page.settings_requested.connect(self.open_setup)
        self.loading_page.cancel_requested.connect(self.cancel_loading)
        self.stack.addWidget(self.loading_page)
        self.stack.addWidget(self.create_content())
        self.stack.currentChanged.connect(self._on_page_changed)
        layout.addWidget(self.stack, 1)

        self.setup_status_bar()

    def _on_page_changed(self, index: int):
        if index == 1 and self.settings.value("window/splitter") is None:
            self.splitter.setSizes(DEFAULT_SPLITTER_SIZES)

    def create_header(self) -> QWidget:
        frame = QFrame()
        frame.setObjectName("card")

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        titles = QVBoxLayout()
        titles.setContentsMargins(0, 0, 0, 0)
        titles.setSpacing(2)

        title = QLabel(ConfigManager.APP_FULL_NAME)
        title.setObjectName("titleLabel")
        subtitle = QLabel("Forgejo repository synchronization")
        subtitle.setObjectName("subtitleLabel")
        titles.addWidget(title)
        titles.addWidget(subtitle)

        layout.addLayout(titles)
        layout.addStretch()

        status_box = QHBoxLayout()
        status_box.setContentsMargins(0, 0, 0, 0)
        status_box.setSpacing(8)

        self.status_dot = QLabel("")
        self.status_dot.setFixedSize(8, 8)
        self._set_connection_state(False)
        status_box.addWidget(self.status_dot)

        self.user_link = QLabel("Not connected")
        self.user_link.setObjectName("linkLabel")
        self.user_link.setCursor(Qt.PointingHandCursor)
        self.user_link.setToolTip("Show account information")
        self.user_link.mousePressEvent = self.on_user_click
        status_box.addWidget(self.user_link)

        separator = QLabel("|")
        separator.setStyleSheet(f"QLabel {{ color: {ModernDarkTheme.BORDER_STRONG}; }}")
        status_box.addWidget(separator)

        self.server_link = QLabel("")
        self.server_link.setObjectName("linkLabel")
        self.server_link.setCursor(Qt.PointingHandCursor)
        self.server_link.setToolTip("Open the server in the default browser")
        self.server_link.mousePressEvent = self.on_server_click
        status_box.addWidget(self.server_link)

        layout.addLayout(status_box)
        return frame

    def _set_connection_state(self, online: bool):
        color = ModernDarkTheme.SUCCESS_COLOR if online else ModernDarkTheme.ERROR_COLOR
        self.status_dot.setStyleSheet(
            f"QLabel {{ background-color: {color}; border-radius: 4px; }}"
        )

    def create_content(self) -> QWidget:
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(10)

        self.repo_table = RepoTable()
        self.repo_table.repo_double_clicked.connect(self.on_repo_double_click)
        self.repo_table.sync_selected.connect(self.sync_selected)
        self.repo_table.reclone_selected.connect(self.reclone_selected)
        self.repo_table.open_folder_selected.connect(self.open_local_folder)
        self.repo_table.open_browser_selected.connect(self.open_in_browser)
        self.repo_table.delete_selected.connect(self.delete_local_repositories)
        self.repo_table.open_repos_root.connect(self.open_repos_root)
        self.repo_table.refresh_requested.connect(self.refresh_repositories)
        self.repo_table.selection_changed.connect(self.on_selection_changed)
        self.repo_table.stats_changed.connect(self.on_stats_changed)

        self.details_panel = DetailsPanel()
        self.details_panel.open_folder_requested.connect(self.open_local_folder)
        self.details_panel.open_browser_requested.connect(self.open_in_browser)
        self.details_panel.sync_requested.connect(lambda repo: self.sync_selected([repo]))
        self.details_panel.delete_requested.connect(
            lambda repo: self.delete_local_repositories([repo]))

        self.splitter.addWidget(self.repo_table)
        self.splitter.addWidget(self.details_panel)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        self.splitter.setSizes(DEFAULT_SPLITTER_SIZES)

        layout.addWidget(self.splitter, 1)
        layout.addWidget(self.create_action_bar())
        return content

    def create_action_bar(self) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.sync_btn = make_button(
            "Sync All", "primary",
            tooltip="Clone missing repositories and pull updates for the existing ones"
        )
        self.sync_btn.clicked.connect(self.sync_all)

        self.update_btn = make_button(
            "Update Only",
            tooltip="Pull updates for the already cloned repositories only"
        )
        self.update_btn.clicked.connect(self.update_only)

        self.reclone_btn = make_button(
            "Re-clone All",
            tooltip="Delete every local copy and clone it again from the server"
        )
        self.reclone_btn.clicked.connect(self.reclone_all)

        self.delete_all_btn = make_button(
            "Delete All", "danger",
            tooltip="Delete all local repository copies"
        )
        self.delete_all_btn.clicked.connect(self.delete_all_repositories)

        self.exit_btn = make_button(
            "Exit", "ghost", tooltip="Close the application (Ctrl+Q)"
        )
        self.exit_btn.clicked.connect(self.close)

        layout.addWidget(self.sync_btn)
        layout.addWidget(self.update_btn)
        layout.addWidget(self.reclone_btn)
        layout.addWidget(self.delete_all_btn)
        layout.addStretch()
        layout.addWidget(self.exit_btn)

        for button in (self.sync_btn, self.update_btn, self.reclone_btn, self.delete_all_btn):
            button.setEnabled(False)

        return widget

    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.status_bar.setSizeGripEnabled(True)
        self.setStatusBar(self.status_bar)

        self.status_message = QLabel("Ready")
        self.status_bar.addWidget(self.status_message, 1)

        self.task_progress = TaskProgressWidget()
        self.task_progress.cancel_requested.connect(self.cancel_running_task)
        self.status_bar.addPermanentWidget(self.task_progress)

        self.stats_widget = StatsWidget()
        self.stats_widget.local_link_clicked.connect(self.open_repos_root)
        self.status_bar.addPermanentWidget(self.stats_widget)

    def setup_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("&File")
        self._add_action(file_menu, "File", "&Refresh Repositories", "F5",
                         self.refresh_repositories,
                         tooltip="Reload the repository list from the server")
        file_menu.addSeparator()
        self._add_action(file_menu, "File", "&Sync All", "Ctrl+Shift+S", self.sync_all,
                         data_action=True)
        self._add_action(file_menu, "File", "&Update Only", "Ctrl+Shift+U", self.update_only,
                         data_action=True)
        self._add_action(file_menu, "File", "Re-&clone All", "Ctrl+Shift+R", self.reclone_all,
                         data_action=True)
        self._add_action(file_menu, "File", "&Delete All Local Repositories", "Ctrl+Shift+D",
                         self.delete_all_repositories, data_action=True)
        file_menu.addSeparator()
        self._add_action(file_menu, "File", "Create Desktop Entry...", None,
                         self.create_desktop_entry)
        file_menu.addSeparator()
        self._add_action(file_menu, "File", "E&xit", "Ctrl+Q", self.close)

        edit_menu = menubar.addMenu("&Edit")
        self._add_action(edit_menu, "Edit", "&Focus Search", "Ctrl+F",
                         lambda: self.repo_table.focus_search())
        self._add_action(edit_menu, "Edit", "Select &All Rows", "Ctrl+A",
                         lambda: self.repo_table.select_all_rows())
        self._add_action(edit_menu, "Edit", "&Clear Selection", "Ctrl+Shift+A",
                         lambda: self.repo_table.clear_selection())

        view_menu = menubar.addMenu("&View")
        self.header_action = self._add_action(
            view_menu, "View", "Header &Bar", "Ctrl+H", self.toggle_header,
            checkable=True, checked=True
        )
        self.details_action = self._add_action(
            view_menu, "View", "&Details Panel", "Ctrl+D", self.toggle_details_panel,
            checkable=True, checked=True
        )
        self.stats_action = self._add_action(
            view_menu, "View", "&Statistics Bar", "Ctrl+B", self.toggle_stats_bar,
            checkable=True, checked=True
        )
        view_menu.addSeparator()
        self._add_action(view_menu, "View", "&Reset Layout", None, self.reset_layout)

        tools_menu = menubar.addMenu("&Tools")
        self._add_action(tools_menu, "Tools", "&Settings", "Ctrl+,", self.open_setup)
        self._add_action(tools_menu, "Tools", "&Open Repositories Folder", "Ctrl+Shift+O",
                         self.open_repos_root)

        help_menu = menubar.addMenu("&Help")
        self._add_action(help_menu, "Help", "&Help", "F1", self.show_help)
        self._add_action(help_menu, "Help", "&Keyboard Shortcuts", "Ctrl+/",
                         self.show_shortcuts_dialog)
        help_menu.addSeparator()
        self._add_action(help_menu, "Help", "&About", "Ctrl+Alt+A", self.show_about)

    def _add_action(self, menu, group: str, text: str, shortcut, handler,
                    checkable: bool = False, checked: bool = False,
                    tooltip: str = None, data_action: bool = False) -> QAction:
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        if checkable:
            action.setCheckable(True)
            action.setChecked(checked)
        if tooltip:
            action.setToolTip(tooltip)
        if handler is not None:
            action.triggered.connect(handler)
        menu.addAction(action)
        if data_action:
            self._data_action_list.append(action)
        if shortcut:
            self._shortcut_groups.setdefault(group, []).append(
                (shortcut, text.replace("&", ""))
            )
        return action

    def toggle_header(self, visible: bool):
        self.header.setVisible(visible)

    def toggle_details_panel(self, visible: bool):
        self.details_panel.setVisible(visible)
        if not visible:
            self.details_panel.clear()

    def toggle_stats_bar(self, visible: bool):
        self.stats_widget.setVisible(visible)

    def reset_layout(self):
        for action, widget in (
                (self.header_action, self.header),
                (self.details_action, self.details_panel),
                (self.stats_action, self.stats_widget)):
            action.setChecked(True)
            widget.setVisible(True)
        self.splitter.setSizes(DEFAULT_SPLITTER_SIZES)

    def restore_ui_state(self):
        geometry = self.settings.value("window/geometry")
        if geometry is not None:
            self.restoreGeometry(geometry)
        else:
            self.resize(1180, 760)

        sizes = self.settings.value("window/splitter")
        if sizes:
            try:
                self.splitter.setSizes([int(value) for value in sizes])
            except (TypeError, ValueError):
                self.splitter.setSizes(DEFAULT_SPLITTER_SIZES)

        panels = (
            ("panels/header", self.header_action, self.header),
            ("panels/details", self.details_action, self.details_panel),
            ("panels/stats", self.stats_action, self.stats_widget),
        )
        for key, action, widget in panels:
            visible = self.settings.value(key, True, type=bool)
            action.setChecked(visible)
            widget.setVisible(visible)

    def save_ui_state(self):
        self.settings.setValue("window/geometry", self.saveGeometry())
        self.settings.setValue("window/splitter", self.splitter.sizes())
        self.settings.setValue("panels/header", self.header_action.isChecked())
        self.settings.setValue("panels/details", self.details_action.isChecked())
        self.settings.setValue("panels/stats", self.stats_action.isChecked())

    def center_on_screen(self):
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(available.center())
        self.move(frame.topLeft())

    def initialize(self):
        config = self.config_manager.load()
        if config and config.get("token"):
            self.start_loading(config)
            return
        self.stack.setCurrentIndex(0)
        self.loading_page.show_idle()
        self._data_ready = False
        self._refresh_action_state()
        QTimer.singleShot(0, self.open_setup)

    def refresh_repositories(self):
        if self._busy:
            return
        config = self.config_manager.load()
        if not config or not config.get("token"):
            self.open_setup()
            return
        self.start_loading(config)

    def start_loading(self, config):
        if self.load_worker is not None and self.load_worker.isRunning():
            return
        self._load_cancelled = False
        self.stack.setCurrentIndex(0)
        self.loading_page.start_loading("Connecting to Forgejo...")
        self.status_message.setText("Loading repositories...")
        self.load_worker = LoadWorker(config, self)
        self.load_worker.progress.connect(self.on_load_progress)
        self.load_worker.finished_signal.connect(self.on_load_finished)
        self.load_worker.error.connect(self.on_load_error)
        self.load_worker.start()

    def on_load_progress(self, message: str, percent: int):
        self.loading_page.set_progress(message, percent)

    def on_load_finished(self, auth, client, repositories):
        self.load_worker = None
        if self._load_cancelled:
            self._load_cancelled = False
            return

        self.auth = auth
        self.client = client
        self.repositories = repositories
        self._repos_by_name = {repo.get('name'): repo for repo in repositories}
        self.sync_manager = GUISyncManager(auth)
        self.details_panel.set_repositories_root(self.sync_manager.repos_dir)

        self.user_link.setText(f"@{auth.username}")
        self.server_link.setText(auth.server_url)
        self._set_connection_state(True)

        self.repo_table.set_repositories(self.repositories)
        self.stack.setCurrentIndex(1)
        self._data_ready = True
        self._busy = False
        self._refresh_action_state()
        self.status_message.setText(
            f"Loaded {len(self.repositories)} repositories from {auth.server_url}"
        )

    def on_load_error(self, message: str):
        self.load_worker = None
        if self._load_cancelled:
            self._load_cancelled = False
            return
        self._set_connection_state(False)
        self.stack.setCurrentIndex(0)
        self.loading_page.show_error(message)
        self._data_ready = False
        self._refresh_action_state()
        self.status_message.setText("Failed to load repositories")

    def cancel_loading(self):
        if self.load_worker is None or not self.load_worker.isRunning():
            return
        self._load_cancelled = True
        self.load_worker.stop()
        self.loading_page.show_cancelled()
        self.status_message.setText("Loading cancelled")

    def _refresh_action_state(self):
        enabled = self._data_ready and not self._busy
        for button in (self.sync_btn, self.update_btn, self.reclone_btn, self.delete_all_btn):
            button.setEnabled(enabled)
        self.repo_table.set_busy(self._busy)
        self.details_panel.set_busy(self._busy)
        for action in self._data_action_list:
            action.setEnabled(enabled)

    def on_selection_changed(self, repository):
        self.details_panel.set_repository(repository)

    def on_stats_changed(self, total: int, private_count: int, local_count: int):
        self.stats_widget.set_stats(total, private_count, local_count)

    def on_user_click(self, event):
        if not self.auth:
            return
        UserInfoDialog(self.auth, self.repositories, self).exec_()

    def on_server_click(self, event):
        if self.auth and self.auth.server_url:
            webbrowser.open(self.auth.server_url)

    def on_repo_double_click(self, repository: dict):
        RepositoryDetailsDialog(repository, self).exec_()

    def open_in_browser(self, url: str):
        if url:
            webbrowser.open(url)

    def open_local_folder(self, repo_name: str):
        if not self.sync_manager or not repo_name:
            return
        repo_path = self.sync_manager.repos_dir / repo_name
        if not repo_path.exists():
            QMessageBox.warning(self, "Not Found", f"Local folder not found: {repo_name}")
            return
        self._open_path(repo_path)

    def open_repos_root(self):
        if not self.sync_manager:
            return
        repo_path = self.sync_manager.repos_dir
        if not repo_path.exists():
            QMessageBox.warning(self, "Not Found", f"Repositories folder not found: {repo_path}")
            return
        self._open_path(repo_path)

    def _open_path(self, path):
        try:
            if os.name == 'nt':
                os.startfile(str(path))
            else:
                subprocess.run(['xdg-open', str(path)], check=False)
        except Exception as error:
            QMessageBox.warning(self, "Error", f"Cannot open the folder: {error}")

    def sync_all(self):
        if not self.sync_manager or not self.repositories:
            return
        self.sync_selected(self.repositories)

    def update_only(self):
        if not self.sync_manager or not self.repositories:
            return
        repos_to_update = [
            repo for repo in self.repositories if repo.get('local_exists', False)
        ]
        if not repos_to_update:
            QMessageBox.information(self, "Update Only",
                                    "There are no local repositories to update.")
            return
        self.sync_selected(repos_to_update)

    def sync_selected(self, repositories: list):
        if not repositories or not self.sync_manager:
            return
        dialog = SyncDialog(self.sync_manager, repositories, "sync", self)
        dialog.repo_status_updated.connect(self.update_repo_status_in_table)
        dialog.exec_()
        self.repo_table.apply_filters()

    def reclone_selected(self, repositories: list):
        if not repositories or not self.sync_manager:
            return
        reply = QMessageBox.question(
            self,
            "Confirm Re-clone",
            f"Re-clone {len(repositories)} repositories?\n\n"
            "The local copies are deleted and cloned again from the server.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return
        dialog = SyncDialog(self.sync_manager, repositories, "reclone", self)
        dialog.repo_status_updated.connect(self.update_repo_status_in_table)
        dialog.exec_()
        self.repo_table.apply_filters()

    def reclone_all(self):
        if not self.repositories or not self.sync_manager:
            return
        reply = QMessageBox.question(
            self,
            "Confirm Re-clone All",
            f"Re-clone all {len(self.repositories)} repositories?\n\n"
            "Every local copy is deleted and cloned again. Unpushed changes are lost.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return
        self.reclone_selected(self.repositories)

    def update_repo_status_in_table(self, repo_name: str, local_exists: bool):
        repository = self._repos_by_name.get(repo_name)
        if repository is not None:
            repository['local_exists'] = local_exists
        self.repo_table.update_repo_status(repo_name, local_exists)

    def delete_local_repositories(self, repositories: list):
        if not self.sync_manager:
            return
        local_repos = [repo for repo in repositories if repo.get('local_exists', False)]
        if not local_repos:
            QMessageBox.information(self, "Delete",
                                    "The selection has no local copies to delete.")
            return
        dialog = DeleteConfirmationDialog(
            len(local_repos),
            str(self.sync_manager.repos_dir),
            format_size(sum(repo.get('size', 0) for repo in local_repos)),
            self
        )
        if dialog.exec_() != DeleteConfirmationDialog.Accepted:
            return
        self.start_delete([repo.get('name', '') for repo in local_repos])

    def delete_all_repositories(self):
        if not self.sync_manager or not self.repositories:
            return
        local_repos = [
            repo for repo in self.repositories if repo.get('local_exists', False)
        ]
        if not local_repos:
            QMessageBox.information(self, "Delete All",
                                    "There are no local repositories to delete.")
            return
        dialog = DeleteConfirmationDialog(
            len(local_repos),
            str(self.sync_manager.repos_dir),
            format_size(sum(repo.get('size', 0) for repo in local_repos)),
            self
        )
        if dialog.exec_() != DeleteConfirmationDialog.Accepted:
            return
        self.start_delete([repo.get('name', '') for repo in local_repos])

    def start_delete(self, names: list):
        names = [name for name in names if name]
        if not names or not self.sync_manager:
            return
        if self.delete_worker is not None and self.delete_worker.isRunning():
            return

        self._busy = True
        self._pending_deleted = []
        self._refresh_action_state()
        self.task_progress.start(f"Deleting {len(names)} repositories", len(names))
        self.status_message.setText("Deleting local repository copies...")

        self.delete_worker = DeleteWorker(self.sync_manager.repos_dir, names, self)
        self.delete_worker.progress.connect(self.on_delete_progress)
        self.delete_worker.finished_signal.connect(self.on_delete_finished)
        self.delete_worker.start()

    def on_delete_progress(self, done: int, total: int, repo_name: str, status: str):
        self.task_progress.set_progress(done, total, f"Deleting {repo_name}")
        if status in ("DELETED", "MISSING"):
            repository = self._repos_by_name.get(repo_name)
            if repository is not None:
                repository['local_exists'] = False
            self._pending_deleted.append(repo_name)
            if not self._delete_flush_timer.isActive():
                self._delete_flush_timer.start()

    def _flush_deleted_rows(self):
        pending, self._pending_deleted = self._pending_deleted, []
        for name in pending:
            self.repo_table.refresh_row(name)

    def on_delete_finished(self, results: dict):
        self.delete_worker = None
        self._flush_deleted_rows()
        self._busy = False
        self._refresh_action_state()
        self.repo_table.apply_filters()
        self.details_panel.set_repository(None)
        self.task_progress.stop()

        parts = [f"deleted {results.get('deleted', 0)}"]
        if results.get('missing'):
            parts.append(f"missing {results['missing']}")
        if results.get('failed'):
            parts.append(f"failed {results['failed']}")
        if results.get('cancelled'):
            parts.append("cancelled")
        self.status_message.setText("Deletion finished: " + ", ".join(parts))

    def cancel_running_task(self):
        if self.delete_worker is not None and self.delete_worker.isRunning():
            self.task_progress.mark_cancelling()
            self.delete_worker.stop()
            return
        self.cancel_loading()

    def open_setup(self):
        dialog = SetupDialog(self.config_manager, self)
        if dialog.exec_():
            self.initialize()
            return True
        if self.stack.currentIndex() == 0:
            self.loading_page.show_idle()
            self.status_message.setText("Connection is not configured")
        return False

    def create_desktop_entry(self):
        from ui.dialogs.desktop_entry_dialog import DesktopEntryDialog
        DesktopEntryDialog(self).exec_()

    def show_help(self):
        HelpDialog(self).exec_()

    def show_shortcuts_dialog(self):
        groups = [(group, entries) for group, entries in self._shortcut_groups.items()]
        ShortcutsDialog(groups, self).exec_()

    def show_about(self):
        AboutDialog(self).exec_()

    def shutdown(self):
        self._stop_threads()
        self.save_ui_state()

    def _stop_threads(self):
        if self.load_worker is not None and self.load_worker.isRunning():
            self.load_worker.stop()
            self.load_worker.wait(3000)
        if self.delete_worker is not None and self.delete_worker.isRunning():
            self.delete_worker.stop()
            self.delete_worker.wait(5000)
        for dialog in self.findChildren(QDialog):
            worker = getattr(dialog, "worker", None)
            if worker is not None and worker.isRunning():
                worker.stop()
                worker.wait(5000)
            test_worker = getattr(dialog, "test_worker", None)
            if test_worker is not None and test_worker.isRunning():
                test_worker.wait(3000)

    def closeEvent(self, event):
        if self._initialize_timer.isActive():
            self._initialize_timer.stop()

        if self.delete_worker is not None and self.delete_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Deletion is running",
                "A deletion is still in progress. Stop it and exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                event.ignore()
                return
            self.delete_worker.stop()
            self.delete_worker.wait(5000)

        if self.load_worker is not None and self.load_worker.isRunning():
            self.load_worker.stop()
            self.load_worker.wait(3000)

        self.save_ui_state()
        event.accept()
