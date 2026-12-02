"""Score both meanings of 'word pointer' from the registered editions."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from html.parser import HTMLParser
from itertools import permutations
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "blind"))
sys.path.insert(0, str(ROOT / "aqdas"))
from predict import normalize
from original import VALUES

NUMBERS = {**VALUES, "ؤ": 6, "ئ": 10, "پ": 2, "چ": 3, "ژ": 7, "گ": 20}
OPENING = "شهد الله انه لا".split()
BAYAN = "بسم الله الامنع الاقدس".split()
QURAN = "بسم الله الرحمن الرحيم".split()
INCIPIT = "الحمد لله الذي خلق الحروفات"


@lru_cache(maxsize=None)
def value(word):
    if all(c in NUMBERS for c in word):
        return sum(NUMBERS[c] for c in word)
    return None


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.paragraphs = []

    def handle_starttag(self, tag, attrs):
        if tag == "p" and "diacritic-density" in dict(attrs).get("class", ""):
            self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.current is not None:
            self.paragraphs.append(normalize("".join(self.current)).split())
            self.current = None


def primary(path):
    parser = Paragraphs()
    parser.feed(path.read_text())
    # The website repeats the catalogue incipit below the closing prayer.
    ends = [i for i, words in enumerate(parser.paragraphs) if words[-4:] == ["القادر", "المعطي", "العزيز", "المحبوب"]]
    if len(ends) != 1:
        raise ValueError("Could not bound the closing prayer")
    pars = parser.paragraphs[:ends[0]+1]
    if not " ".join(pars[0]).startswith(INCIPIT):
        raise ValueError("Unexpected boundaries of the commentary")
    return [(str(i), words) for i, words in enumerate(pars, 1)]


def secondary_excerpt(path):
    words = []
    for line in path.read_text().splitlines():
        line = normalize(line)
        if line == "ص":
            continue
        if words or line.startswith(INCIPIT):
            words.extend(line.split())
        if len(words) >= max(map(value, QURAN + BAYAN)):
            return words
    raise ValueError("Could not locate the opening of the second witness")


def tablets(path):
    raw = ET.parse(path).find(".//{*}body")[0][0]
    entries = [s for s in raw if s.get("class") == "xc dd"]
    if len(entries) != 875:
        raise ValueError("Unexpected Additional Tablets collection")
    for i, entry in enumerate(entries, 1):
        for p in entry.findall(".//{*}p"):
            a = p.find("{*}a[@class='sf']")
            if a is not None and p.find(".//{*}a[@class='jc']") is None:
                yield f"{i}/{a.get('id')}", normalize("".join(p.itertext())).split()


def locate(words, key):
    selected = [words[value(k)-1] for k in key]
    successes = [a == b for a, b in zip(selected, OPENING)]
    return dict(addresses=list(map(value, key)), words=selected, correct=successes,
                correct_in_permutations=sorted(sum(w == p for w, p in zip(perm, OPENING))
                                               for perm in permutations(selected)))


def signature(paragraphs):
    key = tuple(map(value, OPENING))
    orders = list(permutations(key))
    counts = dict.fromkeys(orders, 0)
    candidate = Counter()
    matches = []
    total_words = unmapped = 0
    for loc, words in paragraphs:
        vals = list(map(value, words))
        total_words += len(vals)
        unmapped += vals.count(None)
        candidate.update(w for w, n in zip(words, vals) if n == key[0])
        for i, seq in enumerate(zip(vals, vals[1:], vals[2:], vals[3:])):
            if seq in counts:
                counts[seq] += 1
                if seq == key:
                    matches.append(dict(paragraph=loc, word=i+1, words=words[i:i+4]))
    return dict(words=total_words, unvalued_words=unmapped, first_word_values=dict(candidate),
                matches=matches, orders=[dict(values=o, windows=n) for o, n in counts.items()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("edition_html", "inba36_txt", "additional_xhtml"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    ps = primary(a.edition_html)
    combined = [w for _, words in ps for w in words]
    other = secondary_excerpt(a.inba36_txt)
    control = ["قل"] * max(map(value, BAYAN))
    for address, expected in zip(map(value, BAYAN), OPENING):
        control[address-1] = expected
    assert all(locate(control, BAYAN)["correct"])
    paths = [a.edition_html, a.inba36_txt, a.additional_xhtml]
    print(json.dumps(dict(sha256=[sha256(p.read_bytes()).hexdigest() for p in paths],
                          expected=OPENING, expected_values=list(map(value, OPENING)),
                          commentary_A=locate(combined, BAYAN), inba36_defective_export_A=locate(other, BAYAN),
                          quranic_key_A=locate(combined, QURAN), planted_A=locate(control, BAYAN),
                          commentary_B=signature(ps), additional_B=signature(tablets(a.additional_xhtml))),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
