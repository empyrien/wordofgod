"""Score a nineteen-couplet transcription and count the official text’s couplets."""

import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
sys.path.insert(0, str(HERE.parent / "aqdas"))
from predict import normalize
from original import holm

NAMES = "بهاء جلال جمال عظمة نور رحمة كلمات كمال أسماء عزة مشية علم قدرة قول مسائل شرف سلطان ملك علاء".split()
CUTS = (3, 7, 13)


def words(s):
    s = normalize(s.translate(str.maketrans("ئؤ", "يو")))
    forms = set()
    for word in s.split():
        word = word.removesuffix("ء")
        forms.add(word[:-1] + "ت" if word.endswith("ة") else word)
    return forms


def official_count(path):
    root = ET.parse(path)
    for section in root.findall(".//{*}div[@class='xc dd']"):
        ps = section.findall(".//{*}p")
        if not ps or not "".join(ps[0].itertext()).strip().startswith("رشح عما از جذب"):
            continue
        classes = [p.get("class") for p in ps]
        if classes != ["pd", "sd"] * (len(ps) // 2):
            raise ValueError("Check the edition’s hemistich divisions")
        return len(ps) // 2
    raise ValueError("Missing poem")


def test(groups):
    names = [next(iter(words(n))) for n in NAMES]
    if len(groups) != len(set(names)) or len(groups) != 19:
        raise ValueError("Exactly 19 couplets and distinct names are required")
    def count(order):
        return sum(name in group for name, group in zip(order, groups))
    hits = count(names)
    rng = random.Random(1904)
    order = names.copy()
    exceeding = 0
    for _ in range(99_999):
        rng.shuffle(order)
        exceeding += count(order) >= hits
    distances = [1 - Fraction(len(a & b), len(a | b)) for a, b in zip(groups, groups[1:])]
    observed = sum(distances[i-1] for i in CUTS)
    n_exceed = sum(sum(ds) >= observed for ds in itertools.combinations(distances, 3))
    p1 = (1 + exceeding) / 100_000
    p2 = n_exceed / 816
    return dict(names=NAMES, hits=hits, exceeding_permutations=exceeding, p_name=p1,
                matching_names_by_couplet=[[n for n in names if n in g] for g in groups],
                neighbor_distances=[str(d) for d in distances], predicted_cuts=CUTS,
                cut_distance_sum=str(observed), triplets_equal_or_greater=n_exceed,
                boundary_triplets=816, p_boundary=p2, holm_p=holm([p1, p2]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("additional_tablets", type=Path)
    parser.add_argument("transcription", type=Path, help="38 original hemistichs, one per line, in order")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    lines = [s.strip() for s in args.transcription.read_text().splitlines() if s.strip()]
    if len(lines) != 38:
        raise ValueError("The separately published transcription must have 38 hemistichs")
    positive = test([words(x) for x in NAMES])
    assert positive["hits"] == 19
    couplets = [words(a + " " + b) for a,b in zip(lines[::2], lines[1::2])]
    out = dict(official_couplets=official_count(args.additional_tablets),
               official_sha256=hashlib.sha256(args.additional_tablets.read_bytes()).hexdigest(),
               normalized_couplet_sets_sha256=hashlib.sha256(
                   "\n".join(" ".join(sorted(g)) for g in couplets).encode()).hexdigest(),
               positive_control_hits=positive["hits"], lambden_transcription=test(couplets))
    args.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
