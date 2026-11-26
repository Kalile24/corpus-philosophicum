"""Generate a vault reading note from a reviewed edition input."""

import argparse

import yaml

from catalog import ROOT, edition_directory, read_catalog, read_sections, reading_path, write_bytes
from summa_text import read_documents


def render(edition_id, edition, work):
    sections = read_sections(edition)
    body = []
    for _, heading, paragraphs in sections:
        body.extend((f"## {heading}", *paragraphs))
    return render_note(edition_id, edition, work, edition["title"], sections[0][0], sections[-1][0], body)


def render_note(edition_id, edition, work, title, first, last, body):
    source = edition["source"]
    metadata = {
        "schema_version": 1,
        "title": title,
        "author_id": work["author_id"],
        "work_id": edition["work_id"],
        "edition_id": edition_id,
        "language": edition["language"],
        "text_role": edition["text_role"],
        "first_passage": first,
        "last_passage": last,
        "bibliographic_citation": edition["bibliographic_citation"],
        "editor": edition["editor"],
        "translator": edition["translator"],
        "archive_record": source["url"],
        "source_version": source["version"],
        "source_sha256": source["sha256"],
        "rights_status": edition["rights"]["status"],
    }
    for field in ("attribution", "reading_status"):
        if field in edition:
            metadata[field] = edition[field]
    front_matter = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, width=1000)
    return f"---\n{front_matter}---\n\n" + "\n\n".join([f"# {title}", *body]) + "\n"


def render_files(edition_id, edition, work):
    if edition["source"]["format"] != "summa-indexed-text":
        return {reading_path(edition_id, edition, work): render(edition_id, edition, work)}
    directory = edition_directory(edition_id, edition, work)
    documents = read_documents(edition)
    files = {
        directory / name: render_note(edition_id, edition, work, title, first, last, body)
        for name, title, first, last, body in documents
    }
    links = "\n".join(f"- [{title}]({name})" for name, title, *_ in documents)
    status = ""
    if edition.get("reading_status") == "provisional":
        status = (
            "\n> Posthumous compilation. The source reports 328 OCR-flagged blocks "
            "and omits the two printed appendices.\n"
            f"> [Source notes]({edition['source']['url']})\n"
        )
    files[directory / "index.md"] = (
        f"# {edition['title']}\n\n[Summa theologiae](../../index.md)\n{status}\n{links}\n"
    )
    return files


def write_edition(edition_id, edition, work):
    files = render_files(edition_id, edition, work)
    for path, contents in files.items():
        data = contents.encode("utf-8")
        if not path.is_file() or path.read_bytes() != data:
            write_bytes(path, data)
    return files


def main():
    works, editions = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=editions)
    args = parser.parse_args()
    edition = editions[args.edition]
    work = works[edition["work_id"]]
    files = write_edition(args.edition, edition, work)
    print(f"Generated {len(files)} Markdown file(s) in {next(iter(files)).parent.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
