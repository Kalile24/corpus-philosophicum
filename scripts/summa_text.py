"""Read the pinned English Summa text using its published block inventory."""

import json
import re

from catalog import ROOT, source_path, verify_digest


ARTICLE = re.compile(
    r".+?\[(?:([IV-]+|Suppl\.)[,.]?\s*)?Q[.,]+\s*(\d+)[,.]\s*"
    r"(?:Art\.?|A\.)\s*(\d*)\]", re.DOTALL
)
RULE = re.compile(r"(?m)^_{5,}[ \t]*$")
ROLE = re.compile(
    r"^(?:Reply Obj\. (\d+):|(?:Objection|Obj\.) (\d+):|"
    r"(_?On the contrary\b)|(_?I answer (?:that|with)\b))",
    re.IGNORECASE,
)


def paragraphs(blocks):
    return [clean for block in blocks if (clean := " ".join(RULE.sub("", block).split()))]


def article_body(blocks, reference):
    body = []
    seen = set()
    for paragraph in paragraphs(blocks):
        match = ROLE.match(paragraph)
        if match:
            reply, objection, contrary, _ = match.groups()
            if reply:
                locator, name = f"ad{reply}", f"Reply to objection {reply}"
            elif objection:
                locator, name = f"obj{objection}", f"Objection {objection}"
            elif contrary:
                locator, name = "sed-contra", "On the contrary"
            else:
                locator, name = "respondeo", "Response"
            if locator not in seen:
                seen.add(locator)
                body.append(f"### {reference}.{locator} · {name}")
        body.append(paragraph)
    return body


def read_part(edition):
    source = edition["source"]
    text = source_path(edition).read_bytes()
    verify_digest(text, source["sha256"], source["path"])
    inventory = source["inventory"]
    data = (ROOT / inventory["path"]).read_bytes()
    verify_digest(data, inventory["sha256"], inventory["path"])
    part = next(p for p in json.loads(data)["parts"] if p["token"] == source["part"])
    blocks = re.split(r"\n\s*\n", text.decode("utf-8").replace("\r\n", "\n").strip())
    questions = part["questions"]
    if (
        len(blocks) != part["blocks"]
        or [q["n"] for q in questions] != list(range(1, source["questions"] + 1))
        or sum(len(q["articles"]) for q in questions) != source["articles"]
    ):
        raise ValueError(f"{source['part']}: source or inventory has unexpected coverage")
    return blocks, part


def read_documents(edition):
    blocks, part = read_part(edition)
    source = edition["source"]
    token = part["token"]
    prefix = token.lower().rstrip(".")
    documents = []
    headings = {item["heading"] for item in part["treatises"]}
    if token == "III":
        # The index treats the first treatise label as part of the prologue.
        headings.add(part["questions"][0]["heading"] - 1)
    first_question = part["questions"][0]["heading"]
    cursor = part["start"] + 1 if token != "III" else first_question - 1
    prologue = part["prologue"]
    if token == "I":
        heading = max(i for i in range(part["start"]) if blocks[i] == "PROLOGUE")
        prologue = [heading + 1, blocks.index("SUMMA THEOLOGICA", heading + 1) - 1]
    if prologue:
        start, end = prologue
        prose = paragraphs(blocks[i] for i in range(start, end + 1) if i not in headings)
        documents.append(("prologue.md", "Prologue", f"{prefix}.pr", f"{prefix}.pr", prose))
        if token == "I-II":
            # The opening treatise and prologue both precede Question 1.
            cursor = first_question
    citation_exceptions = source.get("citation_exceptions", {})
    for question in part["questions"]:
        number = question["n"]
        reference = f"{prefix}.q{number}"
        title = f"Question {number} · {question['heading_title']}"
        start = question["heading"]
        has_number = blocks[start] == f"QUESTION {number}"
        numberless = blocks[start] == source.get("numberless_questions", {}).get(number)
        if (
            not (has_number or numberless)
            or start < cursor
            or not set(range(cursor, start)) <= headings
        ):
            raise ValueError(f"{reference}: question boundary mismatch")
        articles = question["articles"]
        if not articles or [a["n"] for a in articles] != list(range(1, len(articles) + 1)):
            raise ValueError(f"{reference}: article coverage mismatch")
        first_article = articles[0]
        intro_end = first_article["start"] if first_article.get("untitled") else first_article["heading"]
        body = paragraphs(blocks[cursor:start] + blocks[start + has_number:intro_end])
        if number == 1 and token == "I-II":
            body[:0] = paragraphs(blocks[i] for i in sorted(headings) if i < first_question)
        cursor = articles[0]["heading"]
        for article in articles:
            n = article["n"]
            article_ref = f"{reference}.a{n}"
            heading, start, end = article["heading"], article["start"], article["end"]
            match = ARTICLE.fullmatch(blocks[heading])
            if article.get("untitled"):
                citation_matches = len(articles) == 1 and blocks[heading] == f"QUESTION {number}"
                heading_text = ""
            else:
                citation_matches = (
                    match is not None
                    and (match[1] is None or match[1] == token)
                    and int(match[2]) == number
                    and (int(match[3]) == n if match[3] else len(articles) == n == 1)
                )
                if article_ref in citation_exceptions:
                    citation_matches = blocks[heading] == citation_exceptions[article_ref]
                heading_text = " ".join(paragraphs(blocks[heading + 1:start]))
            if (
                heading != cursor
                or not citation_matches
                or not heading < start <= end < len(blocks)
            ):
                raise ValueError(f"{article_ref}: article boundary mismatch")
            heading_text = " ".join(paragraphs(blocks[heading + 1:start]))
            body.append(f"## {article_ref} · {article['title']}")
            if article_ref in citation_exceptions:
                body.append(f"*Source heading:* {blocks[heading]}")
            if heading_text and heading_text != article["title"]:
                body.extend(paragraphs(blocks[heading + 1:start]))
            body.extend(article_body(blocks[start:end + 1], article_ref))
            cursor = end + 1
        if cursor != question["end"] + 1:
            raise ValueError(f"{reference}: question end mismatch")
        documents.append((f"q{number:03}.md", title, reference, article_ref, body))
    if cursor != part["end"]:
        raise ValueError(f"{token}: unaccounted ending blocks")
    return documents
