"""Generate a vault reading note from a reviewed edition input."""

import argparse

import yaml

from catalog import ROOT, read_catalog, read_sections, reading_path, write_bytes


def render(edition_id, edition, work):
    sections = read_sections(edition)
    source = edition["source"]
    metadata = {
        "schema_version": 1,
        "title": edition["title"],
        "author_id": work["author_id"],
        "work_id": edition["work_id"],
        "edition_id": edition_id,
        "language": edition["language"],
        "text_role": edition["text_role"],
        "first_passage": sections[0][0],
        "last_passage": sections[-1][0],
        "bibliographic_citation": edition["bibliographic_citation"],
        "editor": edition["editor"],
        "translator": edition["translator"],
        "archive_record": source["url"],
        "source_version": source["version"],
        "source_sha256": source["sha256"],
        "rights_status": edition["rights"]["status"],
    }
    front_matter = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, width=1000)
    body = [f"# {edition['title']}"]
    for _, heading, paragraphs in sections:
        body.extend((f"## {heading}", *paragraphs))
    return f"---\n{front_matter}---\n\n" + "\n\n".join(body) + "\n"


def main():
    works, editions = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=editions)
    args = parser.parse_args()
    edition = editions[args.edition]
    work = works[edition["work_id"]]
    path = reading_path(args.edition, edition, work)
    output = render(args.edition, edition, work)
    write_bytes(path, output.encode("utf-8"))
    print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
