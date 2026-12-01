"""Check Persian Hidden Words 77 and 51 against INBA 3 and quran-json 3.1.2."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from header_review import HEADING

INPUTS = {
    "hidden": "fdb9d60b21f6becf690bffc270c590ff0623d00cef923259699f9350ebd943f0",
    "inba": "7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189",
    "quran": "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4",
}
QURAN_URL = "https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json"
CLAUSE = "انّا کنّا شهدآء علی ما فعلوا و حینئذ کانوا یفعلون"
CONTROLS = ["انتم الفقرآء", "و اللّه هو الغنیّ"]
FOLD = str.maketrans("أإآٱیکى", "اااايكي")
ARABIC_WORD = re.compile(r"[ابتثجحخدذرزسشصضطظعغفقكلمنهويءؤئة]+")


def tokens(text):
    text = unicodedata.normalize("NFKC", text).translate(FOLD)
    plain = "".join(c for c in text if not unicodedata.category(c).startswith("M")
                    and c != "ـ" and not "\u06d6" <= c <= "\u06ed")
    result = []
    pending = ""
    for word in ARABIC_WORD.findall(plain):
        if word == "و":
            pending += word
        else:
            result.append(pending + word)
            pending = ""
    if pending:
        result.append(pending)
    return result


def target_paragraph(root, number, anchor):
    matches = []
    for group in root.iter():
        if len(group) != 3 or group[0].get("class") != "zd xc" or group[2].get("class") != "zd":
            continue
        if any(a.get("id") == anchor for a in group[2]):
            printed = "".join(group[0].itertext()).strip()
            if int(printed) != number:
                raise ValueError(f"Body anchor {anchor} belongs to {printed}, expected {number}")
            matches.append("".join(group[2].itertext()).strip())
    if len(matches) != 1:
        raise ValueError(f"Expected one Hidden Words paragraph {number} with body anchor {anchor}")
    return matches[0]


def inba_segments(text):
    headings = list(HEADING.finditer(text))
    if len(headings) != 111 or text.count("قد تمّ بعون اللّه و حُسن توفيقه هذا الكتاب") != 1:
        raise ValueError("INBA headings or final colophon changed")
    text = text.split("قد تمّ بعون اللّه و حُسن توفيقه هذا الكتاب")[0]
    segments = []
    for i, heading in enumerate(headings, 1):
        end = headings[i].start() if i < len(headings) else len(text)
        body = re.sub(r"(?:^|\s)ص\s*\d+\b", " ", text[heading.end():end])
        body = re.sub(r"\(\s*[\d*؟عص]+\s*\)", " ", body)
        segment = 0
        for raw in body.split("*"):
            unit = tokens(raw)
            if unit:
                segment += 1
                segments.append((f"{i}:{segment}", unit))
    return segments


def quran_verses(data):
    if [c["id"] for c in data] != list(range(1, 115)):
        raise ValueError("Expected 114 ordered surahs")
    units = []
    for chapter in data:
        if [v["id"] for v in chapter["verses"]] != list(range(1, chapter["total_verses"] + 1)):
            raise ValueError(f"Verse numbering changed in surah {chapter['id']}")
        units.extend((f"{chapter['id']}:{v['id']}", tokens(v["text"])) for v in chapter["verses"])
    if len(units) != 6236:
        raise ValueError("Expected 6,236 verses")
    return units


def compare(query, units):
    for size in range(len(query), 0, -1):
        runs = {tuple(query[i:i + size]) for i in range(len(query) - size + 1)}
        matches = defaultdict(list)
        for ref, words in units:
            for i in range(len(words) - size + 1):
                run = tuple(words[i:i + size])
                if run in runs:
                    matches[" ".join(run)].append([ref, i + 1])
        if matches:
            unit_count = len({ref for hits in matches.values() for ref, _ in hits})
            return {"full_match_units": unit_count if size == len(query) else 0,
                    "longest_run_tokens": size, "tied_units": unit_count,
                    "locations_by_run": dict(sorted(matches.items()))}
    return {"full_match_units": 0, "longest_run_tokens": 0, "tied_units": 0, "locations_by_run": {}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in INPUTS:
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    data = {name: getattr(args, name).read_bytes() for name in INPUTS}
    if {name: hashlib.sha256(blob).hexdigest() for name, blob in data.items()} != INPUTS:
        raise ValueError("Source hash mismatch; see the reproduction instructions")
    root = ET.fromstring(data["hidden"])
    p77 = target_paragraph(root, 77, "120726111")
    p51 = target_paragraph(root, 51, "893468464")
    if not p77.endswith("زیاده بر این جایز نه " + CLAUSE) or any(p51.count(c) != 1 for c in CONTROLS):
        raise ValueError("Expected switch cue or quotation missing")
    quran = json.loads(data["quran"])
    corpora = {"qayyum": inba_segments(data["inba"].decode()), "quran": quran_verses(quran)}
    results = {}
    for name, raw in [("P77", CLAUSE), ("P51_first", CONTROLS[0]), ("P51_second", CONTROLS[1])]:
        query = tokens(raw)
        results[name] = {"written": raw, "normalized_tokens": query,
                         **{corpus: compare(query, units) for corpus, units in corpora.items()}}
    output = {"source_sha256": INPUTS, "quran_url": QURAN_URL,
              "verified_persian_body_anchors": {"51": "893468464", "77": "120726111"},
              "protocol_sha256": hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest(),
              "coverage_units": {name: len(units) for name, units in corpora.items()},
              "locator_format": "[chapter:segment or surah:verse, 1-based normalized token offset]",
              "quran_35_15_as_published": quran[34]["verses"][14]["text"],
              "queries": results}
    (HERE / "results.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")
    for name, result in results.items():
        for source in corpora:
            match = result[source]
            print(name, source, match["full_match_units"], match["longest_run_tokens"], match["tied_units"])


if __name__ == "__main__":
    main()
