"""Test whether Bahá'u'lláh's Persian and mixed prayers and tablets carry usual last letters of their own.

Usage: python3 measure.py COLLECTION [--structure]
COLLECTION is PI_browser/data/collection at the pinned commit (see ../partial-inventory/README.md).
--structure classifies the texts by their openings and writes texts.csv, with no paragraph endings.
Without it, also measures endings and writes texts.csv, words.csv and result.json beside this script.
"""

import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory  # noqa: E402

PERMUTATIONS = 20_000
SEED = 20261216
ALPHA = 0.05 / 6
MIN_MODAL, MIN_R = 3, 4
SKIP = set()
HEAD_WORDS = {"هو", "بسم", "باسم", "بسمي", "باسمي", "بسمه", "باسمه", "بسمك", "بنام", "الله", "هوالله", "هوالابهي",
              "دعاء", "زياره", "زيارت", "صلوه",
              "الاقدس", "الاعظم", "الاقدم", "الابدع", "الامنع", "الابهي", "الاظهر", "الاطهر", "العلي"}
INLINE_HEAD = {"هو", "بسم", "باسم", "بسمي", "بنام", "بسمه", "باسمه", "هوالله"}  # addendum, repair 3
ARABIC_P = ("سبحانك", "فسبحانك", "هو فسبحانك", "الهي", "اللهم",
            "لك الحمد", "يا الهي", "يا ربي", "يا رب", "يا الله", "يا من", "اي رب", "ربي", "رب")
PERSIAN_P = ("الها", "خداوندا", "پروردگارا", "الهي الهي", "اي خدا", "اي خداي", "اي خداوند", "اي پروردگار",
             "اي رب", "اي معبود", "اي الهي", "يا الهي")
BASE_P = [p.split() for p in ARABIC_P + PERSIAN_P]
PRAYER = BASE_P + [[q] + p for q in ("قل", "بگو") for p in BASE_P]
PRAISE = [p.split() for p in ("الحمد لله", "حمد و ثنا", "حمد مقدس", "ستايش")]
INLINE = [(p, "P") for p in BASE_P] + [(p, "H") for p in PRAISE]


def fold(text):
    return inventory.normalize(text).replace("ة", "ه").replace("ى", "ي")


def starts(words, phrase, at=0):
    return words[at:at + len(phrase)] == phrase


def body(paras):
    """Drop up to two short heading paragraphs; return the remaining paragraphs as word lists."""
    words = [fold(p).split() for p in paras]
    words = [w for w in words if w]
    dropped = 0
    while words and dropped < 2 and len(words[0]) <= 8 and words[0][0] in HEAD_WORDS:
        words.pop(0)
        dropped += 1
    return words


def kind(opening):
    if not opening:
        return "V"
    if any(starts(opening, p) for p in PRAYER):
        return "P"
    if any(starts(opening, p) for p in PRAISE) or opening[0] == "حمد" or starts(opening, ["جوهر", "حمد"]) or starts(opening, ["لله", "الحمد"]):
        return "H"  # addendum, repair 2
    if opening[0] in INLINE_HEAD:
        for i in range(min(15, len(opening))):
            for phrase, label in INLINE:
                if starts(opening, phrase, i):
                    return label
    return "V"


def endings(paras):
    return [w[-1] for w in paras if len(w) >= 2 and sum(map(len, w)) >= 15]


def modal(letters):
    if len(letters) < MIN_MODAL:
        return None
    counts = Counter(letters)
    top = max(counts.values())
    return sorted(k for k, v in counts.items() if v == top)


def agreement(letters):
    if len(letters) < MIN_R:
        return None
    pairs = list(zip(letters, letters[1:]))
    return sum(a == b for a, b in pairs) / len(pairs)


def stratum(n):
    return 0 if n <= 3 else 1 if n <= 5 else 2 if n <= 9 else 3


def sample(author, lang):
    if author == "BH" and lang == "Per":
        return "A"
    if author == "BH" and lang == "mixed":
        return "B"
    if author == "BB" and lang in ("Per", "mixed"):
        return "C"
    return None


def load(collection):
    texts, seen = [], set()
    for pin, row, raw in sorted(inventory.records(collection), key=lambda x: x[0]):
        author = pin[:2]
        s = sample(author, row["Language"].strip())
        if s is None or pin in SKIP or row["Extract"].strip():
            continue
        paras = body(inventory.paragraphs(raw))
        if not paras:
            continue
        key = (author, tuple(w for p in paras for w in p)[:10])
        if key in seen:
            continue
        seen.add(key)
        texts.append({"pin": pin, "author": author, "sample": s, "kind": kind(paras[0][:20]),
                      "opening": " ".join(paras[0][:4]), "paras": paras})
    return texts


def score(rows, labels, letter=None, first="P"):
    """Share with `letter` among modal letters for `first` minus the other kind; or mean R difference V - P if letter is None."""
    a = [r for r, l in zip(rows, labels) if l == first]
    b = [r for r, l in zip(rows, labels) if l != first]
    if letter is None:
        return sum(r["R"] for r in a) / len(a) - sum(r["R"] for r in b) / len(b)
    return sum(letter in r["modal"] for r in a) / len(a) - sum(letter in r["modal"] for r in b) / len(b)


def permute(rows, stat, rng):
    labels = [r["kind"] for r in rows]
    observed = stat(rows, labels)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[stratum(r["n"])].append(i)
    hits = 0
    for _ in range(PERMUTATIONS):
        shuffled = labels[:]
        for idx in groups.values():
            vals = [labels[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                shuffled[i] = v
        if stat(rows, shuffled) >= observed - 1e-12:
            hits += 1
    return observed, (hits + 1) / (PERMUTATIONS + 1)


def tests(texts, s, rng):
    pv = [t for t in texts if t["sample"] == s and t["kind"] in "PV"]
    m = [t for t in pv if t["modal"] is not None]
    out = {}
    for name, letter, first in (("1_prayers_end_in_kaf", "ك", "P"), ("2_prayers_end_in_ya", "ي", "P"), ("3_tablets_end_in_dal", "د", "V")):
        observed, p = permute(m, lambda rs, ls, letter=letter, first=first: score(rs, ls, letter, first), rng)
        out[name] = {"texts": len(m), "P": sum(t["kind"] == "P" for t in m), "V": sum(t["kind"] == "V" for t in m),
                     "observed": round(observed, 4), "p": round(p, 5), "hit": p <= ALPHA}
    return out


def describe(texts, s):
    result = {}
    for k in "PHV":
        group = [t for t in texts if t["sample"] == s and t["kind"] == k]
        withm = [t for t in group if t["modal"] is not None]
        letters = Counter()
        for t in withm:
            for l in t["modal"]:
                letters[l] += 1 / len(t["modal"])
        withr = [t["R"] for t in group if t["R"] is not None]
        words = [len(p) for t in group for p in t["paras"]]
        result[k] = {"texts": len(group), "with_modal": len(withm), "with_R": len(withr),
                     "modal_letters": {l: round(c, 1) for l, c in letters.most_common(8)},
                     "mean_R": round(sum(withr) / len(withr), 3) if withr else None,
                     "words_per_paragraph": round(sum(words) / len(words), 1) if words else None}
    return result


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    texts = load(Path(sys.argv[1]))
    structure = "--structure" in sys.argv
    for t in texts:
        if not structure:
            letters = [w[-1] for w in endings(t["paras"])]
            t["n"], t["modal"], t["R"] = len(letters), modal(letters), agreement(letters)
            t["last"] = [w for w in endings(t["paras"])]
    with open(HERE / "texts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        cols = ["pin", "author", "sample", "kind", "opening", "paragraphs"] + ([] if structure else ["retained", "modal", "R"])
        w.writerow(cols)
        for t in texts:
            row = [t["pin"], t["author"], t["sample"], t["kind"], t["opening"], len(t["paras"])]
            if not structure:
                row += [t["n"], " ".join(t["modal"] or []), "" if t["R"] is None else round(t["R"], 3)]
            w.writerow(row)
    counts = Counter((t["sample"], t["kind"]) for t in texts)
    print("texts by author and kind:", dict(sorted(counts.items())))
    if structure:
        multi = Counter((t["sample"], t["kind"]) for t in texts if sum(1 for p in t["paras"] if len(p) >= 2) >= 3)
        print("with three or more paragraphs of two words or more:", dict(sorted(multi.items())))
        return
    rng = random.Random(SEED)
    result = {"protocol_sha256": (HERE / "frozen.sha256").read_text().split()[0], "alpha": ALPHA, "permutations": PERMUTATIONS, "seed": SEED}
    for s, name in (("A", "A_bahaullah_persian"), ("B", "B_bahaullah_mixed")):
        result[name] = {"tests": tests(texts, s, rng), "by_kind": describe(texts, s)}
    result["C_bab_persian_and_mixed"] = {"by_kind": describe(texts, "C")}
    words = defaultdict(Counter)
    for t in texts:
        for word in t["last"]:
            words[(t["sample"], t["kind"])][word] += 1
    with open(HERE / "words.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample", "kind", "rank", "last_word", "paragraphs"])
        for (s, k), c in sorted(words.items()):
            for i, (word, n) in enumerate(c.most_common(25), 1):
                w.writerow([s, k, i, word, n])
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
