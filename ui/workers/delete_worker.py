# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import shutil
from pathlib import Path
from typing import List, Optional

from PyQt5.QtCore import QThread, pyqtSignal


class DeleteWorker(QThread):
    progress = pyqtSignal(int, int, str, str)
    finished_signal = pyqtSignal(dict)

    def __init__(self, repos_dir: Path, names: List[str], parent=None):
        super().__init__(parent)
        self.repos_dir = Path(repos_dir)
        self.names = list(names)
        self._is_running = True

    def run(self):
        results = {"deleted": 0, "missing": 0, "failed": 0, "cancelled": False,
                   "total": len(self.names)}
        total = len(self.names)

        for index, name in enumerate(self.names, 1):
            if not self._is_running:
                results["cancelled"] = True
                break

            path = self._resolve_target(name)
            if path is None:
                results["failed"] += 1
                self.progress.emit(index, total, name, "REJECTED")
                continue

            try:
                if not path.exists() and not path.is_symlink():
                    results["missing"] += 1
                    self.progress.emit(index, total, name, "MISSING")
                    continue
                self._remove(path)
                results["deleted"] += 1
                self.progress.emit(index, total, name, "DELETED")
            except OSError:
                results["failed"] += 1
                self.progress.emit(index, total, name, "FAILED")

        self.finished_signal.emit(results)

    def _resolve_target(self, name: str) -> Optional[Path]:
        if not name or name in (".", ".."):
            return None
        if "/" in name or "\\" in name:
            return None
        try:
            root = self.repos_dir.resolve()
            target = (root / name).resolve()
        except OSError:
            return None
        if target.parent != root:
            return None
        return target

    @staticmethod
    def _remove(path: Path):
        if path.is_symlink() or path.is_file():
            path.unlink()
            return
        shutil.rmtree(path)

    def stop(self):
        self._is_running = False
