# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from ui.dialogs.document_dialog import (
    DocumentDialog, heading, muted, page, table, title
)

INTRO = ("Press Ctrl+/ to reopen this window. All combinations below are registered "
         "in the menu bar and work while the main window has focus.")


def build_shortcuts_document(groups) -> str:
    body = [
        title("Keyboard Shortcuts", INTRO),
    ]

    if not groups:
        body.append(muted("No shortcuts are registered."))
        return page("".join(body))

    for group, entries in groups:
        rows = [["`" + str(shortcut) + "`", description]
                for shortcut, description in entries]
        body.append(heading(group))
        body.append(table(rows, headers=["Shortcut", "Action"]))

    return page("".join(body))


class ShortcutsDialog(DocumentDialog):
    def __init__(self, groups, parent=None):
        super().__init__("Keyboard Shortcuts", build_shortcuts_document(groups),
                         parent, width=720, height=620)
