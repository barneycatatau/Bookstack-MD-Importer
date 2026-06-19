
from pathlib import Path
from config import load_config
from file_mapper import map_structure
from markdown_formatter import format_markdown, options_from_config
from hash_utils import sha256_text
from logger import Logger
from bookstack_api import BookStackAPI

log=Logger()

cfg=load_config()

fmt_opts=options_from_config(cfg)

def _resolve_titulo(raw):
    """Retorna o título customizado ou None se o valor indicar desativado."""
    if not raw:
        return None
    if raw.strip().lower() in {"no", "false", "0"}:
        return None
    return raw.strip() or None

titulo=_resolve_titulo(cfg.get("titulo",""))

api=BookStackAPI(
    cfg["hostname"],
    cfg["port_number"],
    cfg["token_id"],
    cfg["token_secret"]
)

shelf_id=api.ensure_shelf(cfg["estante"])
book_id=api.ensure_book(cfg["livro"],shelf_id)

created=0
updated=0
ignored=0
update_all=False

for item in map_structure(cfg["source_path"], titulo=titulo):

    chapter_id=None
    if item["chapter"]:
        chapter_id=api.ensure_chapter(item["chapter"],book_id)

    content=Path(item["file"]).read_text(encoding="utf-8")
    content=format_markdown(content,**fmt_opts)

    page=api.find_page(item["page_name"])

    if not page:
        api.create_page(
            item["page_name"],
            content,
            book_id=book_id,
            chapter_id=chapter_id
        )
        created+=1
        log.info(f"Created page: {item['page_name']}")
        continue

    local_hash=sha256_text(content)
    remote_hash=sha256_text(page.get("markdown",""))

    if local_hash==remote_hash:
        ignored+=1
        log.info(f"No changes: {item['page_name']}")
        continue

    if not update_all:
        resp=input(f"Page \"{item['page_name']}\" differs. Update? [Y/N/A]: ").strip().upper()
        if resp=="N":
            ignored+=1
            continue
        if resp=="A":
            update_all=True

    api.update_page(page["id"],item["page_name"],content)
    updated+=1

print("\n===== SUMMARY =====")
print(f"Created: {created}")
print(f"Updated: {updated}")
print(f"Skipped: {ignored}")
