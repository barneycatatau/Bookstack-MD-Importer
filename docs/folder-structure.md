# 🗂️ Folder Structure & Mapping Rules

This document explains how **Bookstack MD Importer** maps local files and folders to BookStack's content hierarchy.

---

## BookStack Content Hierarchy

```
Shelf
└── Book
    ├── Page (no chapter)
    └── Chapter
        ├── Page
        └── Page
```

The importer always targets a single **Shelf** and a single **Book** (configured via `estante` and `livro`). Within that book it can create **Chapters** and **Pages** automatically.

---

## `source_path` — Two Modes

### Single File

```ini
source_path=C:\docs\guide.md
```

Creates exactly **one page** in the configured book:

- **Page title:** derived from the filename (`guide.md` → `Guide`).
  Underscores and hyphens are replaced with spaces and the result is title-cased.
- **Chapter:** none — the page is placed directly in the book.
- **Custom title:** use the `titulo` setting to override the auto-derived name.

**Example mappings:**

| File | Page title |
|---|---|
| `guide.md` | `Guide` |
| `my_guide.md` | `My Guide` |
| `how-to-install.md` | `How To Install` |
| `setup_v2_final.md` | `Setup V2 Final` |

---

### Folder

```ini
source_path=C:\docs\my-project
```

The importer walks the folder tree and creates Chapters and Pages according to these rules:

#### Rule 1 — Root files → Pages (no chapter)

Files directly inside `source_path` are created as pages in the book without a chapter.

#### Rule 2 — First-level subfolders → Chapters

Subfolders one level deep become **Chapters** inside the book.

#### Rule 3 — Files inside first-level subfolders → Pages in that Chapter

Markdown files inside a first-level subfolder become pages assigned to that chapter.

#### Rule 4 — Deeper subfolders → treated as their parent chapter

Files in grandchild folders (two or more levels deep) are treated as belonging to their immediate parent chapter — the extra folder nesting is flattened.

---

## Mapping Example

Given this folder structure:

```
my-project/
├── introduction.md
├── overview.md
├── installation/
│   ├── requirements.md
│   └── first_steps.md
├── usage/
│   └── examples.md
└── advanced/
    ├── config/
    │   └── advanced_config.md
    └── troubleshooting.md
```

The importer creates:

| Local path | BookStack location |
|---|---|
| `introduction.md` | Book → Page "Introduction" (no chapter) |
| `overview.md` | Book → Page "Overview" (no chapter) |
| `installation/requirements.md` | Book → Chapter "installation" → Page "Requirements" |
| `installation/first_steps.md` | Book → Chapter "installation" → Page "First Steps" |
| `usage/examples.md` | Book → Chapter "usage" → Page "Examples" |
| `advanced/config/advanced_config.md` | Book → Chapter "advanced" → Page "Advanced Config" |
| `advanced/troubleshooting.md` | Book → Chapter "advanced" → Page "Troubleshooting" |

> 💡 `advanced/config/advanced_config.md` is two levels deep but is assigned to the `advanced` chapter (its grandparent folder), because the importer only creates chapters for first-level subfolders.

---

## Chapters and Pages: Auto-creation

The importer calls `ensure_shelf`, `ensure_book`, and `ensure_chapter` before writing any pages. These functions:

1. Search for an existing resource with the exact name.
2. Create it if it doesn't exist.
3. Return the ID for use in subsequent API calls.

This means running the importer multiple times is safe — existing shelves, books, and chapters are reused; they are never duplicated.

---

## Custom Title (`titulo`) with Folders

When `source_path` is a folder, the `titulo` setting is only applied if the folder contains **exactly one** `.md` file:

| Condition | `titulo` applied? |
|---|---|
| `source_path` is a single file | ✅ Always |
| `source_path` is a folder with 1 file | ✅ Yes |
| `source_path` is a folder with 2+ files | ❌ Ignored; each file uses its own filename |

---

## Sync Behaviour

Each time the importer runs it compares the SHA-256 hash of the formatted local content against the content already stored in BookStack:

| Hash comparison | Action |
|---|---|
| **No existing page** | Page is created automatically |
| **Hashes match** | Page is skipped (no API call) |
| **Hashes differ** | User is prompted: `[Y]es / [N]o / [A]ll` |

This ensures that pages which haven't changed are never needlessly updated, reducing API load and avoiding spurious "last edited" timestamps in BookStack.
