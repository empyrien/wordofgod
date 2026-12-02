"""Search for three fixed cognate forms in the Báb and Bahá’u’lláh."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import normalize

ORDERS = tuple(permutations(range(3)))
SLOTS = ((2, "ا"), (1, "ا"), (2, "ي"))
EXTRA_FOLDS = str.maketrans("ؤئ", "وي")


def tokens(raw):
    return normalize(raw.translate(EXTRA_FOLDS)).split()


def forms(root):
    x, y, z = root
    return (x + y + "ا" + z + "ا", x + "ا" + y + z + "ا", x + y + "ي" + z + "ا")


def parses(word):
    if len(word) != 5 or word[-1] != "ا":
        return
    for slot, (i, letter) in enumerate(SLOTS):
        if word[i] == letter:
            yield slot, word[:i] + word[i + 1:-1]


def tablets(path):
    root = ET.parse(path).getroot()
    sections = [s for s in root.find("{*}body")[0][0] if s.get("class") == "xc dd"]
    if len(sections) != 875:
        raise ValueError("Expected the pinned collection of 875 entries")
    for section in sections:
        rows = []
        for p in section.findall(".//{*}p"):
            if p.find(".//{*}a[@class='jc']") is not None:
                continue  # Footnote text with a backlink to the body.
            anchor = p.find("{*}a[@class='sf']")
            if anchor is None:
                continue
            body = "".join(p.itertext())
            words = tokens(body)
            if words:
                rows.append((anchor.get("id"), words))
        yield rows


def scan(groups):
    observations = []
    group_count = row_count = word_count = 0
    enough_forms = Counter()
    for number, rows in enumerate(groups, 1):
        group_count += 1
        vocabulary = set()
        for ref, words in rows:
            row_count += 1
            word_count += len(words)
            vocabulary.update(words)
            for i in range(len(words) - 2):
                for first, root in parses(words[i]):
                    predicted = forms(root)
                    for order in ORDERS:
                        if (order[0] == first and words[i + 1] == predicted[order[1]]
                                and words[i + 2] == predicted[order[2]]):
                            observations.append(dict(group=number, row=ref, offset=i + 1, root=root,
                                                     order="".join(str(x + 1) for x in order)))
        roots = {root for w in vocabulary for slot, root in parses(w) if slot == 0}
        enough_forms.update(r for r in roots if vocabulary.issuperset(forms(r)))
    return dict(groups=group_count, nonempty_rows=row_count, words=word_count,
                all_forms_anywhere_in_group=dict(sorted(enough_forms.items())),
                counts_by_order={"".join(str(x+1) for x in order):
                                 sum(r["order"] == "".join(str(x+1) for x in order) for r in observations)
                                 for order in ORDERS}, matches=observations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("additional_tablets", type=Path)
    parser.add_argument("inba29", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    expected = scan([[("constructed", tokens("سكّاناً ساكناً سكيناً"))]])
    if expected["counts_by_order"]["123"] != 1 or len(expected["matches"]) != 1:
        raise ValueError("Historical example failed")
    lines = [(i, tokens(s)) for i, s in enumerate(args.inba29.read_text().splitlines(), 1)]
    output = dict(sha256={"additional_tablets": sha256(args.additional_tablets.read_bytes()).hexdigest(),
                          "inba29": sha256(args.inba29.read_bytes()).hexdigest()},
                  additional_tablets=scan(tablets(args.additional_tablets)),
                  inba29_line_bounded=scan([[(i, row) for i, row in lines if row]]))
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
