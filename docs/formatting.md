# 🎨 Formatting Pipeline Reference

Before content is sent to BookStack, each Markdown file passes through a configurable chain of formatters. All transformers respect:

- **Fenced code blocks** (` ``` ` or `~~~`) — never modified.
- **Inline code** (`` `like this` ``) — never modified.

Enable or disable each transformer via flags in `config.cfg`. See [configuration.md](configuration.md) for details.

---

## 📣 Callout Keywords (`fmt_callouts`)

Paragraphs that begin with a keyword followed by `:` are converted to BookStack colored highlight blocks.

**Syntax:** the keyword must be at the **first column of the line** (no indentation).

```markdown
NOTE: This is an important observation.
It can continue on the next line.

TIP: Press ++Ctrl+S++ to save.

DANGER: This action cannot be undone!
```

Inline Markdown (bold, italic, code, links) inside callouts is automatically converted to HTML.

### Callout Keywords

| Style | English keywords | Portuguese keywords |
|---|---|---|
| ℹ️ Info | `NOTE`, `INFO`, `IMPORTANT`, `TIP`, `EXAMPLE`, `SUMMARY`, `QUESTION` | `NOTA`, `OBS`, `IMPORTANTE`, `DICA`, `EXEMPLO`, `RESUMO`, `PERGUNTA` |
| ⚠️ Warning | `WARNING`, `CAUTION` | `ATENÇÃO`, `AVISO` |
| 🔴 Danger | `DANGER`, `ERROR` | `PERIGO`, `ERRO` |
| ✅ Success | `SUCCESS` | `SUCESSO` |
| ✏️ Todo | `TODO` | `TODO` |

---

## 🔔 Admonitions (`fmt_admonitions`)

GitHub / Obsidian style admonitions as an alternative to keyword callouts.

```markdown
> [!NOTE]
> Observation text here.
> Can span multiple lines.

> [!TIP]
> Use `Ctrl+S` to save.

> [!WARNING]
> Careful with this configuration.

> [!DANGER]
> This will delete your data.

> [!SUCCESS]
> Operation completed.
```

Accepts the same types as callouts: `NOTE`, `TIP`, `INFO`, `WARNING`, `CAUTION`, `DANGER`, `ERROR`, `SUCCESS`, `TODO`, `IMPORTANT`, `EXAMPLE`, `SUMMARY`, `QUESTION`.

---

## 🙈 Collapsible Blocks (`fmt_collapsible`)

Converts `:::details` blocks to HTML `<details>/<summary>` elements — rendered by BookStack as expandable sections.

**Collapsed by default:**

```markdown
:::details See advanced configuration
Content here in **normal markdown**.

NOTE: callouts and other elements work inside.
:::
```

**Expanded by default** (use `+` after `details`):

```markdown
:::details+ Read this first
This content appears expanded by default.
:::
```

The block title accepts inline Markdown (bold, italic, links).

---

## ⌨️ Keyboard Keys (`fmt_keyboard_keys`)

Converts key sequences wrapped in `++` to `<kbd>` HTML elements for visual keyboard rendering.

```markdown
Press ++Ctrl+S++ to save.
Use ++Alt+F4++ to close.
Single key: ++Enter++
```

**Result:** `<kbd>Ctrl</kbd>+<kbd>S</kbd>` — BookStack renders these as styled keys.

Supports any key name including modifiers: `Ctrl`, `Alt`, `Shift`, `Win`, `Cmd`, `Tab`, `Enter`, `Esc`, `F1`–`F12`, etc.

---

## 🖊️ Text Highlight (`fmt_highlight`)

Converts `==text==` to `<mark>` (yellow highlight in most themes).

```markdown
This is ==very important== in the process.
```

---

## 🔢 Heading Demotion (`fmt_demote_headings`)

BookStack uses the page title as `<h1>`. To avoid visual conflicts, all headings are demoted by one level:

| Before | After |
|---|---|
| `# Title` | `## Title` |
| `## Section` | `### Section` |
| `#### Deep` | `##### Deep` |

Headings at `######` (level 6) cannot be demoted further and are left unchanged.

---

## 🔢 Heading Numbering (`fmt_number_headings`)

Automatically adds hierarchical numbering to all headings. Numbering is always relative to the shallowest heading present in the document:

```markdown
# Introduction          →  ## 1. Introduction
## Installation         →  ### 1.1. Installation
### Requirements        →  #### 1.1.1. Requirements
## Usage                →  ### 1.2. Usage
# Reference             →  ## 2. Reference
```

This transformer runs **before** demotion, so the numbering is applied to the original heading levels.

---

## 😀 Emoji Shortcodes (`fmt_emoji`)

Replaces `:shortcode:` with the corresponding emoji. Supports both English and Portuguese shortcode names.

```markdown
Deploy done! :rocket: :white_check_mark:
Warning: :warning: This config is critical.
```

### Full Emoji Table

| Emoji | English | Portuguese |
|---|---|---|
| 🚀 | `:rocket:` | `:foguete:` |
| ⚠️ | `:warning:` | `:aviso:`, `:atencao:` |
| ℹ️ | `:info:` | `:informacao:` |
| 💡 | `:bulb:` | `:ideia:`, `:lampada:` |
| 📝 | `:memo:` | `:nota:`, `:anotacao:` |
| ✅ | `:check:`, `:white_check_mark:` | `:certo:`, `:ok:` |
| ❌ | `:x:`, `:cross:` | `:erro:` |
| 🔥 | `:fire:` | `:fogo:` |
| ⭐ | `:star:` | `:estrela:` |
| 🐛 | `:bug:` | `:inseto:` |
| 🔧 | `:wrench:` | `:ferramenta:`, `:chave_inglesa:` |
| 🔨 | `:hammer:` | `:martelo:` |
| ⚙️ | `:gear:` | `:engrenagem:` |
| 📚 | `:books:` | `:livros:` |
| 📖 | `:book:` | `:livro:` |
| 📌 | `:pushpin:` | `:alfinete:` |
| 🔔 | `:bell:` | `:sino:` |
| 🔒 | `:lock:` | `:cadeado:` |
| 🔑 | `:key:` | `:chave:` |
| ✨ | `:sparkles:` | `:brilho:` |
| 🎉 | `:tada:` | `:festa:` |
| 👀 | `:eyes:` | `:olhos:` |
| 👍 | `:thumbsup:` | `:curtir:`, `:joia:` |
| 👎 | `:thumbsdown:` | `:descurtir:` |
| ⚡ | `:zap:` | `:raio:` |
| 📦 | `:package:` | `:pacote:` |
| 💻 | `:computer:` | `:computador:` |
| 📅 | `:calendar:` | `:calendario:` |
| 🔗 | `:link:` | — |
| 🔍 | `:mag:` | `:lupa:` |
| ⏳ | `:hourglass:` | `:ampulheta:` |
| ❓ | `:question:` | `:pergunta:`, `:interrogacao:` |
| ❗ | `:exclamation:` | `:exclamacao:` |
| 👉 | `:point_right:` | `:apontar_direita:` |
| 🚧 | `:construction:` | `:obras:` |
| 📋 | `:clipboard:` | `:prancheta:` |
| 🚨 | `:rotating_light:` | `:alerta:` |

---

## 🔤 Smart Typography (`fmt_typography`)

Replaces plain-text patterns with proper typographic characters.

| Input | Output | Name |
|---|---|---|
| `--` | `—` | Em dash |
| `...` | `…` | Ellipsis |
| `->` | `→` | Right arrow |
| `<-` | `←` | Left arrow |
| `=>` | `⇒` | Double arrow |
| `(c)` | `©` | Copyright |
| `(r)` | `®` | Registered trademark |
| `(tm)` | `™` | Trademark |

> ⚠️ **Disabled by default.** Keep it off if your content has technical text like `--flag`, `-->`, or `C++` outside of code blocks — they may be unintentionally replaced. Fenced code blocks are always protected.

---

## 🗂️ Processing Order

When multiple formatters are enabled, they run in this order:

1. **Heading demotion** (`fmt_demote_headings`)
2. **Heading numbering** (`fmt_number_headings`)
3. **Collapsible blocks** (`fmt_collapsible`)
4. **Callouts** (`fmt_callouts`)
5. **Admonitions** (`fmt_admonitions`)
6. **Keyboard keys** (`fmt_keyboard_keys`)
7. **Text highlight** (`fmt_highlight`)
8. **Emoji** (`fmt_emoji`)
9. **Typography** (`fmt_typography`)

Code blocks are extracted and protected **before** all transformers run, then restored at the end.

---

## 📄 Full Example

````markdown
# Installation Guide

## Requirements

WARNING: Make a backup before continuing!

> [!TIP]
> Use your OS package manager to ensure
> dependencies are up to date.

## Step-by-Step Installation

:::details See optional advanced configuration steps
Configure `settings.json` with the following options:

NOTE: The file must be in **UTF-8** without BOM.
:::

Press ++Ctrl+Alt+T++ to open the terminal and run:

```bash
pip install requests
```

If the installation succeeded, you'll see ==Installation successful== :white_check_mark:

## Next Steps

See the [Usage](#usage) section to continue.
````
