<p align="center">
  <img src="assets/corpus-philosophicum.png" width="184" alt="Corpus Philosophicum seal, a gold open codex on a dark green field">
</p>

<h1 align="center">Corpus Philosophicum</h1>

<p align="center">
  <strong><em>Ad fontes, ad sapientiam.</em></strong><br>
  <em>To the sources, to wisdom.</em>
</p>

<p align="center">
  An open library of primary philosophical texts.<br>
  Read in Obsidian, cite by passage, and rebuild from pinned editions.
</p>

<p align="center">
  <a href="vault/Home.md"><strong>Browse the vault</strong></a>
  · <a href="#build-a-work">Build a work</a>
  · <a href="#sources-and-rights">Sources and rights</a>
</p>

---

## Read the corpus

Start with Aquinas. Open `vault/` in Obsidian or follow the reading indexes on GitHub.

| Work | Edition | Coverage |
| --- | --- | --- |
| [*De ente et essentia*](vault/corpus/aquinas/de-ente-et-essentia/index.md) | Latin · Parma, 1865 | Prologue and seven chapters, with a map to the six-chapter convention |
| [*Summa theologiae*](vault/corpus/aquinas/summa-theologiae/index.md) | English · Dominican translation | All four divisions of Aquinas’s unfinished work, plus a provisional Supplement |
| [*Summa theologiae*, Latin](https://www.corpusthomisticum.org/iopera.html) | Leonine text · Corpus Thomisticum | External reading edition linked from the vault |

<details>
<summary><strong>Inside the English Summa · 611 questions and 3,115 articles</strong></summary>

| Part | Questions | Articles |
| --- | ---: | ---: |
| *Prima Pars* | 119 | 584 |
| *Prima Secundae* | 114 | 619 |
| *Secunda Secundae* | 189 | 917 |
| *Tertia Pars* | 90 | 549 |
| Supplement · provisional | 99 | 446 |
| **Total** | **611** | **3,115** |

The Supplement is a posthumous compilation. Its source reports 328 OCR-flagged blocks and excludes the two printed appendices. [Supplement edition notes](https://bibliothecacatholica.com/summa/supp/)

</details>

## Build a work

Set up Python 3.10 or later once.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

List the available editions, then build by work ID or edition ID.

```sh
python scripts/build.py --list
python scripts/build.py summa-theologiae
python scripts/build.py de-ente-et-essentia
```

The build downloads pinned inputs on first use, verifies their SHA-256 checksums, generates Markdown, and validates coverage and links. Later builds reuse the local cache. The Parma input is included in the repository and builds offline from the start.

## Sources and rights

- [Edition catalogue](metadata/editions.yaml) records the edition, translator, source pin, checksum, and rights for each import.
- [Format and passage references](docs/format.md) explains the note schema and identifiers such as `i.q2.a3`.
- [Parma pilot audit](docs/parma-pilot.md) documents the Latin source and its known limitations.
- [Source review](docs/sources.md) records candidate sources for Aquinas, Aristotle, and Plato.
- [Software license](LICENSE) and [content rights](CONTENT-LICENSES.md) describe the terms for code and texts.

Personal annotations belong in `vault/annotations/`, where new notes are ignored by Git.
