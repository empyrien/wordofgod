"""Look for the Báb’s changed five-word phrases at six verified Qur’ánic parallels."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "bab-sequences"))
from sequences import qa, words

LOCI = [(62, 34, 5, 73), (63, 27, 6, 12), (64, 30, 6, 27),
        (65, 9, 6, 44), (66, 12, 6, 91), (67, 6, 6, 148)]
PERSIAN_WORD = re.compile(r"[^\W\d_]*[پچژگ][^\W\d_]*")


def windows(tokens):
    return [tuple(tokens[i:i + 5]) for i in range(len(tokens) - 4)]


def changes(bab, quran, background):
    pairs = set()
    for altered in windows(bab):
        if altered in background:
            continue
        for source in windows(quran):
            differing = [i for i,(a,b) in enumerate(zip(altered, source)) if a != b]
            if len(differing) == 1:
                pos = differing[0]
                if sum(len(w) for i,w in enumerate(source) if i != pos) >= 13:
                    pairs.add((altered, source, pos))
    return sorted(pairs)


def analyze(inba, quran_file, collection):
    verses = {(c["id"],v["id"]):words(v["text"]) for c in json.loads(quran_file.read_text())
              for v in c["verses"]}
    all_quran = {w for verse in verses.values() for w in windows(verse)}
    chapters, _ = qa(inba)
    candidates = {}
    for ch, seg, surah, verse in LOCI:
        part = words(dict(chapters[ch])[seg])
        candidates[ch] = changes(part, verses[surah,verse], all_quran)
    queries = {x for pairs in candidates.values() for alt, src, _ in pairs for x in (alt,src)}
    control = tuple(words("إنا لله وإنا إليه راجعون"))
    if control not in windows(verses[2,156]):
        raise ValueError("The Qur’án 2:156 control does not match the reference edition")
    queries.add(control)
    hits = defaultdict(set)
    root = ET.parse(collection)
    entries = [s for s in root.find(".//{*}body")[0][0] if s.get("class") == "xc dd"]
    if len(entries) != 875:
        raise ValueError("Unexpected original-language target edition")
    for entry in entries:
        for p in entry.findall(".//{*}p"):
            loc = p.find("{*}a[@class='sf']")
            if loc is None or p.find(".//{*}a[@class='jc']") is not None:
                continue
            for span in PERSIAN_WORD.split("".join(p.itertext())):
                for match in queries.intersection(windows(words(span))):
                    hits[match].add(loc.get("id"))
    rows = []
    for ch, seg, surah, verse in LOCI:
        pairs = []
        choices = set()
        for alt, src, pos in candidates[ch]:
            if hits[alt]:
                choices.add(alt[pos])
            pairs.append(dict(altered=alt, source=src, changed_word_position=pos + 1,
                              altered_target_anchors=sorted(hits[alt]), source_target_anchors=sorted(hits[src])))
        rows.append(dict(chapter=ch, segment=seg, quran=[surah,verse], pairs=pairs,
                         candidate_words=sorted(choices)))
    return dict(input_sha256={k:sha256(p.read_bytes()).hexdigest()
                              for k,p in (("inba",inba),("quran",quran_file),("collection",collection))},
                target_entries=len(entries), quran_2_156_control_anchors=sorted(hits[control]), rows=rows)


if __name__ == "__main__":
    base = "aaaa bbbb cccc dddd e".split()
    assert len(changes(base[:-1] + ["x"], base, set())) == 1
    assert not changes(base[:-2] + ["x", "y"], base, set())
    assert not changes(base[:-1] + ["x"], base, {tuple(base[:-1] + ["x"])})
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inba", "quran", "collection", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(analyze(args.inba, args.quran, args.collection),
                                      ensure_ascii=False, indent=2) + "\n")
