"""Fetch the pinned archive witnesses used to prepare a reviewed input."""

import argparse
from pathlib import Path
from functools import partial
from urllib.request import Request, urlopen

from catalog import CACHE, ROOT, read_catalog, slug, source_path, verify_digest, write_bytes
from summa_html import article_fragment


def download(url, destination, sha256, extract=None):
    if destination.is_file():
        verify_digest(destination.read_bytes(), sha256, destination)
        return
    request = Request(url, headers={"User-Agent": "CorpusPhilosophicum/0.1"})
    with urlopen(request, timeout=45) as response:
        data = response.read()
    if extract is not None:
        data = extract(data)
    verify_digest(data, sha256, url)
    write_bytes(destination, data)


def acquire_source(edition):
    source = edition["source"]
    path = source_path(edition)
    if "download_url" in source:
        extract = None
        if source["format"] == "bibliotheca-summa-html":
            extract = partial(article_fragment, citation=source["article"])
        download(source["download_url"], path, source["sha256"], extract)
        if "inventory" in source:
            inventory = source["inventory"]
            download(inventory["url"], ROOT / inventory["path"], inventory["sha256"])
    else:
        verify_digest(path.read_bytes(), source["sha256"], path)


def acquire(edition_id, edition, include_scans):
    acquire_source(edition)
    directory = CACHE / slug(edition_id)
    for witness in edition["source"].get("witnesses", []):
        if witness["kind"] == "scan" and not include_scans:
            continue
        if witness["kind"] == "transcription":
            continue
        name = witness["file"]
        if Path(name).name != name or name in {".", ".."}:
            raise ValueError(f"Invalid witness filename: {name!r}")
        destination = directory / name
        download(witness["url"], destination, witness["sha256"])
        print(f"Verified {destination.relative_to(ROOT)}")


def main():
    _, editions = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=editions)
    parser.add_argument("--scans", action="store_true", help="Include printed page images")
    args = parser.parse_args()
    acquire(args.edition, editions[args.edition], args.scans)


if __name__ == "__main__":
    main()
