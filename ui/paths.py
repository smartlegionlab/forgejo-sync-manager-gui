# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_ICON_PATH = PROJECT_ROOT / "data" / "images" / "logo.png"


def app_icon_path() -> str:
    return str(APP_ICON_PATH) if APP_ICON_PATH.exists() else ""
