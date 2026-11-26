"""Fetch the pinned archive witnesses used to prepare a reviewed input."""

import argparse
from pathlib import Path
from urllib.request import Request, urlopen

from catalog import CACHE, ROOT, read_catalog, slug, verify_digest, write_bytes


def acquire(edition_id, edition, include_scans):
    source = edition["source"]
    verify_digest((ROOT / source["path"]).read_bytes(), source["sha256"], source["path"])
    directory = CACHE / slug(edition_id)
    for witness in source["witnesses"]:
        if witness["kind"] == "scan" and not include_scans:
            continue
        if witness["kind"] == "transcription":
            continue
        name = witness["file"]
        if Path(name).name != name or name in {".", ".."}:
            raise ValueError(f"Invalid witness filename: {name!r}")
        destination = directory / name
        if destination.is_file():
            verify_digest(destination.read_bytes(), witness["sha256"], destination)
            print(f"Verified {destination.relative_to(ROOT)}")
            continue
        request = Request(witness["url"], headers={"User-Agent": "CorpusPhilosophicum/0.1"})
        with urlopen(request, timeout=45) as response:
            data = response.read()
        verify_digest(data, witness["sha256"], witness["url"])
        write_bytes(destination, data)
        print(f"Fetched {destination.relative_to(ROOT)}")


def main():
    _, editions = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=editions)
    parser.add_argument("--scans", action="store_true", help="Include printed page images")
    args = parser.parse_args()
    acquire(args.edition, editions[args.edition], args.scans)


if __name__ == "__main__":
    main()
