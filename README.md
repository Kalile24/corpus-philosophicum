# Corpus Philosophicum

An open library of primary philosophical texts in version-controlled Markdown. Open the `vault/` folder as an Obsidian vault and start at [Home](vault/Home.md). The initial edition is the [Latin *De ente et essentia*](vault/corpus/aquinas/de-ente-et-essentia/index.md) of Thomas Aquinas, printed in Parma in 1865.

| Path | Contents |
| --- | --- |
| `vault/corpus/` | Author and work indexes and generated reading notes |
| `vault/annotations/` | Personal notes, ignored by Git |
| `metadata/` | Work attribution, edition provenance, rights, and passage maps |
| `sources/` | Reviewed machine-readable edition inputs |
| `scripts/` | Python acquisition, generation, and validation |
| `docs/` | Corpus format, pilot audit, and source review |

## Reproduce the pilot

Use Python 3.10 or later. The reviewed Latin input and generated Markdown are both included in the repository.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/convert.py parma-1865
python scripts/validate.py
```

The last two commands run offline. Fetch the pinned witnesses into the ignored `.cache/sources/` directory for a source audit. The comparison HTML is documented as provenance. Its live bytes can change.

```sh
python scripts/acquire.py parma-1865 --scans
```

The Latin transcription is a reviewed input. To revise it, compare against the print images, describe the change in the [pilot audit](docs/parma-pilot.md), update the input version and digest in [the edition catalogue](metadata/editions.yaml), regenerate the note, and validate. The acquisition script checks the archive witnesses against their SHA-256 digests.

See the [metadata and citation format](docs/format.md), [source review](docs/sources.md), [software license](LICENSE), and [content rights](CONTENT-LICENSES.md).
