# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from forgejo_sync_manager_core.core.auth import ForgejoAuth
from forgejo_sync_manager_core.core.api_client import ForgejoAPIClient
from forgejo_sync_manager_core.core.sync_manager_gui import GUISyncManager
from PyQt5.QtCore import QThread, pyqtSignal


class LoadWorker(QThread):
    progress = pyqtSignal(str, int)
    finished_signal = pyqtSignal(object, object, list)
    error = pyqtSignal(str)

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self._is_running = True

    def run(self):
        try:
            self.progress.emit("Connecting to Forgejo...", 15)

            auth = ForgejoAuth(
                token=self.config.get("token"),
                server_url=self.config.get("server_url"),
                username=self.config.get("username")
            )
            client = ForgejoAPIClient(auth)

            if not self._is_running:
                return

            self.progress.emit("Reading the account profile...", 35)
            user_info = client.get_user_info()
            auth.username = user_info.get('login', '')

            if not self._is_running:
                return

            self.progress.emit("Downloading the repository list...", 55)
            repositories = client.get_user_repos()

            if not self._is_running:
                return

            self.progress.emit("Preparing the local sync manager...", 75)
            sync_manager = GUISyncManager(auth)

            self.progress.emit("Checking local copies...", 85)
            total = len(repositories)
            for index, repo in enumerate(repositories, 1):
                if not self._is_running:
                    return
                repo_name = repo.get('name', '')
                repo_path = sync_manager.repos_dir / repo_name
                repo['local_exists'] = repo_path.exists() and (repo_path / '.git').exists()
                if total and index % 25 == 0:
                    percent = 85 + int(15 * index / total)
                    self.progress.emit(
                        f"Checking local copies... {index}/{total}", min(percent, 99)
                    )

            self.progress.emit("Ready", 100)
            self.finished_signal.emit(auth, client, repositories)

        except Exception as error:
            if self._is_running:
                self.error.emit(str(error))

    def stop(self):
        self._is_running = False
