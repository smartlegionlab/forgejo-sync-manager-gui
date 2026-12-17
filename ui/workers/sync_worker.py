# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from typing import List

from PyQt5.QtCore import QThread, pyqtSignal

from forgejo_sync_manager_core.core.sync_manager_gui import GUISyncManager


class SyncWorker(QThread):
    progress = pyqtSignal(int, int, str, str)
    finished_signal = pyqtSignal(dict)

    def __init__(self, sync_manager: GUISyncManager, repositories: List[dict],
                 operation: str = "sync", parent=None):
        super().__init__(parent)
        self.sync_manager = sync_manager
        self.repositories = repositories
        self.operation = operation
        self._is_running = True

    def run(self):
        results = {"cloned": 0, "updated": 0, "recloned": 0, "failed": 0, "cancelled": False}
        total = len(self.repositories)

        for index, repo in enumerate(self.repositories, 1):
            if not self._is_running:
                results["cancelled"] = True
                break

            repo_name = repo.get('name', 'Unknown')

            try:
                if self.operation == "reclone":
                    status = self.sync_manager.reclone_repository(repo)
                else:
                    status = self.sync_manager.sync_repository(repo)
            except Exception:
                status = "FAILED"

            if status == "CLONED":
                results["cloned"] += 1
            elif status == "UPDATED":
                results["updated"] += 1
            elif status == "RECLONED":
                results["recloned"] += 1
            else:
                results["failed"] += 1

            self.progress.emit(index, total, repo_name, status)

        self.finished_signal.emit(results)

    def stop(self):
        self._is_running = False
