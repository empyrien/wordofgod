"""Score the two published predictions from UTF-8 exports of the target editions."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blind"))
from predict import normalize

FAMILIES = {"جليل": ("جالل", "جلال"), "جميل": ("جامل", "جمال"), "فضيل": ("فاضل", "فضال")}
MIDDLES = [middle for middle, end in FAMILIES.values()]
SPELLINGS = {
    conjunction + article + form + ending: form
    for trigger, other in FAMILIES.items()
    for form in (trigger, *other)
    for conjunction in ("", "و", "ف")
    for article in ("", "ال")
    for ending in ("", "ا")
}
PAGE_LINE = re.compile(r"^\s*\**\s*ص\s*(\d+)\s*\**\s*$")


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def eights(words):
    return zip(*(words[i:] for i in range(8)))


def references(paths):
    known = set()
    for path in paths:
        if path.suffix == ".xhtml":
            root = ET.parse(path)
            for paragraph in root.findall(".//{*}p"):
                known.update(eights(normalize("".join(paragraph.itertext())).split()))
        else:
            known.update(eights(normalize(path.read_text()).split()))
    return known


def overlap(words, known):
    windows = max(0, len(words) - 7)
    shared = sum(seq in known for seq in eights(words))
    return {"shared_eight_word_windows": shared, "eight_word_windows": windows}


def sacrifice(path, known):
    inside = False
    lines = []
    for line in path.read_text().splitlines():
        bare = normalize(line)
        if bare.startswith("هذه سورة الذبح"):
            inside = True
        elif inside and bare.startswith("هذه سورة البيان"):
            break
        elif inside and not PAGE_LINE.fullmatch(line):
            lines.append(line)
    else:
        raise ValueError("Missing end rubric of the Surah of the Sacrifice")
    words = normalize(" ".join(lines)).split()
    forms = [SPELLINGS.get(word) for word in words]
    counts = Counter(forms)
    if not words or words[:3] != ["هو", "الباقي", "البديع"]:
        raise ValueError("Unexpected Arabic invocation at the start of the tablet")
    return dict(words=len(words), **overlap(words, known),
                counts={word: counts[word] for family, other in FAMILIES.items()
                        for word in (family, *other)},
                ordered_triples=sum(forms[i:i+3] == MIDDLES for i in range(len(forms)-2)))


def pages(path):
    page = None
    words = []
    for line in path.read_text().splitlines():
        marker = PAGE_LINE.fullmatch(line)
        if marker:
            if page:
                yield page, words
            page, words = int(marker[1]), []
            continue
        if not page:
            continue
        # Starred parentheticals in this edition supply editorial variant readings.
        bare = normalize(re.sub(r"\(\*.*?\*\)", "", line))
        if bare.startswith("مناجات ") and len(bare.split()) <= 6:
            continue
        words.extend(bare.split())
    if page:
        yield page, words


def continuation(path, known):
    excluded = []
    for page, words in pages(path):
        for i, word in enumerate(words):
            trigger = SPELLINGS.get(word)
            if trigger not in FAMILIES or i + 19 >= len(words):
                continue
            check = overlap(words, known)
            if 5 * check["shared_eight_word_windows"] >= check["eight_word_windows"]:
                excluded.append(page)
                break
            middle, end = FAMILIES[trigger]
            tail = words[i+1:i+20]
            forms = [SPELLINGS.get(w) for w in tail]
            return dict(page=page, page_word=i+1, page_length=len(words),
                        overlap_exclusions=excluded, **check, trigger=word,
                        middle_prediction=middle, endpoint_prediction=end,
                        following_word=tail[0], last_word_in_window=tail[-1],
                        window_words=len(tail), middle_hits=forms.count(middle),
                        endpoint_hits=forms.count(end))
    return dict(page=None, overlap_exclusions=excluded)


def source_prayer(path):
    included = ET.parse(path).find(".//{*}body")[0][0]
    prayer, = [s for s in included if s.find(".//{*}a[@id='281762148']") is not None]
    rows = []
    hits = []
    for paragraph in prayer.findall(".//{*}p"):
        opening, refrain, _ = normalize("".join(paragraph.itertext())).partition("انت الكافي")
        if refrain and opening.startswith("بك يا "):
            names = [n.strip() for n in opening.split("بك يا ")[1:]]
            if len(names) == 3:
                rows.append(names)
                for slot, name in enumerate(names, 1):
                    if name in MIDDLES:
                        hits.append(dict(invocation=len(rows), slot=slot, word=name,
                                         anchor=paragraph.find("{*}a[@class='sf']").get("id")))
    return dict(three_name_invocations=len(rows), exact_middle_form_hits=hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vol37", type=Path)
    parser.add_argument("vol49", type=Path)
    parser.add_argument("references", nargs="+", type=Path)
    args = parser.parse_args()
    known = references(args.references)
    collection, = [p for p in args.references if p.name == "additional-tablets-bahaullah.xhtml"]
    output = dict(target_exports_sha256=[fingerprint(p) for p in (args.vol37, args.vol49)],
                  reference_files={p.name: fingerprint(p) for p in sorted(args.references)},
                  A=sacrifice(args.vol37, known), B=continuation(args.vol49, known),
                  retrospective_source_prayer=source_prayer(collection))
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
