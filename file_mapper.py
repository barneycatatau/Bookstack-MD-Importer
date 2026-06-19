
from pathlib import Path

def _default_name(path):
    return path.stem.replace("_", " ").replace("-", " ").title()

def map_structure(source_path, titulo=None):
    root = Path(source_path)

    if root.is_file():
        return [{
            "file": str(root),
            "chapter": None,
            "page_name": titulo if titulo else _default_name(root),
        }]

    files = list(root.rglob("*.md"))
    # titulo só se aplica quando há exatamente 1 arquivo na pasta
    effective_titulo = titulo if (titulo and len(files) == 1) else None

    pages = []
    for item in files:
        rel = item.relative_to(root)
        chapter = rel.parts[0] if len(rel.parts) > 1 else None
        pages.append({
            "file": str(item),
            "chapter": chapter,
            "page_name": effective_titulo if effective_titulo else _default_name(item),
        })
    return pages
