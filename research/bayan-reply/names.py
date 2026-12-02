"""Count name spellings and following words by edition-defined source unit."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from scan import words


NAMES = ("جواد", "وهاب")


def persian_gates(path):
    # Count the Word export's printed chapter headings, plus its opening text.
    # A numbered page marker is a locator rather than a word.
    page = gate = "1"
    parts = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        page_marker = re.fullmatch(r"ص\s+(\d+)", line)
        if page_marker:
            page = str(int(page_marker[1]))
        elif line.startswith("الباب ") and "من الواحد" in line:
            if parts:
                yield gate, gate, parts
            gate = f"{page} {line}"
            parts = [(page, line)]
        elif line and not line.startswith("شماره 62"):
            parts.append((page, line))
    if parts:
        yield gate, gate, parts


def additional_tablets(path):
    body = ET.parse(path).getroot().find("{*}body")
    entries = [row for row in body[0][0] if row.get("class") == "xc dd"]
    if len(entries) != 875:
        raise ValueError(f"Expected 875 entries, saw {len(entries)}")
    for number, entry in enumerate(entries, 1):
        paragraphs = []
        for paragraph in entry.findall(".//{*}p"):
            anchor = paragraph.find("{*}a[@class='sf']")
            if (anchor is not None and paragraph.get("class") != "re"
                    and paragraph.find(".//{*}a[@class='jc']") is None):
                paragraphs.append((anchor.get("id"), "".join(paragraph.itertext())))
        for anchor, text in paragraphs:
            yield str(number), anchor, [(anchor, text)]


def quran_verses(path):
    suras = json.loads(path.read_text(encoding="utf-8"))
    if len(suras) != 114:
        raise ValueError("Expected 114 suras")
    for sura in suras:
        for verse in sura["verses"]:
            locator = f"{sura['id']}:{verse['id']}"
            yield str(sura["id"]), locator, [(locator, verse["text"])]


def count(rows):
    # Primary counts use exact bare or al-prefixed words after the shared Arabic
    # spelling normalization. They do not count attached conjunctions or
    # prepositions, accusative alif, cognates, or semantic attributions. Each
    # hit is an occurrence even when the word identifies a human. The
    # accusative-alif diagnostic is reported separately, with no family search.
    # Following words never cross a Persian gate, tablet paragraph, or verse.
    exact = {word: name for name in NAMES for word in (name, "ال" + name)}
    alif = {name + "ا": name for name in NAMES}
    hits = {name: [] for name in NAMES}
    accusative = {name: [] for name in NAMES}
    for entry, unit, lines in rows:
        tokens = [(word, locator) for locator, line in lines for word in words(line)]
        for index, (word, locator) in enumerate(tokens):
            if word not in exact and word not in alif:
                continue
            next_word = tokens[index + 1][0] if index + 1 < len(tokens) else None
            target = hits[exact[word]] if word in exact else accusative[alif[word]]
            target.append({"entry": entry, "unit": unit, "locator": locator, "word": word,
                           "following_word": next_word,
                           "context": " ".join(w for w, _ in tokens[max(index - 3, 0):index + 4])})

    results = {}
    for name, rows in hits.items():
        next_words = Counter(row["following_word"] for row in rows if row["following_word"])
        results[name] = {"exact_occurrences": len(rows),
                         "forms": dict(Counter(row["word"] for row in rows)),
                         "distinct_entries": len({row["entry"] for row in rows}),
                         "distinct_units": len({row["unit"] for row in rows}),
                         "distinct_following_words": len(next_words),
                         "following_words": dict(next_words),
                         "at_unit_end": sum(row["following_word"] is None for row in rows),
                         "hits": rows, "accusative_alif_hits": accusative[name]}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("persian_bayan", type=Path)
    parser.add_argument("additional_tablets", type=Path)
    parser.add_argument("quran", type=Path)
    args = parser.parse_args()
    readers = {"persian_bayan": persian_gates, "additional_tablets": additional_tablets,
               "quran": quran_verses}
    result = {name: {"sha256": sha256(path.read_bytes()).hexdigest(),
                     "names": count(readers[name](path))}
              for name, path in vars(args).items()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
