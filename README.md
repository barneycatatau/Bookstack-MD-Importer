<!-- Logo -->

<p align="left">
  <img src="./readme/logo.png" alt="Bookstack MD Importer Logo" width="120">
</p>

# 📚 Bookstack MD Importer

> A CLI tool to import and sync local Markdown files into a [BookStack](https://www.bookstackapp.com/) instance — with a powerful formatting pipeline built in.

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🗺️ Overview

BookStack organizes content in three levels: **Shelves** → **Books** → **Chapters / Pages**. Keeping that content in sync with local Markdown files (OneDrive, Git, Obsidian, etc.) is tedious and error-prone.

**Bookstack MD Importer** automates the entire workflow:

1. 📂 Reads `.md` files from a local path (single file or entire folder).
2. ✨ Runs a configurable formatting pipeline — callouts, emoji, keyboard keys, collapsible blocks, and more.
3. 🔍 Compares local content with what is already published (via SHA-256 hashing) to skip unchanged pages.
4. 🆕 Creates new pages automatically; for changed pages, asks for confirmation before overwriting.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📁 **Folder mapping** | Mirror a folder tree as Chapters and Pages inside a Book |
| 🔄 **Smart sync** | SHA-256 diffing skips pages that haven't changed |
| ❓ **Interactive confirm** | Prompts before overwriting modified pages (with "update all" shortcut) |
| 📣 **Callouts** | `NOTE:`, `WARNING:`, `TIP:` → BookStack colored highlight blocks |
| 🔔 **Admonitions** | GitHub-style `> [!NOTE]` admonitions |
| ⌨️ **Keyboard keys** | `++Ctrl+S++` → `<kbd>Ctrl</kbd>+<kbd>S</kbd>` |
| 🙈 **Collapsible blocks** | `:::details` → `<details>/<summary>` HTML |
| 😀 **Emoji shortcodes** | `:rocket:` / `:foguete:` → 🚀 (English & Portuguese) |
| 🖊️ **Text highlight** | `==text==` → `<mark>` |
| 🔢 **Heading numbering** | Automatic hierarchical numbering (1., 1.1., …) |
| 🔡 **Heading demotion** | Prevent H1 conflicts with BookStack page title |
| 🔤 **Smart typography** | `--` → `—`, `...` → `…`, `->` → `→` (opt-in) |

---

## ⚡ Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/barneycatatau/bookstack-md-importer.git
cd bookstack-md-importer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your config file
cp config.cfg.example config.cfg
# Edit config.cfg with your BookStack credentials and paths

# 4. Run
python main.py
```

> 🔑 Generate an API token in BookStack: **Settings → API Tokens**

---

## 🛠️ Installation

### Requirements

- Python 3.9 or newer
- A reachable BookStack instance with the API enabled
- An API token (Token ID + Token Secret)

### Steps

```bash
git clone https://github.com/barneycatatau/bookstack-md-importer.git
cd bookstack-md-importer
pip install -r requirements.txt
cp config.cfg.example config.cfg
```

Then open `config.cfg` and fill in your credentials and paths (see [Configuration](#-configuration)).

> ⚠️ **Security:** never commit `config.cfg` — it contains your API credentials. The included `.gitignore` already excludes it.

---

## ⚙️ Configuration

All settings live in `config.cfg` (based on `config.cfg.example`).

### 🔌 Connection

| Key | Description | Example |
|---|---|---|
| `hostname` | IP or hostname of your BookStack instance | `192.168.1.10` |
| `port_number` | HTTP port | `8080` |
| `token_id` | API Token ID (Settings → API Tokens) | `abc123` |
| `token_secret` | API Token Secret | `xyz789` |

### 📂 Source & Destination

| Key | Description | Example |
|---|---|---|
| `source_path` | Path to a `.md` file or a folder | `C:\docs\my-project` |
| `estante` | Target Shelf name — created if it doesn't exist | `Internal Docs` |
| `livro` | Target Book name — created if it doesn't exist | `System Manual` |
| `titulo` | Custom page title (optional — see below) | `My Page` |

#### Custom Title (`titulo`)

By default, page titles are derived from the filename (`my_file.md` → `My File`). The `titulo` key overrides this:

| Scenario | Behaviour |
|---|---|
| `source_path` is a **single `.md` file** | `titulo` is used as the page title |
| `source_path` is a **folder with one file** | `titulo` is used as the title of that file |
| `source_path` is a **folder with multiple files** | `titulo` is ignored; each page uses its filename |

To disable (use filename as title), leave it blank or set `titulo=No` / `titulo=False` / `titulo=0`.

### 🎨 Formatting Flags

| Key | Default | Description |
|---|---|---|
| `fmt_demote_headings` | `true` | Demote all `#` headings by one level to avoid H1 conflict |
| `fmt_number_headings` | `false` | Add hierarchical numbering to headings |
| `fmt_collapsible` | `true` | Convert `:::details` blocks to `<details>/<summary>` |
| `fmt_callouts` | `true` | Convert `KEYWORD:` paragraphs to BookStack callout blocks |
| `fmt_admonitions` | `true` | Convert `> [!NOTE]` admonitions |
| `fmt_keyboard_keys` | `true` | Convert `++Key++` to `<kbd>` elements |
| `fmt_highlight` | `true` | Convert `==text==` to `<mark>` |
| `fmt_emoji` | `true` | Replace `:shortcode:` with emoji characters |
| `fmt_typography` | `false` | Replace `--`, `...`, `->` with typographic equivalents |

Accepted flag values: `true` / `false`, `on` / `off`, `1` / `0`.

For the full configuration reference, see [docs/configuration.md](docs/configuration.md).

---

## 🚀 Usage

```bash
python main.py
```

The script walks all `.md` files in `source_path`, formats each one, and syncs them with BookStack.

For each page that already exists and has changed, you are prompted:

```
Page "My Page" differs. Update? [Y/N/A]:
```

| Option | Action |
|---|---|
| `Y` | Update this page in BookStack |
| `N` | Skip this page for this run |
| `A` | Update all remaining changed pages without prompting again |

At the end, a summary is displayed:

```
===== SUMMARY =====
Created:  3
Updated:  1
Skipped:  2
```

---

## 🗂️ Folder Structure Mapping

`source_path` can point to a **single file** or a **folder**.

### Single file

```
source_path=C:\docs\guide.md
```

Creates one page named `Guide` (filename without extension, underscores/hyphens replaced with spaces, title-cased).

### Folder

```
source_path=C:\docs\my-project
```

```
my-project/
├── introduction.md        → page "Introduction" (no chapter)
├── installation/
│   ├── requirements.md    → page "Requirements" in chapter "installation"
│   └── first_steps.md     → page "First Steps"  in chapter "installation"
└── usage/
    └── examples.md        → page "Examples"      in chapter "usage"
```

- First-level subfolders become **Chapters**.
- Files at the root go directly into the Book with no chapter.
- Deeper subfolders (grandchildren) are treated as belonging to their immediate parent chapter.

For more details, see [docs/folder-structure.md](docs/folder-structure.md).

---

## 🎨 Formatting Pipeline

Before content is sent to BookStack, each file passes through a configurable formatting pipeline. All transformers respect fenced code blocks (`` ``` `` or `~~~`) and inline code (`` `like this` ``) — those are **never** modified.

### Key Formatters

**Callouts** (`fmt_callouts`) — keyword paragraphs become colored blocks:

```markdown
NOTE: This is an important observation.

WARNING: This action cannot be undone!

TIP: Press ++Ctrl+S++ to save.
```

**Admonitions** (`fmt_admonitions`) — GitHub-style quote blocks:

```markdown
> [!NOTE]
> Observation text here.

> [!WARNING]
> Careful with this setting.
```

**Collapsible blocks** (`fmt_collapsible`):

```markdown
:::details See advanced configuration
Content here in normal **markdown**.
:::

:::details+ Expanded by default
This content is open by default.
:::
```

**Keyboard keys** (`fmt_keyboard_keys`):

```markdown
Press ++Ctrl+Alt+T++ to open a terminal.
```

**Text highlight** (`fmt_highlight`):

```markdown
This is ==very important== in the process.
```

**Emoji shortcodes** (`fmt_emoji`):

```markdown
Deploy done! :rocket: :white_check_mark:
```

For the full formatting reference with all supported keywords and emoji shortcodes, see [docs/formatting.md](docs/formatting.md).

---

## 🏗️ Architecture

```
bookstack-md-importer/
├── main.py                  Entry point — orchestrates the full sync flow
├── config.py                Reads and parses config.cfg
├── file_mapper.py           Maps folder/file → list of {file, chapter, page_name}
├── markdown_formatter.py    Formatting pipeline (all transformers)
├── bookstack_api.py         HTTP client for the BookStack REST API
├── hash_utils.py            SHA-256 helpers for local vs. remote diffing
├── logger.py                Simple terminal logger
├── config.cfg               Local config (not committed)
├── config.cfg.example       Config template (committed)
├── requirements.txt         Python dependencies
└── docs/                    Extended documentation
    ├── configuration.md     Full configuration reference
    ├── formatting.md        Full formatting pipeline reference
    └── folder-structure.md  Folder mapping rules
```

### Data Flow

![Bookstack MD Importer Flow](./readme/bookstack_md_importer_wf.png)

---

## 🤝 Contributing

Contributions, bug reports, and feature requests are welcome! Please open an issue or pull request.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes
4. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
