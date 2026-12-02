"""Find the Persian Bayán III.13's frozen phrase anchors in complete texts."""

import argparse
from collections import defaultdict
from hashlib import sha256
from html import unescape
from itertools import permutations
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET

ANCHORS = {
    "A": "فانكم انتم لانفسكم تمهدون",
    "B": "اننى انا نقطة البيان من قبل",
    "C": "كمثل ما يدل المرآت على شمس السّماء",
    "formula": "اننى انا اللّه لا اله الا",
    "formula7": "اننى انا اللّه لا اله الا انا",
}
FOLD = str.maketrans("ٱأإآکیکى", "ااااكيكي")
SPAN = 700


def words(raw):
    text = unicodedata.normalize("NFC", raw).translate(FOLD)
    text = "".join(c for c in text if c != "ـ" and not unicodedata.category(c).startswith("M"))
    return re.findall("[ء-غف-يپچژگ]+", text)


def xhtml(path):
    body = ET.parse(path).getroot().find("{*}body")
    for p in body.findall(".//{*}p"):
        locator = p.find("{*}a[@class='sf']")
        if (locator is not None and p.get("class") != "re"
                and p.find(".//{*}a[@class='jc']") is None):
            yield locator.get("id"), "".join(p.itertext())


def quran(path):
    for surah in json.loads(path.read_text()):
        for verse in surah["verses"]:
            yield f"{surah['id']}:{verse['id']}", verse["text"]


def model_reply(path):
    text = path.read_text()
    begin = "و او در جواب نازل ميفرمايد من عند اللّه نه از قول خود "
    end = "مختصر نموده و سئوالات خود را"
    yield "94", text.split(begin, 1)[1].split(end, 1)[0].strip()


def ocean(path):
    source = path.read_text()
    body = source.split('<div class="tablet-content nuxt-content">', 1)[1].split("<ol>", 1)[0]
    body = re.sub(r"</p>", "\n", body)
    body = unescape(re.sub(r"<[^>]*>", "", body)).strip()
    opening, body = body.split("\n", 1)
    assert words(opening) == words("هو الله المستعان")
    parts = re.split(r"\[([0-9۰-۹٠-٩]+)\]", body)
    yield "1", parts[0]
    for label, text in zip(parts[1::2], parts[2::2]):
        yield str(int(label)), text


def scan(rows):
    tokens, locators = [], []
    for locator, text in rows:
        segment = words(text)
        tokens.extend(segment)
        locators.extend([locator] * len(segment))

    index = defaultdict(list)
    for position, token in enumerate(tokens):
        index[token].append(position)

    def describe(start, end):
        return {"start": start + 1, "end": end,
                "start_locator": locators[start], "end_locator": locators[end - 1],
                "text": " ".join(tokens[start:end])}

    matches, prefixes, intervals = {}, {}, {}
    for key, raw in ANCHORS.items():
        anchor = words(raw)
        intervals[key] = []
        lengths = defaultdict(list)
        for start in index[anchor[0]]:
            prefix = 0
            for expected, actual in zip(anchor, tokens[start:start + len(anchor)]):
                if expected != actual:
                    break
                prefix += 1
            lengths[prefix].append(start)
            if prefix == len(anchor):
                intervals[key].append((start, start + prefix))
        best = max(lengths, default=0)
        prefixes[key] = {"length": best, "count": len(lengths[best]),
                         "first_10": [describe(start, start + best) for start in lengths[best][:10]]}
        matches[key] = [describe(s, e) for s, e in intervals[key]]

    sequences = {}
    for a, b, c in permutations("ABC"):
        sequences[a+b+c] = [
            [describe(s, e), describe(t, u), describe(v, w)]
            for s, e in intervals[a] for t, u in intervals[b] for v, w in intervals[c]
            if e <= t and u <= v and w - s - 1 <= SPAN
        ]

    return {"tokens": len(tokens), "locators": len(set(locators)),
            "first_words": tokens[:12], "matches": matches,
            "prefixes": prefixes, "sequences_any_voice": sequences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--quran", type=Path, required=True)
    parser.add_argument("--iqan", type=Path, required=True)
    parser.add_argument("--gems", type=Path, required=True)
    parser.add_argument("--epistle", type=Path, required=True)
    parser.add_argument("--target", type=Path)
    args = parser.parse_args()
    inputs = {"source": (args.source, model_reply), "quran": (args.quran, quran),
              "iqan": (args.iqan, xhtml), "gems": (args.gems, xhtml),
              "epistle": (args.epistle, xhtml)}
    if args.target:
        inputs["target"] = (args.target, ocean)

    findings = {key: dict(scan(reader(path)), sha256=sha256(path.read_bytes()).hexdigest())
                for key, (path, reader) in inputs.items()}
    assert len(findings["source"]["sequences_any_voice"]["ABC"]) == 1
    positive = [hit for hit in findings["quran"]["matches"]["formula7"] if hit["start_locator"] == "20:14"]
    assert len(positive) == 1
    args.output.write_text(json.dumps(findings, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
