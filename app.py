# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import sys
from pathlib import Path

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon

sys.path.insert(0, str(Path(__file__).parent))

from ui.main_window import MainWindow
from ui.paths import app_icon_path
from ui.theme import ModernDarkTheme


def main():
    app = QApplication(sys.argv)
    ModernDarkTheme.apply(app)

    icon_path = app_icon_path()
    if icon_path:
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    exit_code = app.exec_()
    window.shutdown()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
