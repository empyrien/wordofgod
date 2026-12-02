"""Locate the reflection passages in the Bahá’í Reference Library's Arabic Fire Tablet."""

import argparse
import hashlib
import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.parts = None
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.parts = []
            self.anchor = None
        elif tag == "a" and self.parts is not None:
            link_id = dict(attrs).get("id")
            if link_id and link_id.isdecimal():
                self.anchor = link_id

    def handle_data(self, data):
        if self.parts is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.parts is not None:
            if self.anchor:
                self.rows.append((self.anchor, " ".join("".join(self.parts).split())))
            self.parts = None


def tokens(line):
    line = unicodedata.normalize("NFKC", line).translate(str.maketrans("یکى", "يكي"))
    bare = "".join(c for c in line if unicodedata.category(c) not in {"Mn", "Cf"})
    return re.findall(r"[^\W\d_]+", bare)


def trace(source):
    parser = Paragraphs()
    parser.feed(source)
    by_id = dict(parser.rows)
    if len(by_id) != len(parser.rows):
        raise ValueError("Duplicate paragraph identifiers in this page.")
    anchors = list(by_id)
    start = anchors.index("301790791")                 # first invocation
    end = anchors.index("291915405") + 1               # end of the work
    text = {key: by_id[key] for key in anchors[start:end]}
    lines = list(text)
    lament_start = lines.index("301790796")            # first lament
    reply = lines.index("329537462")                   # reply to the Supreme Pen
    without_where = []
    matches = []
    for index, (anchor, line) in enumerate(text.items()):
        words = tokens(line)
        if lament_start <= index < reply and "اين" not in words:
            without_where.append({"lament": index - lament_start + 1, "anchor": anchor})
        for pos, word in enumerate(words):
            if "تفكر" not in word:
                continue
            matches.append({
                "paragraph": index + 1,
                "anchor": anchor,
                "verb_as_normalized": word,
                "what_befell_follows": words[pos + 1:pos + 3] == ["فيما", "ورد"],
                "read_verb_in_preceding_five_words": any(
                    w in {"يقرء", "يقرأ", "يقرئه", "يقرؤه"} for w in words[max(0, pos - 5):pos]
                ),
            })
    return {
        "source": "https://www.bahai.org/r/301790791",
        "paragraph_text_sha256": hashlib.sha256("\n".join(text.values()).encode()).hexdigest(),
        "paragraphs": len(text),
        "matches": matches,
        "lament_paragraphs": reply - lament_start,
        "lament_paragraphs_without_where": without_where,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("html", type=Path, help="HTML of the full Arabic edition")
    result = trace(cli.parse_args().html.read_text(encoding="utf-8"))
    print(json.dumps(result, ensure_ascii=False, indent=2))
