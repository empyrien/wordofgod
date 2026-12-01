"""Read the official Arabic Aqdas XHTML; run a full circular-boundary comparison."""
import argparse
import csv
import hashlib
import itertools
import json
import statistics
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path


SOURCE = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml"
VALUES = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                  (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50,
                   60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000)))
VALUES.update({"ء": 1, "ة": 5})
VARIANTS = str.maketrans({"أ":"ا", "إ":"ا", "آ":"ا", "ٱ":"ا", "ٴ":"ء",
                          "ؤ":"و", "ئ":"ي", "ى":"ي", "ی":"ي", "ک":"ك"})


def words(text):
    """Canonical written letters; preserve ة and free hamza for sensitivity tests."""
    buffer = []
    result = []
    for ch in unicodedata.normalize("NFKC", text).translate(VARIANTS):
        if ch in VALUES:
            buffer.append(ch)
        elif unicodedata.category(ch).startswith("M") or ch in "ـ\u200c\u200d":
            continue
        elif ch.isalpha():
            raise ValueError(f"Unmapped letter {ch!r} in Arabic input")
        elif buffer:
            result.append("".join(buffer))
            buffer = []
    if buffer:
        result.append("".join(buffer))
    return result


def paragraphs(source):
    units = {}
    for group in ET.parse(source).iter():
        if len(group) < 1 or group[0].get("class") != "zd cd":
            continue
        if len(group) != 2 or group[1].get("class") != "zd":
            raise ValueError("Edition markup changed")
        number = int("".join(group[0].itertext()))
        assert number not in units
        units[number] = "".join(group[1].itertext())
    if list(units) != list(range(1, 191)):
        raise ValueError("Incomplete or reordered paragraph sequence")
    return list(units.values())


def holm(p_values):
    adjusted = [0.0] * len(p_values)
    previous = 0
    for rank, i in enumerate(sorted(range(len(p_values)), key=p_values.__getitem__)):
        previous = max(previous, min(1., (len(p_values) - rank) * p_values[i]))
        adjusted[i] = previous
    return adjusted


def rotation_result(values, sizes, modulus):
    # Two copies allow intervals crossing the last word to be summed normally.
    prefix = list(itertools.accumulate(values + values, initial=0))
    edges = list(itertools.accumulate(sizes, initial=0))
    ranges = list(zip(edges, edges[1:]))
    scores = [sum((prefix[k + b] - prefix[k + a]) % modulus == 0 for a, b in ranges)
              for k in range(len(values))]
    ordered = sorted(scores)
    return dict(modulus=modulus, observed=scores[0], rotations=len(scores),
                null_mean=statistics.mean(scores),
                null_central_95=[ordered[int((len(scores)-1)*q)] for q in (.025, .975)],
                p_upper=sum(s >= scores[0] for s in scores) / len(scores))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xhtml", type=Path)
    args = parser.parse_args()
    target = Path(__file__).resolve().parent
    sections = [words(p) for p in paragraphs(args.xhtml)]
    sizes = list(map(len, sections))
    result = dict(source=SOURCE, file_sha256=hashlib.sha256(args.xhtml.read_bytes()).hexdigest(),
                  paragraphs=len(sizes), words=sum(sizes), tests=[])
    with (target/"paragraph_totals.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["paragraph", "words", "written_letters", "abjad", "free_hamzas", "ta_marbuta"])
        for number, section in enumerate(sections, 1):
            letters = "".join(section)
            writer.writerow([number, len(section), len(letters), sum(VALUES[c] for c in letters),
                             letters.count("ء"), letters.count("ة")])
    for label, changes in [("primary", {}), ("no free hamza", {"ء":0}), ("ta marbuta 400", {"ة":400})]:
        table = {**VALUES, **changes}
        values = [sum(table[c] for c in w) for section in sections for w in section]
        for m in (9, 19):
            result["tests"].append(dict(convention=label, **rotation_result(values, sizes, m)))
    main_tests = result["tests"][:2]
    for row, p in zip(main_tests, holm([t["p_upper"] for t in main_tests])):
        row["p_holm"] = p
    (target/"results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
