# forgejo-sync-manager-gui <sup>v1.0.9</sup>

---

[![GitHub top language](https://img.shields.io/github/languages/top/smartlegionlab/forgejo-sync-manager-gui)](https://github.com/smartlegionlab/forgejo-sync-manager-gui)
[![GitHub license](https://img.shields.io/github/license/smartlegionlab/forgejo-sync-manager-gui)](https://github.com/smartlegionlab/forgejo-sync-manager-gui/blob/master/LICENSE)
[![GitHub release](https://img.shields.io/github/v/release/smartlegionlab/forgejo-sync-manager-gui)](https://github.com/smartlegionlab/forgejo-sync-manager-gui/)
[![GitHub stars](https://img.shields.io/github/stars/smartlegionlab/forgejo-sync-manager-gui?style=social)](https://github.com/smartlegionlab/forgejo-sync-manager-gui/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/smartlegionlab/forgejo-sync-manager-gui?style=social)](https://github.com/smartlegionlab/forgejo-sync-manager-gui/network/members)

---

Desktop GUI application for batch synchronization of Forgejo repositories to local machine.


---

## Screenshots

![forgejo-sync-manager-gui](https://github.com/smartlegionlab/forgejo-sync-manager-gui/blob/master/data/images/forgejo-sync-manager.png)

---

## Features

- Modern dark theme GUI interface
- Automatic authentication via personal access token
- Batch repository cloning and updating with real-time progress tracking
- Visual repository list with search and filter capabilities
- Full repository recloning option
- Local repository deletion
- Non-blocking repository loading, synchronization and deletion in worker threads
- One-click open in browser or local folder
- Persistent configuration storage
- Multi-repository selection for batch operations
- Resizable details panel and persistent window layout

## Requirements

- Python 3.8+
- Git
- Forgejo server with API access
- PyQt5

## Installation

There are **two independent ways** to use this application:

- **Run from source** — clone the repo, create a virtual environment, launch manually. Nothing is installed system-wide.
- **Install system-wide** — one command creates a menu entry. Desktop shortcut is opt-in.

Choose one. They are not meant to be combined.

### Option 1 — Run from Source (no system install)

Use this if you just want to try the app or run it manually from a folder.

**Requirements:** Python 3.8+, git.

```bash
# 1. Clone the repository
git clone https://github.com/smartlegionlab/forgejo-sync-manager-gui.git
cd forgejo-sync-manager-gui

# 2. Create a virtual environment
python3 -m venv venv

# 3. Activate it
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Launch the app
python app.py
```

To run it again later:

```bash
cd forgejo-sync-manager-gui
source venv/bin/activate
python app.py
```

Nothing is installed system-wide. The app runs from this folder.

### Option 2 — Install System-Wide (recommended)

Use this if you want the app in your application menu.

**Requirements:** Python 3.8+, git, curl, Linux desktop with `.desktop` support.

#### One-command install

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/forgejo-sync-manager-gui/master/install.sh | bash
```

**What the installer does:**

1. Downloads the source code from GitHub.
2. Installs the application to `~/.local/share/forgejo-sync-manager-gui/`.
   No root, no sudo — everything lives inside your home directory.
3. Creates a dedicated Python virtual environment at
   `~/.local/share/forgejo-sync-manager-gui/venv/` and installs dependencies into it.
4. Registers the app in your desktop environment by creating
   `~/.local/share/applications/forgejo-sync-manager-gui.desktop`.
5. Refreshes the desktop database so the menu entry appears without a full re-login on most systems.

**Launch after install:**
- Application menu → **Forgejo Sync Manager**

**Desktop shortcut (opt-in):**

By default, no Desktop shortcut is created. This is intentional — on GNOME
(default on Ubuntu), desktop icons are hidden by default, which would make
a shortcut invisible and confusing.

To also create a Desktop shortcut during install, pass the
`SPM_CREATE_DESKTOP_SHORTCUT=1` environment variable to **bash** — the
second command in the pipeline:

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/forgejo-sync-manager-gui/master/install.sh | SPM_CREATE_DESKTOP_SHORTCUT=1 bash
```

Or export it first, then run the normal installer:

```bash
export SPM_CREATE_DESKTOP_SHORTCUT=1
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/forgejo-sync-manager-gui/master/install.sh | bash
```

> **Note:** Writing `SPM_CREATE_DESKTOP_SHORTCUT=1 curl ... | bash` does
> **not** work — in a shell pipeline, an environment variable prefix applies
> only to the command on the **left** side of the `|`. The variable never
> reaches `bash`, which is on the right side. Pass it to `bash` directly, or
> `export` it beforehand.

**Notes:**
- On GNOME (default on Ubuntu), desktop icons may be hidden by default. Enable Desktop Icons in GNOME Tweaks to see the shortcut.
- The Desktop shortcut may show an **"Unsecured Application Launcher"** warning. Right-click → **Allow Launching** (one-time action).
- If the menu entry does not appear immediately, log out and back in.

#### Alternative — install from a cloned repo

If you already cloned the repository, you can run the installer locally:

```bash
cd forgejo-sync-manager-gui
./install.sh
```

It works the same way. It ignores any local `venv/` and creates its own under `~/.local/share/forgejo-sync-manager-gui/venv/`.

### Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/forgejo-sync-manager-gui/master/uninstall.sh | bash
```

**What the uninstaller removes:**
- `~/.local/share/forgejo-sync-manager-gui/` — the application and its venv
- `~/.local/share/applications/forgejo-sync-manager-gui.desktop` — the menu entry
- `~/Desktop/forgejo-sync-manager-gui.desktop` — the Desktop shortcut (if present)

**What the uninstaller never touches:**
- `~/forgejo-sync-manager/config.json` — your connection settings.
  It is your data. Only you decide what to do with it.

If you want to remove your configuration as well, run after uninstall:

```bash
rm -rf ~/forgejo-sync-manager
```

### Installation Paths

| Item                       | Path                                                                  |
|----------------------------|-----------------------------------------------------------------------|
| Application files          | `~/.local/share/forgejo-sync-manager-gui/`                            |
| Virtual environment        | `~/.local/share/forgejo-sync-manager-gui/venv/`                       |
| Application menu entry     | `~/.local/share/applications/forgejo-sync-manager-gui.desktop`        |
| Desktop shortcut (opt-in)  | `~/Desktop/forgejo-sync-manager-gui.desktop`                          |
| User data (config)         | `~/forgejo-sync-manager/config.json`                                  |

---

## Desktop Integration (Linux)

> **Note:** If you installed the app via `install.sh`, the application menu
> entry is already created automatically. The in-app option described below
> is useful when you run the app manually from a custom location, or when
> you want to add a Desktop shortcut on demand. It is also the recommended
> way for development: it creates a shortcut pointing to the **currently
> running instance** (your working copy), not to a copy under
> `~/.local/share/`.

**Creating Application Shortcuts:**

The application allows you to create desktop entries directly from the menu:

1. **Go to File → Create Desktop Entry**
2. **Choose locations:**
   - ✓ Application Menu (`~/.local/share/applications/`) - adds to system app menu
   - □ Desktop (`~/Desktop/`) - creates shortcut on desktop
3. **Click "Create Entry"**

**What happens:**
- Creates `.desktop` file(s) with proper configuration
- Sets executable permissions automatically
- Uses application icon if available

**After creation:**
- **Application Menu**: Log out and back in (or restart desktop) for entry to appear
- **Desktop shortcut**: May show "Unsecured Application Launcher" warning
  - Right-click on shortcut → "Allow Launching" or "Trust"
  - This is a one-time security confirmation

**Note:** This feature is only available on Linux systems with desktop environments that support `.desktop` files (GNOME, KDE, XFCE, etc.).

---

## Usage

```bash
python app.py
```

## Configuration

On first run, the setup dialog guides through:

1. Server URL (e.g., `http://localhost:3000`)
2. Personal access token with `read:repository` and `read:user` scopes

The connection is verified before the configuration is written. The dialog is also available later from `Tools -> Settings` (`Ctrl+,`).

Configuration is stored in `~/forgejo-sync-manager/config.json`. The file contains the token in plain text and is never modified by the application except when the settings are saved.

## GUI Interface

### Main Window Components

- **Header bar**: Application title, connection indicator, account name (clickable, opens the account window) and server URL (clickable, opens the server in the default browser). Can be hidden from `View -> Header Bar` (`Ctrl+H`).
- **Content stack**: Two pages share the central area. The loading page is shown while the repository list is fetched; the workspace page is shown once the data is available.
- **Loading page**: Step message (`Connecting to Forgejo`, `Reading the account profile`, `Downloading the repository list`, `Checking local copies`) and a determinate progress bar. The `Cancel` button stops the worker; on failure the page reports the error and offers `Retry` and `Settings`.
- **Repository table**: Resizable panel on the left of a splitter. Columns:
  - `#` - position in the current view
  - `Repository` - repository name; the full name is shown in the tooltip
  - `Type` - Public or Private
  - `Size` - size reported by the API, converted from kilobytes
  - `Status` - Local when a clone with a `.git` directory exists on disk, otherwise Remote
- **Search & Filter**: Name search with a 150 ms debounce, filter by Public / Private / Forks / Local / Remote, view counter and a `Refresh` button (`F5`).
- **Details panel**: Right side of the splitter, width adjustable, toggle with `View -> Details Panel` (`Ctrl+D`). Shows the selected repository: type, clone state and fork badges, full name, size, default branch, last update time, local path and description; actions `Open Folder`, `Open in Browser`, `Sync` and `Delete Local` apply to that repository.
- **Action bar**: Buttons below the workspace.
  - `Sync All` - Clone missing repositories and pull updates into the existing clones
  - `Update Only` - Pull updates into the already cloned repositories; nothing is cloned
  - `Re-clone All` - Delete every local copy and clone it again from the server
  - `Delete All` - Delete all local repository copies
  - `Exit` - Close the application (`Ctrl+Q`)
- **Status bar**: Current status message on the left; progress of a running background task with a `Cancel` button; account counters on the right (`Total`, `Private`, `Local`). The `Local` counter opens the repositories folder. The counters can be hidden with `View -> Statistics Bar` (`Ctrl+B`).

The workspace uses a draggable splitter; no panel collapses to zero width. Window geometry, splitter position and panel visibility are stored with `QSettings` and restored on the next start. `View -> Reset Layout` restores the default state.

### Context Menu (Right-click on repository)

- `Sync (N)` - Clone if missing, update if present
- `Re-clone (N)` - Delete the local copy and clone it again
- `Delete Local (N)` - Remove local repository folders (local repositories only)
- `Open Local Folder` - Open the repository folder in the file manager (single selection)
- `Open in Browser` - Open the repository on the Forgejo web interface (single selection)
- `Show Details` - Open the repository details window (single selection)

### Menus

| Menu | Entries |
|------|---------|
| `File` | Refresh Repositories, Sync All, Update Only, Re-clone All, Delete All Local Repositories, Create Desktop Entry, Exit |
| `Edit` | Focus Search, Select All Rows, Clear Selection |
| `View` | Header Bar, Details Panel, Statistics Bar, Reset Layout |
| `Tools` | Settings, Open Repositories Folder |
| `Help` | Help, Keyboard Shortcuts, About |

### Keyboard Shortcuts

| Shortcut       | Action                            |
|----------------|-----------------------------------|
| `F5`           | Refresh Repositories              |
| `Ctrl+Shift+S` | Sync All Repositories             |
| `Ctrl+Shift+U` | Update Only Existing Repositories |
| `Ctrl+Shift+R` | Re-clone All Repositories         |
| `Ctrl+Shift+D` | Delete All Local Repositories     |
| `Ctrl+Q`       | Exit Application                  |
| `Ctrl+F`       | Focus Search                      |
| `Ctrl+A`       | Select All Rows                   |
| `Ctrl+Shift+A` | Clear Selection                   |
| `Ctrl+H`       | Toggle Header Bar                 |
| `Ctrl+D`       | Toggle Details Panel              |
| `Ctrl+B`       | Toggle Statistics Bar             |
| `Ctrl+,`       | Open Settings                     |
| `Ctrl+Shift+O` | Open Repositories Folder          |
| `F1`           | Open Help                         |
| `Ctrl+/`       | Show Keyboard Shortcuts           |
| `Ctrl+Alt+A`   | Show About Dialog                 |

`Help -> Keyboard Shortcuts` is generated from the registered menu actions, so it always lists the active combinations.

### Information Dialogs

- **Click on the account name** - Account window with the server, repository counters and local copy count
- **Click on the server URL** - Opens the Forgejo server in the default browser
- **`Help -> Help`** (`F1`) - Full reference: overview, connection setup, repository table, operations, deletion, layout, troubleshooting, data safety
- **`Help -> About`** - Version, capabilities, environment (Python, PyQt5, Qt, platform, core library), links, disclaimer

## Synchronization Dialog

Any sync operation opens a window with:
- Progress bar and `processed / total` counter
- Current repository name
- Operation log with timestamps and one line per repository
- Summary on completion: cloned, updated, re-cloned, failed, plus a cancellation note
- `Cancel` stops the queue after the repository that is currently being processed

## Deletion

Deletion is confirmed in a dedicated window that lists the number of repositories, the repositories folder and the size reported by the server.

The removal itself runs in a background `QThread`, so the main window stays responsive:
- Progress and a `Cancel` button are shown in the status bar
- Table rows are refreshed in batches of 120 ms instead of one by one
- Every target path is resolved against the repositories folder; names with path separators, `..` or targets outside the folder are refused
- Summary in the status bar: deleted, missing, failed, cancelled

Deletion is not reversible. Commits that were never pushed exist only in the local folder and disappear with it.

## How It Works

1. **Authentication**: Token-based authentication via Forgejo API
2. **Repository Discovery**: Fetches complete repository list with pagination (50 per page)
3. **Sync Operations**: Uses authenticated URLs with embedded token for Git operations
4. **Real-time UI Updates**: Repository status changes immediately after each successful operation
5. **Non-blocking UI**: Repository loading, synchronization and deletion run in worker threads; the interface never waits for the file system or the network

## How It Works

1. **Authentication**: Token-based authentication via Forgejo API
2. **Repository Discovery**: Fetches complete repository list with pagination (50 per page)
3. **Sync Operations**: Uses authenticated URLs with embedded token for Git operations
4. **Real-time UI Updates**: Repository status changes immediately after each successful operation

---

## Ecosystem

This project is part of the [Repository Management Ecosystem](https://smartlegionlab.github.io/ecosystems/repository-management-ecosystem.html) — a family of applications and libraries for GitHub / Forgejo automation: sync, backup, and SSH management.

### Applications

| Application                                                                                              | Description                                                                                 |
|----------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| **[Smart Repository Manager GUI](https://github.com/smartlegionlab/smart-repository-manager-gui)**       | GitHub repository management with visual interface, multi-user support, batch operations    |
| **[Smart Repository Manager CLI](https://github.com/smartlegionlab/smart-repository-manager-cli)**       | GitHub repository management from the command line                                          |
| **[Forgejo Sync Manager GUI](https://github.com/smartlegionlab/forgejo-sync-manager-gui)** (this)        | Desktop GUI for batch synchronization of Forgejo repositories                               |
| **[Forgejo Sync Manager CLI](https://github.com/smartlegionlab/forgejo-sync-manager-cli)**               | Command-line Forgejo sync tool                                                              |
| **[GitHub Repos Backup Tools](https://github.com/smartlegionlab/github-repos-backup-tools)**             | Automated backup of GitHub repositories and GISTs                                           |
| **[GitHub SSH Key Manager](https://github.com/smartlegionlab/github-ssh-key)**                           | Manage GitHub SSH keys from the command line                                                |

### Libraries

| Library                                                                                              | Description                                                       |
|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| **[forgejo-sync-manager-core](https://github.com/smartlegionlab/forgejo-sync-manager-core)**         | Universal core library for Forgejo repository synchronization     |
| **[smart-repository-manager-core](https://github.com/smartlegionlab/smart-repository-manager-core)** | Python library for managing Git repositories with SSH validation  |

### Powered By

This application is built on top of:

| Library                                                                                      | Description                                                   | Version   |
|----------------------------------------------------------------------------------------------|---------------------------------------------------------------|-----------|
| **[forgejo-sync-manager-core](https://github.com/smartlegionlab/forgejo-sync-manager-core)** | Universal core library for Forgejo repository synchronization | v1.0.2    |
| **PyQt5**                                                                                    | Python bindings for Qt5 framework                             | ≥5.15.9   |
| **requests**                                                                                 | HTTP library for Python                                       | ≥2.31.0   |

### Related Projects

| Project                            | Description                                        | Repository                                                                   |
|------------------------------------|----------------------------------------------------|------------------------------------------------------------------------------|
| **forgejo-sync-manager-cli**       | Command-line interface for batch synchronization   | [GitHub](https://github.com/smartlegionlab/forgejo-sync-manager-cli)         |
| **forgejo-sync-manager-core**      | Universal core library                             | [GitHub](https://github.com/smartlegionlab/forgejo-sync-manager-core)        |
| **smart-repository-manager-gui**   | GitHub repository management GUI                   | [GitHub](https://github.com/smartlegionlab/smart-repository-manager-gui)     |
| **smart-repository-manager-cli**   | GitHub repository management CLI                   | [GitHub](https://github.com/smartlegionlab/smart-repository-manager-cli)     |
| **smart-repository-manager-core**  | Python core library for Git repositories           | [GitHub](https://github.com/smartlegionlab/smart-repository-manager-core)    |
| **github-repos-backup-tools**      | Automated backup of GitHub repositories and GISTs  | [GitHub](https://github.com/smartlegionlab/github-repos-backup-tools)        |
| **github-ssh-key**                 | GitHub SSH key manager                             | [GitHub](https://github.com/smartlegionlab/github-ssh-key)                   |

## See Also

- **[forgejo-sync-manager-cli](https://github.com/smartlegionlab/forgejo-sync-manager-cli)** — If you prefer a command-line interface
- **[forgejo-sync-manager-core](https://github.com/smartlegionlab/forgejo-sync-manager-core)** — Core library for custom implementations
- **[Smart Repository Manager GUI](https://github.com/smartlegionlab/smart-repository-manager-gui)** — If you need GitHub (not Forgejo) repository management
- **[GitHub Repos Backup Tools](https://github.com/smartlegionlab/github-repos-backup-tools)** — For backing up all your GitHub repositories and GISTs
- **[Repository Management Ecosystem](https://smartlegionlab.github.io/ecosystems/repository-management-ecosystem.html)** — Full ecosystem overview

---

## License

[BSD 3-Clause License](https://github.com/smartlegionlab/forgejo-sync-manager-gui/blob/master/LICENSE)

Copyright (©) 2026, [Alexander Suvorov](https://github.com/smartlegionlab)
All rights reserved.

---

## Disclaimer

**By using this software, you agree to the full disclaimer terms.**

**Summary:** Software provided "AS IS" without warranty. You assume all risks.

**Full legal disclaimer:** See [DISCLAIMER.md](https://github.com/smartlegionlab/forgejo-sync-manager-gui/blob/master/DISCLAIMER.md)


