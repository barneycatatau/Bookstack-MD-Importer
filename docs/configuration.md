# ⚙️ Configuration Reference

All settings are stored in `config.cfg` at the project root. Copy `config.cfg.example` to get started:

```bash
cp config.cfg.example config.cfg       # Linux / macOS
Copy-Item config.cfg.example config.cfg  # PowerShell
```

> ⚠️ **Never commit `config.cfg`** — it contains your API credentials. The `.gitignore` already excludes it.

---

## 🔌 BookStack Connection

```ini
hostname=192.168.1.10
port_number=8080
token_id=YOUR_TOKEN_ID
token_secret=YOUR_TOKEN_SECRET
```

| Key | Type | Required | Description |
|---|---|---|---|
| `hostname` | string | ✅ | IP address or hostname of your BookStack instance (no `http://` prefix) |
| `port_number` | integer | ✅ | HTTP port number (e.g., `80`, `8080`, `443`) |
| `token_id` | string | ✅ | API Token ID — generated in BookStack under **Settings → API Tokens** |
| `token_secret` | string | ✅ | API Token Secret paired with the Token ID above |

### How to generate an API token

1. Log into BookStack as an admin.
2. Go to **Settings → Users → (your user) → API Tokens**.
3. Click **Create Token**.
4. Copy the **Token ID** and **Token Secret** into `config.cfg`.

> 💡 The token only needs read/write permissions for Shelves, Books, Chapters, and Pages.

---

## 📂 Source & Destination

```ini
source_path=C:\docs\my-project
estante=My Shelf
livro=My Book
titulo=
```

| Key | Type | Required | Description |
|---|---|---|---|
| `source_path` | path | ✅ | Absolute path to a single `.md` file or a folder containing `.md` files |
| `estante` | string | ✅ | Name of the target Shelf — created automatically if it doesn't exist |
| `livro` | string | ✅ | Name of the target Book inside the shelf — created automatically if it doesn't exist |
| `titulo` | string | ❌ | Custom page title override (see below) |

### Custom page title (`titulo`)

By default, page titles are derived from filenames:

```
my_file.md          → "My File"
guide-to-setup.md   → "Guide To Setup"
```

The `titulo` key lets you override this for single-file imports:

| `source_path` points to | Behaviour |
|---|---|
| A **single `.md` file** | `titulo` is used as the page title |
| A **folder with exactly one file** | `titulo` is used as the title of that file |
| A **folder with multiple files** | `titulo` is ignored; each page uses its own filename |

To disable the override and use the filename, set any of these:

```ini
titulo=
titulo=No
titulo=False
titulo=0
```

---

## 🎨 Formatting Flags

All formatting flags are optional. Missing keys fall back to the default shown.

Accepted values: `true` / `false`, `on` / `off`, `1` / `0`, `sim` / `nao`.

```ini
# --- Formatting ---
fmt_demote_headings=true
fmt_number_headings=false
fmt_collapsible=true
fmt_callouts=true
fmt_admonitions=true
fmt_keyboard_keys=true
fmt_highlight=true
fmt_emoji=true
fmt_typography=false
```

### `fmt_demote_headings` (default: `true`)

BookStack uses the page title as `<h1>`. To prevent duplicate H1 conflicts, all Markdown headings are demoted by one level:

| Before | After |
|---|---|
| `# Title` | `## Title` |
| `## Section` | `### Section` |
| `##### Deep` | `###### Deep` |

Disable only if your Markdown never uses `#` at level 1.

---

### `fmt_number_headings` (default: `false`)

Adds automatic hierarchical numbering to headings. Numbering is relative to the shallowest heading in the document so it always starts at `1.`:

```markdown
# Introduction    →  ## 1. Introduction
## Installation   →  ### 1.1. Installation
### Requirements  →  #### 1.1.1. Requirements
## Usage          →  ### 1.2. Usage
# Reference       →  ## 2. Reference
```

Useful for long technical documents like manuals or specifications.

---

### `fmt_collapsible` (default: `true`)

Converts `:::details` blocks to HTML `<details>/<summary>` elements, rendered by BookStack as expandable sections.

```markdown
:::details See advanced configuration
Content here in **markdown**.

NOTE: callouts work inside too.
:::
```

Use `:::details+` (with `+`) to have the block start already expanded:

```markdown
:::details+ Read this first
This content is open by default.
:::
```

---

### `fmt_callouts` (default: `true`)

Paragraphs starting with a keyword followed by `:` are converted to BookStack colored highlight blocks.

See [formatting.md → Callout Keywords](formatting.md#callout-keywords) for the full keyword list.

---

### `fmt_admonitions` (default: `true`)

Supports GitHub / Obsidian style admonitions as an alternative to callouts.

```markdown
> [!NOTE]
> Note text here.

> [!WARNING]
> Watch out!
```

---

### `fmt_keyboard_keys` (default: `true`)

Converts key sequences wrapped with `++` into `<kbd>` elements:

```markdown
Press ++Ctrl+S++ to save.  →  <kbd>Ctrl</kbd>+<kbd>S</kbd>
```

---

### `fmt_highlight` (default: `true`)

Converts `==text==` to `<mark>` (yellow highlight in most themes):

```markdown
This is ==very important==.
```

---

### `fmt_emoji` (default: `true`)

Replaces `:shortcode:` with the corresponding emoji character. Supports English and Portuguese shortcode names.

See [formatting.md → Emoji Shortcodes](formatting.md#-emoji-shortcodes) for the full list.

---

### `fmt_typography` (default: `false`)

Replaces text sequences with typographic equivalents:

| Input | Output |
|---|---|
| `--` | `—` (em dash) |
| `...` | `…` (ellipsis) |
| `->` | `→` (right arrow) |
| `<-` | `←` (left arrow) |
| `=>` | `⇒` (double arrow) |
| `(c)` | `©` |
| `(r)` | `®` |
| `(tm)` | `™` |

> ⚠️ Keep disabled if your content has technical text like `--flag`, `-->`, or `C++` outside code blocks, as they may be unintentionally replaced. Fenced code blocks are always protected.

---

## 📋 Complete Example

```ini
# ===== BookStack Connection =====
hostname=192.168.1.10
port_number=8080
token_id=abc123xyz
token_secret=secret456abc

# ===== Source & Destination =====
source_path=C:\SomeApp\docs
estante=Apps & Scripts
livro=My App
titulo=

# ===== Formatting =====
fmt_demote_headings=true
fmt_number_headings=false
fmt_collapsible=true
fmt_callouts=true
fmt_admonitions=true
fmt_keyboard_keys=true
fmt_highlight=true
fmt_emoji=true
fmt_typography=false
```
