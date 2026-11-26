"""Read the corpus catalogue and its reviewed plain-text inputs."""

from hashlib import sha256
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import yaml

from summa_html import parse_article

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT / "vault"
CACHE = ROOT / ".cache" / "sources"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEADING = re.compile(r"\[([a-z0-9-]+)\] (.+)")


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_catalog():
    return (
        read_yaml(ROOT / "metadata" / "works.yaml"),
        read_yaml(ROOT / "metadata" / "editions.yaml"),
    )


def digest(data):
    return sha256(data).hexdigest()


def verify_digest(data, expected, label):
    if digest(data) != expected:
        raise ValueError(f"{label}: SHA-256 mismatch")


def write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        pending = Path(temporary.name)
        try:
            temporary.write(data)
            temporary.close()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def slug(value):
    if not isinstance(value, str) or not SLUG.fullmatch(value):
        raise ValueError(f"Invalid path component: {value!r}")
    return value


def edition_directory(edition_id, edition, work):
    return VAULT.joinpath(
        "corpus", slug(work["author_id"]), slug(edition["work_id"]),
        slug(edition_id), slug(edition["language"]),
    )


def reading_path(edition_id, edition, work):
    return edition_directory(edition_id, edition, work) / "text.md"


def source_path(edition):
    return ROOT / edition["source"]["path"]


def parse_sectioned_text(text):
    sections = []
    for block in text.strip().split("\n\n"):
        first, _, remainder = block.partition("\n")
        heading = HEADING.fullmatch(first)
        if heading:
            locator, title = heading.groups()
            sections.append((locator, title, []))
            block = remainder
        if block:
            if not sections:
                raise ValueError("Text precedes the first section")
            sections[-1][2].append(block)
    return sections


def read_sections(edition):
    source = edition["source"]
    path = source_path(edition)
    data = path.read_bytes()
    verify_digest(data, source["sha256"], path)
    text = data.decode("utf-8")
    if source["format"] == "sectioned-text-v1":
        sections = parse_sectioned_text(text)
    elif source["format"] == "bibliotheca-summa-html":
        sections = parse_article(text, source["article"])
    else:
        raise ValueError(f"Unsupported input format: {source['format']}")
    locators = [locator for locator, _, _ in sections]
    titles = [title for _, title, _ in sections]
    if (
        locators != edition["section_order"]
        or len(set(locators)) != len(locators)
        or len(set(titles)) != len(titles)
        or any(not paragraphs for _, _, paragraphs in sections)
    ):
        raise ValueError("Unexpected section order, duplicate headings, or empty section")
    return sections
