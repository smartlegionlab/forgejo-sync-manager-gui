# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtWidgets import (
    QAbstractItemView, QComboBox, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QMenu, QAction, QTableView, QVBoxLayout, QWidget
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QAbstractTableModel, QModelIndex
from PyQt5.QtGui import QBrush, QColor

from ui.theme import ModernDarkTheme
from ui.widgets.buttons import make_button

FILTERS = ["All", "Public", "Private", "Forks", "Local", "Remote"]
SEARCH_DELAY_MS = 150


class RepoTableModel(QAbstractTableModel):
    HEADERS = ["#", "Repository", "Type", "Size", "Status"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._repos = []
        self._color_private = QColor(ModernDarkTheme.WARNING_COLOR)
        self._color_public = QColor(ModernDarkTheme.SUCCESS_COLOR)
        self._color_remote = QColor(ModernDarkTheme.TEXT_MUTED)
        self._color_local = QColor(ModernDarkTheme.SUCCESS_COLOR)

    def set_repositories(self, repos):
        self.beginResetModel()
        self._repos = repos
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self._repos)

    def columnCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self.HEADERS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return self.HEADERS[section]
        return str(section + 1)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        repo = self._repos[index.row()]
        column = index.column()

        if role == Qt.DisplayRole:
            if column == 0:
                return str(index.row() + 1)
            if column == 1:
                return repo.get('name', 'Unknown')
            if column == 2:
                return "Private" if repo.get('private', False) else "Public"
            if column == 3:
                size_mb = repo.get('size', 0) / 1024
                return f"{size_mb:.2f} MB"
            if column == 4:
                return "Local" if repo.get('local_exists', False) else "Remote"

        elif role == Qt.TextAlignmentRole:
            if column in (0, 3):
                return Qt.AlignCenter | Qt.AlignVCenter
            return Qt.AlignLeft | Qt.AlignVCenter

        elif role == Qt.ForegroundRole:
            if column == 2:
                return QBrush(self._color_private if repo.get('private', False)
                              else self._color_public)
            if column == 4:
                return QBrush(self._color_local if repo.get('local_exists', False)
                              else self._color_remote)

        elif role == Qt.ToolTipRole:
            if column == 1:
                return repo.get('full_name') or repo.get('name', '')
            if column == 4:
                return "Cloned locally" if repo.get('local_exists', False) \
                    else "Not cloned yet"

        return None

    def get_repo(self, row):
        if 0 <= row < len(self._repos):
            return self._repos[row]
        return None

    def update_row(self, row):
        if 0 <= row < len(self._repos):
            self.dataChanged.emit(self.index(row, 0),
                                  self.index(row, len(self.HEADERS) - 1))


class RepoTable(QWidget):
    repo_double_clicked = pyqtSignal(dict)
    sync_selected = pyqtSignal(list)
    reclone_selected = pyqtSignal(list)
    delete_selected = pyqtSignal(list)
    open_folder_selected = pyqtSignal(str)
    open_browser_selected = pyqtSignal(str)
    open_repos_root = pyqtSignal()
    refresh_requested = pyqtSignal()
    selection_changed = pyqtSignal(object)
    stats_changed = pyqtSignal(int, int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.repositories = []
        self.filtered_repositories = []
        self._updating = False
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search repositories by name...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(240)
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(SEARCH_DELAY_MS)
        self._search_timer.timeout.connect(self.apply_filters)
        self.search_input.textChanged.connect(lambda _: self._search_timer.start())

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(FILTERS)
        self.filter_combo.setMinimumWidth(120)
        self.filter_combo.currentTextChanged.connect(self.apply_filters)

        self.count_label = QLabel("")
        self.count_label.setObjectName("hintLabel")

        self.refresh_btn = make_button("Refresh", "ghost", min_height=30,
                                       tooltip="Reload the repository list (F5)")
        self.refresh_btn.clicked.connect(self.refresh_requested.emit)

        controls_layout.addWidget(self.search_input, 1)
        controls_layout.addWidget(self.filter_combo)
        controls_layout.addWidget(self.count_label)
        controls_layout.addWidget(self.refresh_btn)

        layout.addWidget(controls)

        self.model = RepoTableModel(self)

        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setWordWrap(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(28)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.doubleClicked.connect(self._on_double_click)
        self.table.setSortingEnabled(False)

        header = self.table.horizontalHeader()
        header.setHighlightSections(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)

        layout.addWidget(self.table, 1)

    def _on_double_click(self, index):
        repo = self.model.get_repo(index.row())
        if repo is not None:
            self.repo_double_clicked.emit(repo)

    def _on_selection_changed(self, selected, deselected):
        repositories = self.get_selected_repositories()
        if len(repositories) == 1:
            self.selection_changed.emit(repositories[0])
        else:
            self.selection_changed.emit(None)

    def set_repositories(self, repositories: list):
        self.repositories = repositories
        self.apply_filters()

    def apply_filters(self):
        if self._updating:
            return
        self._updating = True
        try:
            search_text = self.search_input.text().strip().lower()
            filter_type = self.filter_combo.currentText()

            filtered = []
            for repo in self.repositories:
                if search_text and search_text not in repo.get('name', '').lower():
                    continue
                if filter_type == "Public" and repo.get('private', False):
                    continue
                if filter_type == "Private" and not repo.get('private', False):
                    continue
                if filter_type == "Forks" and not repo.get('fork', False):
                    continue
                if filter_type == "Local" and not repo.get('local_exists', False):
                    continue
                if filter_type == "Remote" and repo.get('local_exists', False):
                    continue
                filtered.append(repo)

            private_count = sum(
                1 for repo in self.repositories if repo.get('private', False)
            )
            local_count = sum(
                1 for repo in self.repositories if repo.get('local_exists', False)
            )

            self.filtered_repositories = filtered
            self.model.set_repositories(filtered)
            self.count_label.setText(f"{len(filtered)} of {len(self.repositories)}")
            self.stats_changed.emit(len(self.repositories), private_count, local_count)
            self.selection_changed.emit(None)
        finally:
            self._updating = False

    def get_selected_repositories(self) -> list:
        selection_model = self.table.selectionModel()
        if selection_model is None:
            return []
        rows = sorted({index.row() for index in selection_model.selectedRows()})
        result = []
        for row in rows:
            repo = self.model.get_repo(row)
            if repo is not None:
                result.append(repo)
        return result

    def update_repo_status(self, repo_name: str, local_exists: bool):
        changed = False
        for repo in self.repositories:
            if repo.get('name') == repo_name:
                repo['local_exists'] = local_exists
                changed = True
        if changed:
            self.refresh_row(repo_name)

    def refresh_row(self, repo_name: str):
        for row, repo in enumerate(self.filtered_repositories):
            if repo.get('name') == repo_name:
                self.model.update_row(row)
                return

    def clear_selection(self):
        self.table.clearSelection()
    def select_all_rows(self):
        self.table.selectAll()

    def focus_search(self):
        self.search_input.setFocus()
        self.search_input.selectAll()

    def set_busy(self, busy: bool):
        self.refresh_btn.setEnabled(not busy)
        self.filter_combo.setEnabled(not busy)

    def show_context_menu(self, position):
        selected = self.get_selected_repositories()
        if not selected:
            return

        menu = QMenu(self.table)

        sync_action = QAction(f"Sync ({len(selected)})", self)
        sync_action.setToolTip("Clone if missing, update if present")
        sync_action.triggered.connect(
            lambda checked=False, repos=selected: self.sync_selected.emit(repos))
        menu.addAction(sync_action)

        reclone_action = QAction(f"Re-clone ({len(selected)})", self)
        reclone_action.setToolTip("Delete the local copy and clone it again")
        reclone_action.triggered.connect(
            lambda checked=False, repos=selected: self.reclone_selected.emit(repos))
        menu.addAction(reclone_action)

        local_repos = [repo for repo in selected if repo.get('local_exists', False)]
        if local_repos:
            delete_action = QAction(f"Delete Local ({len(local_repos)})", self)
            delete_action.setToolTip("Remove the local repository folders")
            delete_action.triggered.connect(
                lambda checked=False, repos=local_repos: self.delete_selected.emit(repos))
            menu.addAction(delete_action)

        menu.addSeparator()

        if len(selected) == 1:
            repo = selected[0]
            repo_name = repo.get('name', 'Unknown')
            repo_url = repo.get('html_url') or repo.get('clone_url') or ''

            if repo.get('local_exists', False):
                open_folder_action = QAction("Open Local Folder", self)
                open_folder_action.setToolTip("Open the repository folder in the file manager")
                open_folder_action.triggered.connect(
                    lambda checked=False, name=repo_name: self.open_folder_selected.emit(name))
                menu.addAction(open_folder_action)

            if repo_url:
                open_browser_action = QAction("Open in Browser", self)
                open_browser_action.setToolTip("Open the repository on the Forgejo web interface")
                open_browser_action.triggered.connect(
                    lambda checked=False, url=repo_url: self.open_browser_selected.emit(url))
                menu.addAction(open_browser_action)

            details_action = QAction("Show Details", self)
            details_action.setToolTip("Open the repository details window")
            details_action.triggered.connect(
                lambda checked=False, item=repo: self.repo_double_clicked.emit(item))
            menu.addAction(details_action)
        else:
            stats_action = QAction(f"{len(selected)} repositories selected", self)
            stats_action.setEnabled(False)
            menu.addAction(stats_action)

        menu.exec_(self.table.viewport().mapToGlobal(position))
