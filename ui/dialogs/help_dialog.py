# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from ui.dialogs.document_dialog import (
    DocumentDialog, bullets, heading, numbered, page, paragraph, table, title
)


def build_help_document() -> str:
    body = [
        title("Forgejo Sync Manager", "Desktop application for batch synchronization "
                                      "of Forgejo repositories"),
        heading("Overview"),
        paragraph(
            "The application reads the repository list of a Forgejo account through the "
            "REST API and keeps local clones under a single working directory. Every "
            "operation runs through Git: cloning a missing repository, pulling updates "
            "into an existing clone, or deleting and cloning a repository again."
        ),
        table(
            [
                ["Repository list", "Read from the API endpoint /api/v1/user/repos with "
                                    "pagination, 50 entries per page"],
                ["Git credentials", "The personal access token is embedded in the clone URL "
                                    "for the duration of the Git command only"],
                ["Local copies", "~/forgejo-sync-manager/<user>/repositories/<repo>"],
                ["Configuration", "~/forgejo-sync-manager/config.json"],
            ],
            headers=["Item", "Location and behavior"],
        ),
        heading("Connection setup"),
        numbered([
            "Open **Tools -> Settings** or start the application without a saved "
            "configuration to reach the setup dialog.",
            "Enter the server URL, for example `http://localhost:3000`.",
            "Enter a personal access token. The token needs the `read:repository` and "
            "`read:user` scopes.",
            "Press **Save and Continue**. The connection is verified before the "
            "configuration is written; the repository list is loaded immediately after.",
        ]),
        paragraph(
            "The configuration file holds the token in plain text. Restrict the file "
            "permissions if other users share the machine."
        ),
        heading("Repository list"),
        table(
            [
                ["#", "Position in the current view"],
                ["Repository", "Repository name; the full name is shown in the tooltip"],
                ["Type", "Private or Public, taken from the API"],
                ["Size", "Size reported by the server, converted from kilobytes"],
                ["Status", "Local when a clone with a .git directory exists on the disk, "
                           "otherwise Remote"],
            ],
            headers=["Column", "Meaning"],
        ),
        bullets([
            "The search field filters by repository name, case-insensitive, after a "
            "short typing delay.",
            "The filter selector restricts the view to Public, Private, Forks, Local or "
            "Remote repositories.",
            "Multi-selection with `Ctrl` and `Shift` enables batch operations from the "
            "context menu.",
            "The right panel shows the details of the single selected repository and "
            "offers direct actions for it.",
            "The status bar keeps the totals for the account: all repositories, private "
            "ones and local copies. Click the local counter to open the repositories "
            "folder.",
        ]),
        heading("Operations"),
        table(
            [
                ["Sync All", "Clones every missing repository and pulls updates into "
                             "every existing clone"],
                ["Update Only", "Pulls updates into the existing clones; nothing is cloned"],
                ["Re-clone All", "Deletes every local copy and clones it again"],
                ["Delete All", "Deletes every local copy; the server is not modified"],
                ["Sync (context menu)", "Sync for the selected repositories"],
                ["Re-clone (context menu)", "Re-clone for the selected repositories"],
                ["Delete Local (context menu)", "Deletes the local copies of the selected "
                                                "repositories"],
            ],
            headers=["Command", "Behavior"],
        ),
        paragraph(
            "Synchronization reports progress per repository and writes a timestamped "
            "log line for every repository. Closing the dialog stops the queue after the "
            "repository that is currently being processed."
        ),
        heading("Deletion"),
        paragraph(
            "Deletion runs in a background thread, so the window stays responsive while "
            "folders are removed. Progress and a cancel button are shown in the status "
            "bar; the table is refreshed once the queue finishes. Repository names are "
            "resolved against the repositories folder and paths outside it are refused."
        ),
        paragraph(
            "Deletion is not reversible. Commits that were never pushed exist only in the "
            "local folder and disappear with it."
        ),
        heading("Layout"),
        bullets([
            "**View -> Details Panel** (`Ctrl+D`) shows or hides the repository details "
            "panel.",
            "**View -> Statistics Bar** (`Ctrl+B`) shows or hides the counters in the "
            "status bar.",
            "**View -> Header Bar** (`Ctrl+H`) shows or hides the header with the account "
            "status.",
            "**View -> Reset Layout** restores the default panel visibility and widths.",
            "Splitter handles are draggable; the table never collapses to zero width.",
            "Window geometry, splitter position and panel visibility are restored on the "
            "next start.",
        ]),
        heading("Keyboard shortcuts"),
        paragraph(
            "The complete list with all registered combinations is available in "
            "**Help -> Keyboard Shortcuts** (`Ctrl+/`)."
        ),
        heading("Troubleshooting"),
        bullets([
            "**Connection failed** - check the server URL, the token scopes and the "
            "network path to the server.",
            "**Failed repositories in the log** - run `git clone` manually to see the Git "
            "error; a dirty working tree blocks `git pull`.",
            "**Re-clone reports failures** - a file may be locked by another process, or "
            "the folder permissions may deny removal.",
            "**Empty list** - the account owns no repositories, or the token belongs to a "
            "user without read access to them.",
        ]),
        heading("Data safety"),
        bullets([
            "The application never writes to the Forgejo server; all operations are local.",
            "Only folders inside the repositories directory are deleted.",
            "The configuration file is never removed by the application.",
            "Use **File -> Create Desktop Entry** to add the application to the menu or "
            "the desktop.",
        ]),
    ]
    return page("".join(body))


class HelpDialog(DocumentDialog):
    def __init__(self, parent=None):
        super().__init__("Help", build_help_document(), parent, width=840, height=700)
