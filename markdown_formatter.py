
"""Formata markdown bruto antes de enviar ao BookStack.

O BookStack renderiza markdown e aceita HTML embutido, então este módulo
enriquece o conteúdo com:

  * Callouts a partir de ``KEYWORD:`` (ATENÇÃO:, NOTA:, DICA: ...).
  * Admonitions estilo GitHub/Obsidian: ``> [!NOTE]``.
  * Teclas de atalho: ``++Ctrl+C++`` -> <kbd>Ctrl</kbd>+<kbd>C</kbd>.
  * Realce de texto: ``==importante==`` -> <mark>importante</mark>.
  * Emojis por shortcode: ``:rocket:`` -> 🚀.
  * Tipografia (opcional): reticências, travessão, setas, (c)/(r)/(tm).

Tudo é feito de forma segura: blocos de código cercados (``` ou ~~~) e
trechos de código inline (`assim`) nunca são alterados.
"""

import re

# Flags de formatação e seus padrões. Fonte única usada tanto por
# format_markdown() quanto pela leitura via config.cfg (prefixo fmt_).
# typography e number_headings vêm desligados: o primeiro pode alterar
# texto técnico (ex.: --flag) e o segundo reescreve todos os títulos.
DEFAULT_OPTIONS = {
    "demote_headings": True,
    "number_headings": False,
    "collapsible": True,
    "callouts": True,
    "admonitions": True,
    "keyboard_keys": True,
    "highlight": True,
    "emoji": True,
    "typography": False,
}

_TRUTHY = {"1", "true", "yes", "on", "sim", "s", "y"}
_FALSY = {"0", "false", "no", "off", "nao", "não", "n", ""}


def _parse_bool(value, default):
    if value is None:
        return default
    v = str(value).strip().lower()
    if v in _TRUTHY:
        return True
    if v in _FALSY:
        return False
    return default


def options_from_config(cfg, prefix="fmt_"):
    """Extrai as flags de formatação de um dict de config (chaves ``fmt_*``).

    Chaves ausentes ou inválidas usam o padrão de ``DEFAULT_OPTIONS``.
    """
    return {
        name: _parse_bool(cfg.get(prefix + name), default)
        for name, default in DEFAULT_OPTIONS.items()
    }


# (palavra-chave, rótulo exibido, tipo de callout do BookStack)
_CALLOUTS = [
    # Portuguese
    ("ATENÇÃO",    "⚠️ ATENÇÃO",    "warning"),
    ("IMPORTANTE", "ℹ️ IMPORTANTE", "info"),
    ("OBS",        "📝 OBSERVAÇÃO", "info"),
    ("DICA",       "💡 DICA",       "info"),
    ("AVISO",      "⚠️ AVISO",      "warning"),
    ("PERIGO",     "🚨 PERIGO",     "danger"),
    ("NOTA",       "📝 NOTA",       "info"),
    ("SUCESSO",    "✅ SUCESSO",    "success"),
    ("ERRO",       "❌ ERRO",       "danger"),
    ("EXEMPLO",    "🔧 EXEMPLO",    "info"),
    ("RESUMO",     "📋 RESUMO",     "info"),
    ("PERGUNTA",   "❓ PERGUNTA",   "info"),
    # English
    ("WARNING",    "⚠️ WARNING",    "warning"),
    ("CAUTION",    "⚠️ CAUTION",    "warning"),
    ("IMPORTANT",  "ℹ️ IMPORTANT",  "info"),
    ("NOTE",       "📝 NOTE",       "info"),
    ("TIP",        "💡 TIP",        "info"),
    ("INFO",       "ℹ️ INFO",       "info"),
    ("DANGER",     "🚨 DANGER",     "danger"),
    ("SUCCESS",    "✅ SUCCESS",    "success"),
    ("ERROR",      "❌ ERROR",      "danger"),
    ("EXAMPLE",    "🔧 EXAMPLE",    "info"),
    ("SUMMARY",    "📋 SUMMARY",    "info"),
    ("QUESTION",   "❓ QUESTION",   "info"),
    ("TODO",       "🔲 TODO",       "info"),
]

# Lookup por palavra-chave em maiúsculas, usado pelos admonitions [!TYPE].
_CALLOUT_MAP = {kw.upper(): (lbl, ct) for kw, lbl, ct in _CALLOUTS}

# Shortcodes de emoji mais comuns em documentação (inglês e português).
_EMOJI = {
    # English
    "rocket": "🚀", "warning": "⚠️", "info": "ℹ️", "bulb": "💡", "memo": "📝",
    "check": "✅", "white_check_mark": "✅", "heavy_check_mark": "✔️",
    "x": "❌", "cross": "❌", "fire": "🔥", "star": "⭐", "bug": "🐛",
    "wrench": "🔧", "hammer": "🔨", "gear": "⚙️", "books": "📚", "book": "📖",
    "pushpin": "📌", "bell": "🔔", "lock": "🔒", "key": "🔑", "sparkles": "✨",
    "tada": "🎉", "eyes": "👀", "thumbsup": "👍", "thumbsdown": "👎", "zap": "⚡",
    "package": "📦", "computer": "💻", "calendar": "📅", "link": "🔗", "mag": "🔍",
    "hourglass": "⏳", "question": "❓", "exclamation": "❗", "point_right": "👉",
    "construction": "🚧", "clipboard": "📋", "rotating_light": "🚨",
    # Português (pt-br)
    "foguete": "🚀", "aviso": "⚠️", "atencao": "⚠️", "informacao": "ℹ️",
    "ideia": "💡", "lampada": "💡", "nota": "📝", "anotacao": "📝",
    "certo": "✅", "ok": "✅", "erro": "❌", "fogo": "🔥", "estrela": "⭐",
    "inseto": "🐛", "ferramenta": "🔧", "chave_inglesa": "🔧", "martelo": "🔨",
    "engrenagem": "⚙️", "livros": "📚", "livro": "📖", "alfinete": "📌",
    "sino": "🔔", "cadeado": "🔒", "chave": "🔑", "brilho": "✨", "festa": "🎉",
    "olhos": "👀", "curtir": "👍", "joia": "👍", "descurtir": "👎", "raio": "⚡",
    "pacote": "📦", "computador": "💻", "calendario": "📅", "lupa": "🔍",
    "ampulheta": "⏳", "pergunta": "❓", "interrogacao": "❓", "exclamacao": "❗",
    "apontar_direita": "👉", "obras": "🚧", "prancheta": "📋", "alerta": "🚨",
}

# ------------------------------------------------------------------ #
# Proteção de blocos de código cercados
# ------------------------------------------------------------------ #

_NUL = "\x00"
_FENCE_RE = re.compile(r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$")


def _protect_fences(content):
    """Substitui blocos de código cercados por tokens, preservando-os."""
    blocks = []

    def stash(m):
        blocks.append(m.group(0))
        return f"{_NUL}{len(blocks) - 1}{_NUL}"

    return _FENCE_RE.sub(stash, content), blocks


def _restore_fences(content, blocks):
    return re.sub(
        rf"{_NUL}(\d+){_NUL}",
        lambda m: blocks[int(m.group(1))],
        content,
    )


# ------------------------------------------------------------------ #
# Transformações de bloco
# ------------------------------------------------------------------ #

def _demote_headings(content):
    """Rebaixa todos os títulos um nível para não colidir com o H1 (título da página) do BookStack."""
    return re.sub(r"(?m)^(#{1,5}) ", r"#\1 ", content)


def _number_headings(content):
    """Numera os títulos hierarquicamente (1., 1.1., 1.2., 2. ...).

    A numeração é relativa ao menor nível de título presente, então o
    primeiro nível sempre começa em 1, independente do rebaixamento.
    """
    lines = content.split("\n")
    levels = []
    for ln in lines:
        m = re.match(r"^(#{1,6}) ", ln)
        if m:
            levels.append(len(m.group(1)))
    if not levels:
        return content

    base = min(levels)
    counters = []
    out = []
    for ln in lines:
        m = re.match(r"^(#{1,6}) (.*)$", ln)
        if not m:
            out.append(ln)
            continue
        depth = len(m.group(1)) - base
        if depth < 0:
            out.append(ln)
            continue
        if depth < len(counters):
            counters = counters[:depth + 1]
            counters[depth] += 1
        else:
            while len(counters) < depth:
                counters.append(1)
            counters.append(1)
        number = ".".join(str(c) for c in counters)
        out.append(f"{m.group(1)} {number}. {m.group(2)}")
    return "\n".join(out)


# Bloco colapsável:  :::details Título   ...conteúdo...   :::
# Use :::details+ para já abrir expandido (<details open>).
_DETAILS_RE = re.compile(
    r"(?ms)^:::details(\+?)[ \t]*(.*?)[ \t]*\n(.*?)\n?^:::[ \t]*$"
)


def _apply_collapsible(content):
    """Converte blocos ``:::details Título`` em <details>/<summary> do HTML.

    As linhas em branco em torno do conteúdo são intencionais: fazem o
    BookStack renderizar o miolo como markdown (e não como HTML cru).
    """
    def repl(m):
        open_attr = " open" if m.group(1) == "+" else ""
        summary = _md_inline_to_html(m.group(2).strip()) or "Detalhes"
        inner = m.group(3).strip("\n")
        return (
            f"<details{open_attr}>\n<summary>{summary}</summary>\n\n"
            f"{inner}\n\n</details>"
        )

    return _DETAILS_RE.sub(repl, content)


def _md_inline_to_html(text):
    """Converte markdown inline em HTML, para uso dentro de callouts (blocos HTML crus)."""
    text = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    return text


def _callout_html(label, ctype, body):
    sep = " " if body else ""
    return f'<p class="callout {ctype}"><strong>{label}:</strong>{sep}{body}</p>'


def _apply_admonitions(content):
    """Converte blocos ``> [!TYPE]`` (estilo GitHub/Obsidian) em callouts."""
    pattern = re.compile(r"(?m)^> \[!(\w+)\][ \t]*(.*)\n((?:^>.*(?:\n|$))*)")

    def repl(m):
        kw = m.group(1).upper()
        if kw not in _CALLOUT_MAP:
            return m.group(0)
        label, ctype = _CALLOUT_MAP[kw]
        parts = []
        if m.group(2).strip():
            parts.append(m.group(2).strip())
        for ln in m.group(3).splitlines():
            ln = re.sub(r"^>\s?", "", ln)
            if ln.strip():
                parts.append(ln.strip())
        body = _md_inline_to_html("<br>\n".join(parts))
        # \n extra: o bloco > consome a quebra final, garante linha em branco
        # separando o callout (bloco HTML cru) do conteúdo seguinte.
        return _callout_html(label, ctype, body) + "\n"

    return pattern.sub(repl, content)


def _apply_callouts(content):
    """Converte parágrafos ``KEYWORD:`` em blocos de callout HTML do BookStack."""
    for keyword, label, ctype in _CALLOUTS:
        def make_replacer(kw, lbl, ct):
            def replacer(m):
                lines = m.group(0).split("\n")
                first_rest = lines[0][len(kw) + 1:].strip()
                continuation = [ln for ln in lines[1:] if ln.strip()]
                parts = ([first_rest] if first_rest else []) + continuation
                body = _md_inline_to_html("<br>\n".join(parts))
                return _callout_html(lbl, ct, body)
            return replacer

        content = re.sub(
            rf"(?m)^{keyword}:.*?(?=\n\n|\Z)",
            make_replacer(keyword, label, ctype),
            content,
            flags=re.DOTALL,
        )
    return content


# ------------------------------------------------------------------ #
# Transformações inline (preservando trechos de código `inline`)
# ------------------------------------------------------------------ #

_INLINE_CODE = re.compile(r"`[^`\n]+`")
_EMOJI_RE = re.compile(r":([a-z0-9_+-]+):")


def _kbd(text):
    def r(m):
        keys = [k.strip() for k in m.group(1).split("+") if k.strip()]
        return "+".join(f"<kbd>{k}</kbd>" for k in keys)

    return re.sub(r"(?<![\w+])\+\+([^\n]+?)\+\+(?![\w+])", r, text)


def _mark(text):
    return re.sub(r"(?<![=\w])==(?!=)(.+?)(?<!=)==(?![=\w])", r"<mark>\1</mark>", text)


def _emoji(text):
    return _EMOJI_RE.sub(lambda m: _EMOJI.get(m.group(1), m.group(0)), text)


def _typography(text):
    text = re.sub(r"(?<!\.)\.\.\.(?!\.)", "…", text)
    text = re.sub(r"(?<=\w) -- (?=\w)", " — ", text)
    text = re.sub(r"\(c\)", "©", text, flags=re.I)
    text = re.sub(r"\(r\)", "®", text, flags=re.I)
    text = re.sub(r"\(tm\)", "™", text, flags=re.I)
    text = re.sub(r"(?<= )->(?= )", "→", text)
    text = re.sub(r"(?<= )<-(?= )", "←", text)
    text = re.sub(r"(?<= )=>(?= )", "⇒", text)
    return text


def _apply_inline(content, transforms):
    """Aplica os transforms apenas fora de trechos de código inline."""
    def run(segment):
        for fn in transforms:
            segment = fn(segment)
        return segment

    out, last = [], 0
    for m in _INLINE_CODE.finditer(content):
        out.append(run(content[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(run(content[last:]))
    return "".join(out)


# ------------------------------------------------------------------ #
# Limpeza
# ------------------------------------------------------------------ #

def _clean_whitespace(content):
    content = re.sub(r"[ \t]+$", "", content, flags=re.MULTILINE)
    content = re.sub(r"\n{3,}", "\n\n", content)
    return content.strip("\n") + "\n" if content.strip() else ""


# ------------------------------------------------------------------ #
# API pública
# ------------------------------------------------------------------ #

def format_markdown(content, **options):
    """Formata markdown bruto para envio ao BookStack.

    Cada grupo de formatação pode ser ligado/desligado por keyword argument
    (ver ``DEFAULT_OPTIONS``); o que não for informado usa o padrão. As flags
    podem vir do config.cfg via :func:`options_from_config`.
    """
    unknown = set(options) - set(DEFAULT_OPTIONS)
    if unknown:
        raise TypeError(f"opção(ões) de formatação desconhecida(s): {', '.join(sorted(unknown))}")
    opts = {**DEFAULT_OPTIONS, **options}

    content = re.sub(r"(?m)^\[TOC\]\s*\n?", "", content)

    # Protege blocos de código cercados de qualquer transformação.
    content, fences = _protect_fences(content)

    if opts["demote_headings"]:
        content = _demote_headings(content)
    if opts["number_headings"]:
        content = _number_headings(content)
    if opts["collapsible"]:
        content = _apply_collapsible(content)
    if opts["admonitions"]:
        content = _apply_admonitions(content)
    if opts["callouts"]:
        content = _apply_callouts(content)

    inline_transforms = []
    if opts["keyboard_keys"]:
        inline_transforms.append(_kbd)
    if opts["highlight"]:
        inline_transforms.append(_mark)
    if opts["emoji"]:
        inline_transforms.append(_emoji)
    if opts["typography"]:
        inline_transforms.append(_typography)
    if inline_transforms:
        content = _apply_inline(content, inline_transforms)

    content = _restore_fences(content, fences)
    content = _clean_whitespace(content)
    return content
