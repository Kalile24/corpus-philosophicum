"""Download, convert, and validate a registered work or edition."""

import argparse

from acquire import acquire_source
from catalog import ROOT, read_catalog
from convert import write_edition
from validate import validate_edition, validate_links


def main():
    works, editions = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", metavar="work-or-edition", nargs="?")
    parser.add_argument("--list", action="store_true", help="Show registered works and editions")
    args = parser.parse_args()
    if args.list:
        for edition_id, edition in editions.items():
            print(f"{edition['work_id']} ({edition_id})")
        return
    selected = [
        (edition_id, edition) for edition_id, edition in editions.items()
        if args.selection in (edition_id, edition["work_id"])
    ]
    if not selected:
        parser.error("choose a registered work or edition (see --list)")
    try:
        for edition_id, edition in selected:
            work = works[edition["work_id"]]
            acquire_source(edition)
            files = write_edition(edition_id, edition, work)
            sections = validate_edition(edition_id, edition, work)
            directory = next(iter(files)).parent.relative_to(ROOT)
            print(f"{directory} ({len(files)} Markdown files, {sections} sections validated)")
        print(f"Validated {validate_links()} internal Markdown links.")
    except (KeyError, OSError, ValueError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
