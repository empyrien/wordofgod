"""Trace the seven previously selected Arabic path hits into the English editions.

Usage: python3 english_trace.py AQDAS_EN.xhtml BAB_EXCERPTS_EN.html
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from bab.test_bab import as_text, sections

ROOT = "https://www.bahai.org/library/authoritative-texts/"
AQDAS = ROOT + "bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml"
BAB = ROOT + "the-bab/selections-writings-bab/3"
EXPECTED = {"باب": "BAB", "بهاء": "BAHA"}


def letters(text):
    return re.sub("[^A-Z]", "", unicodedata.normalize("NFKD", text).upper())


def aqdas_units(path):
    units = {}
    paragraphs = ET.parse(path).iter("{http://www.w3.org/1999/xhtml}p")
    for p in paragraphs:
        if len(p) < 2 or p[0].get("class") != "td" or not (p[0].text or "").isdigit():
            continue
        unit = int(p[0].text)
        if unit != len(units) + 1:
            raise ValueError("Numbered paragraphs are out of order.")
        anchor = p[1].get("id")
        text = "".join(p.itertext())
        units[unit] = (text, AQDAS + "#" + anchor)
        if unit == 190:
            break
    if len(units) != 190:
        raise ValueError("Expected all 190 paragraphs.")
    return units


def bab_units(path):
    units = {}
    for i, block in enumerate(sections(path), 1):
        anchor = re.search(r'<a\b[^>]*\bid="(\d+)"', block)[1]
        block, count = re.subn(r'<span class="brl-italic">Chapter [IVXLCDM]+\.</span>', "", block)
        if count != 1:
            raise ValueError(f"Expected one editorial chapter label in excerpt {i}.")
        block = re.sub(r"<sup\b[^>]*>.*?</sup>", "", block, flags=re.S)
        text = " ".join(as_text(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", block, flags=re.S))
        units[i] = (text, BAB + "#" + anchor)
    return units


def extract(text, cells):
    sequence = letters(text)
    if max(cells) > len(sequence):
        return None
    return "".join(sequence[i-1] for i in cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("english_aqdas", type=Path)
    parser.add_argument("english_bab", type=Path)
    args = parser.parse_args()
    source_files = {"Aqdas": args.english_aqdas, "Bab": args.english_bab}
    units = {"Aqdas": aqdas_units(args.english_aqdas), "Bab": bab_units(args.english_bab)}
    grid_file = HERE / "grids.json"
    grids = json.loads(grid_file.read_text())
    traces = []
    for row in grids["results"]:
        book = row["source"]
        for hit in row["target_hits"]:
            cells = hit["cells_1based"]
            text, url = units[book][hit["unit"]]
            expected = EXPECTED[hit["term"]]
            actual = extract(text, cells)
            # Secondary reading matches the Báb's paired study, excluding square-bracket glosses.
            no_gloss = extract(re.sub(r"\[[^\[\]]*\]", "", text), cells)
            traces.append(dict(book=book, unit=hit["unit"], size=row["size"], path=hit["path"],
                               cells=cells, original=hit["term"], english_target=expected,
                               english_actual=actual, matched=actual == expected,
                               english_actual_without_gloss=no_gloss, url=url))
    if len(traces) != 7:
        raise ValueError("Expected the seven originally selected Arabic hits.")
    result = dict(grid_hit_file_sha256=sha256(grid_file.read_bytes()).hexdigest(),
                  english_sources={book: dict(sha256=sha256(source.read_bytes()).hexdigest(),
                                              url={"Aqdas": AQDAS, "Bab": BAB}[book])
                                   for book, source in source_files.items()},
                  traces=traces, matched=sum(r["matched"] for r in traces))
    (HERE / "english_trace.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    for r in traces:
        print(r["book"], r["unit"], r["cells"], r["english_target"], r["english_actual"],
              r["english_actual_without_gloss"])


if __name__ == "__main__":
    main()
