# Corpus format

Reading notes use UTF-8 Markdown with flat YAML front matter. A short work fits in one note. Split longer works at established textual divisions such as books or questions. Use relative Markdown links in vault indexes.

## Catalogue and reading notes

- `metadata/works.yaml` records the stable work and author IDs, title, original language, authorship status and supporting evidence. Use `authentic`, `disputed`, `spurious`, or `unassessed`. List disputed and spurious attributions separately in author indexes. Retain external catalogue IDs such as CTS URNs when available.
- `metadata/editions.yaml` records each edition’s full citation, editor and translator where known, language, text role, machine-readable input, provenance, and rights evidence. Cite the exact digital version by upstream commit, release, or pinned snapshot and a SHA-256 digest. Record rights for the historical edition, digital source, and translation as applicable, with jurisdictions for public-domain determinations and attribution terms for licenses.
- Reading notes identify the schema version, title, author, work, edition, language, text role and passage range. They also surface the bibliographic citation, translator, input version, digest and rights status. Use language tags such as `la`, `grc`, `en` and `pt`.
- Put formal reference maps under `metadata/passages/` and personal notes under `vault/annotations/`. Keep commentary and interpretation outside the primary reading notes.

The pilot’s `sectioned-text-v1` input is UTF-8 plain text. Start a section with `[locator] Printed heading` on its own line and separate paragraphs with blank lines. The converter carries the heading and paragraphs into the note. The manifest pins the input digest and expected section order.

The `bibliotheca-summa-html` input reads the cited article from the downloaded HTML and preserves its paragraphs and argument order. The catalogue records the exact article, download URL, SHA-256 and expected section order. The checksum covers the source article element. The importer normalizes whitespace and carries inline emphasis into Markdown.

The `summa-indexed-text` format reads a bulk UTF-8 edition and the publisher’s question and article inventory. Both inputs are pinned to one Git revision and checked by SHA-256. The importer preserves the prologues, question introductions, treatise labels, and article paragraphs. It unwraps hard-wrapped lines and removes decorative rules. Article headings carry canonical references. Repeated argument labels remain in the text under the first matching argument heading. Absent labels and inline variants follow the source.

The edition records document source citation discrepancies. Generated headings follow the inventory, with the source headings retained next to any discrepant citation. The supplement is a posthumous compilation and has its own provenance and provisional status. [Supplement source and OCR notes](https://bibliothecacatholica.com/summa/supp/)

## Passage identifiers

| Identifier | Scope |
| --- | --- |
| `aristotle/nicomachean-ethics#1094a1` | Bekker page, column and line |
| `plato/republic#327a` | Stephanus page and section |
| `aquinas/summa-theologiae#i.q2.a3.ad1` | Part, question, article and first reply |
| `aquinas/de-ente-et-essentia/parma-1865/la#c3` | The third chapter in the Parma Latin edition |

Use `author/work#locator` for references reliably shared across editions, and `author/work/edition/language#locator` for edition-specific ones. Use the greatest precision the source actually supports. For scholastic articles, retain the source order and distinguish `obj1`, `sed-contra`, `respondeo` and `ad1` where present. For translated passages, allow one-to-many mappings and record unverified or unmatched spans explicitly when adding an alignment. Preserve upstream references alongside corpus IDs.

The pilot map uses Parma’s printed chapters and records their relation to the six-chapter convention. IDs are catalogue references independent of Markdown link fragments. Heading links are checked against the current reading notes.
