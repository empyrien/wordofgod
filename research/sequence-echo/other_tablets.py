"""Apply the three written yāʾ-to-alif changes unchanged to other entries."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import normalize


def triples(words):
    for i, token in enumerate(words):
        if token != "يا":
            continue
        marker = ["بك", "يا"] if i and words[i-1] == "بك" else ["يا"]
        names = []
        j = i + 1
        for n in range(3):
            if j >= len(words) or len(words[j]) != 4:
                break
            names.append(words[j])
            j += 1
            if n < 2:
                if words[j:j+1] == ["و"]:
                    j += 1
                if words[j:j+len(marker)] != marker:
                    break
                j += len(marker)
        if len(names) == 3:
            yield i, j, " ".join(marker), names


def analyze(path):
    root = ET.parse(path)
    entries = [s for s in root.find(".//{*}body")[0][0] if s.get("class") == "xc dd"]
    if len(entries) != 875:
        raise ValueError("Unexpected collection")
    results = {}
    for entry in entries:
        is_prayer = entry.find(".//{*}a[@id='281762148']") is not None
        lab = "prayer" if is_prayer else "other_entries"
        data = results.setdefault(lab, dict(entries=0, entries_with_triplets=0, triplets=0,
                                            entries_with_potential_starts=0, potential_starts=[], matches=[]))
        data["entries"] += 1
        rows = []
        for pnum, p in enumerate(entry.findall(".//{*}p")):
            anchor = p.find("{*}a[@class='sf']")
            if anchor is None or p.find(".//{*}a[@class='jc']") is not None:
                continue
            for i,j,marker,names in triples(normalize("".join(p.itertext())).split()):
                rows.append(((pnum,i), (pnum,j), dict(anchor=anchor.get("id"), offset=i+1,
                                                       marker=marker, names=names)))
        data["triplets"] += len(rows)
        data["entries_with_triplets"] += bool(rows)
        starts = [row for row in rows if all(w[2] == "ي" for w in row[2]["names"])]
        data["entries_with_potential_starts"] += bool(starts)
        for _,end,first in starts:
            data["potential_starts"].append(first)
            predicted = [w[:2] + "ا" + w[3] for w in first["names"]]
            for start,_,second in rows:
                if start >= end and second["marker"] == first["marker"] and second["names"] == predicted:
                    data["matches"].append([first, second])
    return dict(sha256=sha256(path.read_bytes()).hexdigest(), **results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = analyze(args.collection)
    assert len(out["prayer"]["matches"]) == 1
    args.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
