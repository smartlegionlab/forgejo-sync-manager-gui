# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import platform

from PyQt5.QtCore import PYQT_VERSION_STR, QT_VERSION_STR

from forgejo_sync_manager_core.core.config import ConfigManager
from ui.dialogs.document_dialog import (
    DocumentDialog, bullets, heading, page, paragraph, table, title
)
from ui.theme import ModernDarkTheme
from ui.version import __version__

WEBSITE_URL = "https://smartlegionlab.github.io"
REPOSITORY_URL = "https://github.com/smartlegionlab/forgejo-sync-manager-gui"
CORE_URL = "https://github.com/smartlegionlab/forgejo-sync-manager-core"
DISCLAIMER_URL = ("https://github.com/smartlegionlab/forgejo-sync-manager-gui/"
                  "blob/master/DISCLAIMER.md")
LICENSE_URL = ("https://github.com/smartlegionlab/forgejo-sync-manager-gui/"
               "blob/master/LICENSE")


def _link(url: str, text: str) -> str:
    return (f'<a href="{url}" style="color: {ModernDarkTheme.INFO_COLOR};'
            f' text-decoration: none;">{text}</a>')


def build_about_document() -> str:
    body = [
        title(ConfigManager.APP_FULL_NAME, f"Version {__version__}  |  BSD 3-Clause license"),
        paragraph(
            "Desktop GUI application for batch synchronization of Forgejo repositories "
            "to a local machine. The repository list is read from the Forgejo API; "
            "cloning, updating and deletion are performed with Git in the local file "
            "system."
        ),
        heading("Capabilities"),
        bullets([
            "Batch cloning of missing repositories and pulling updates into existing "
            "clones",
            "Re-cloning with removal of the previous local copy",
            "Background deletion of local copies with a progress indicator and "
            "cancellation",
            "Repository list with name search, filtering by type and clone state, and "
            "multi-selection",
            "Details panel for the selected repository with direct actions",
            "Resizable panels with persistent layout between sessions",
            "Persistent connection configuration and restored window geometry",
            "Desktop entry creation on Linux",
        ]),
        heading("Environment"),
        table(
            [
                ["Application", ConfigManager.APP_FULL_NAME],
                ["Interface", f"PyQt5 {PYQT_VERSION_STR} (Qt {QT_VERSION_STR})"],
                ["Python", platform.python_version()],
                ["Platform", f"{platform.system()} {platform.release()}"],
                ["Core library", "forgejo-sync-manager-core"],
            ],
            headers=["Component", "Value"],
        ),
        heading("Links"),
        table(
            [
                ["Website", _link(WEBSITE_URL, "smartlegionlab.github.io")],
                ["Application source", _link(REPOSITORY_URL, "forgejo-sync-manager-gui")],
                ["Core library", _link(CORE_URL, "forgejo-sync-manager-core")],
                ["Disclaimer", _link(DISCLAIMER_URL, "DISCLAIMER.md")],
                ["License", _link(LICENSE_URL, "BSD 3-Clause License")],
            ],
            headers=["Resource", "Address"],
            raw_columns=(1,),
        ),
        heading("Disclaimer"),
        paragraph(
            "The software is provided as is, without warranty of any kind. Local "
            "repository deletion and re-cloning are irreversible operations; commits that "
            "were never pushed are lost. Full terms are available in the disclaimer "
            "document."
        ),
        heading("Author"),
        paragraph("Copyright (c) 2026, Alexander Suvorov. All rights reserved."),
    ]
    return page("".join(body))


class AboutDialog(DocumentDialog):
    def __init__(self, parent=None):
        super().__init__("About", build_about_document(), parent, width=760, height=660)
