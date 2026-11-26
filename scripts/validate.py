"""Verify generated notes, passage maps, source metadata, and vault links."""

from pathlib import Path
from itertools import groupby
import re
from urllib.parse import unquote, urlsplit

from catalog import CACHE, ROOT, VAULT, read_catalog, read_sections, read_yaml, reading_path, verify_digest
from convert import render_files


SHA256 = re.compile(r"[a-f0-9]{64}")
HEADING = re.compile(r"^#{1,6} (.+)$", re.MULTILINE)
MARKDOWN_LINK = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_edition(edition_id, edition, work):
    source = edition["source"]
    rights = edition["rights"]
    require(edition["bibliographic_citation"], f"{edition_id}: missing edition citation")
    require(source["version"] and source["url"], f"{edition_id}: missing source provenance")
    require(rights["status"] and rights["basis"] and rights["evidence"], f"{edition_id}: missing rights evidence")
    if rights["status"] == "public-domain":
        require(rights["jurisdictions"], f"{edition_id}: missing public-domain jurisdictions")
    if edition["text_role"] == "translation":
        require(edition["translator"], f"{edition_id}: missing translator")

    files = render_files(edition_id, edition, work)
    for path, contents in files.items():
        require(
            path.read_bytes() == contents.encode("utf-8"),
            f"{path.relative_to(ROOT)} differs from its source",
        )
    if source["format"] == "summa-indexed-text":
        directory = next(iter(files)).parent
        require(set(directory.glob("*.md")) == set(files), "Unexpected Summa Markdown files")
        return sum(len(re.findall(r"^## (?:i|i-ii|ii-ii|iii|suppl)\.q\d+\.a\d+ · ", text, re.MULTILINE)) for text in files.values())

    sections = read_sections(edition)
    passage_map = read_yaml(ROOT / "metadata" / "passages" / f"{edition_id}.yaml")
    require(
        (passage_map["edition_id"], passage_map["language"]) == (edition_id, edition["language"]),
        f"{edition_id}: passage map edition or language mismatch",
    )
    require(passage_map["reference_evidence"], f"{edition_id}: missing alignment evidence")
    entries = passage_map["sections"]
    expected = [(locator, heading) for locator, heading, _ in sections]
    require(
        [(entry["locator"], entry["heading"]) for entry in entries] == expected,
        f"{edition_id}: passage map entries differ from the source sections",
    )

    witnesses = source.get("witnesses", [])
    if any("starts_on" in entry for entry in entries):
        page_numbers = [entry["starts_on"] for entry in entries]
        scan_pages = {item.get("printed_page") for item in witnesses if item["kind"] == "scan"}
        require(page_numbers == sorted(page_numbers), f"{edition_id}: passage pages out of order")
        require(set(page_numbers) <= scan_pages, f"{edition_id}: chapter start without a scan")
    if "reference_order" in passage_map:
        targets = [target for target, _ in groupby(entry["corresponds_to"] for entry in entries)]
        require(
            targets == passage_map["reference_order"] and len(targets) == len(set(targets)),
            f"{edition_id}: invalid reference map order or coverage",
        )
    for witness in witnesses:
        name = witness["file"]
        require(Path(name).name == name and name not in {".", ".."}, f"{edition_id}: invalid witness filename")
        require(
            urlsplit(witness["url"]).scheme == "https" and SHA256.fullmatch(witness["sha256"]),
            f"{edition_id}: missing witness URL or SHA-256",
        )
        local = CACHE / edition_id / name
        if local.is_file():
            verify_digest(local.read_bytes(), witness["sha256"], local)
    return len(sections)


def validate_links():
    paths = [VAULT / "Home.md", VAULT / "annotations" / "README.md"]
    paths.extend((VAULT / "corpus").rglob("index.md"))
    checks = 0
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for link in MARKDOWN_LINK.findall(text):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            require(
                target.is_relative_to(VAULT) and target.is_file(),
                f"{path.relative_to(ROOT)}: invalid link {link}",
            )
            if url.fragment:
                headings = HEADING.findall(target.read_text(encoding="utf-8"))
                require(unquote(url.fragment) in headings, f"{path.relative_to(ROOT)}: missing heading {link}")
            checks += 1
    return checks


def main():
    works, editions = read_catalog()
    try:
        sections = sum(
            validate_edition(edition_id, edition, works[edition["work_id"]])
            for edition_id, edition in editions.items()
        )
        links = validate_links()
    except (KeyError, OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    print(f"Validated {len(editions)} edition(s), {sections} section(s), and {links} internal Markdown links.")


if __name__ == "__main__":
    main()
