"""Read the structured article text published by Bibliotheca Catholica."""

from html.parser import HTMLParser
import re


def article_fragment(data, citation):
    label = f'aria-label="{citation}"'.encode("utf-8")
    matches = [
        match[0]
        for match in re.finditer(rb"(<article\b[^>]*>).*?</article>", data, re.DOTALL)
        if label in match[1]
    ]
    if len(matches) != 1:
        raise ValueError(f"{citation}: expected one article in the source HTML")
    return matches[0]


class ArticleParser(HTMLParser):
    def __init__(self, citation):
        super().__init__()
        self.citation = citation
        self.active = False
        self.matches = 0
        self.group = None
        self.paragraph = None
        self.groups = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "article" and "summa-a" in classes and attrs.get("aria-label") == self.citation:
            self.active = True
            self.matches += 1
        if not self.active:
            return
        if tag == "section":
            self.group = classes[-1] if classes else ""
            self.groups.append((self.group, []))
        if self.group is not None and tag == "p":
            self.paragraph = []
        if self.paragraph is not None and tag == "em":
            self.paragraph.append("*")

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph.append(data)

    def handle_endtag(self, tag):
        if self.paragraph is not None and tag == "em":
            self.paragraph.append("*")
        if tag == "p" and self.paragraph is not None:
            self.groups[-1][1].append(" ".join("".join(self.paragraph).split()))
            self.paragraph = None
        if tag == "section":
            self.group = None
        if tag == "article":
            self.active = False


def parse_article(html, citation):
    parser = ArticleParser(citation)
    parser.feed(html)
    parser.close()
    expected = ["disp-obj", "disp-sed", "disp-resp", "disp-reply"]
    if parser.matches != 1 or [name for name, _ in parser.groups] != expected:
        raise ValueError(f"{citation}: unexpected article structure")
    sections = []
    for name, paragraphs in parser.groups:
        if name == "disp-sed":
            sections.append(("sed-contra", "On the contrary", paragraphs))
        elif name == "disp-resp":
            sections.append(("respondeo", "I answer that", paragraphs))
        else:
            base, heading = ("obj", "Objection") if name == "disp-obj" else ("ad", "Reply to objection")
            for paragraph in paragraphs:
                match = re.match(r"(?:Objection|Obj\.|Reply Obj\.) (\d+):", paragraph)
                if not match:
                    raise ValueError(f"{citation}: missing numbered objection or reply")
                number = match[1]
                sections.append((f"{base}{number}", f"{heading} {number}", [paragraph]))
    return sections
