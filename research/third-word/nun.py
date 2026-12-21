"""Can the second ring supply the gloss of nūn in the third word?"""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import sys

from passages import HERE, c
from ends import earlier, later

ABC = "الف باء تاء ثاء جيم حاء خاء دال ذال راء زاء سين شين صاد ضاد طاء ظاء عين غين فاء قاف كاف لام ميم نون هاء واو ياء".split()
CHAR = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
NAMES = dict(zip(ABC, CHAR, strict=True))
NAMES.update({"همزة": "ء", "زاي": "ز", "همزه": "ء"})
PREFIX = (
    "",
    "و",
    "ف",
    "ب",
    "ل",
    "ك",
    "ال",
    "بال",
    "كال",
    "وال",
    "فال",
    "لل",
    "وب",
    "فب",
    "وبال",
    "ولل",
)
GLOSS = ("نور", "نار", "نعمة", "نصر", "نفس", "نبوة")
ENDING = ("", "ه", "ها", "هم", "هن", "هما", "نا", "ي", "ك", "كم", "كما", "كن")
CUES = {
    p + w + s: pos
    for p in PREFIX
    for pos, base in enumerate(GLOSS)
    for w in {base, base.replace("ة", "ه"), base.replace("ة", "ت")}
    for s in ENDING
    if not w.endswith("ت") or s
}
STRICT = {prefix + w: letter for w, letter in NAMES.items() for prefix in PREFIX}
LOOSE = dict(STRICT, **{p + w: w[0] for p in PREFIX for w in ("را", "حا")})
SEQS = ("الرحمن", "رحمن", "رحم", "من")


@lru_cache(maxsize=65536)
def gloss(w):
    return CUES.get(w)


def read(rows, mode):
    marks = LOOSE if mode == "short" else STRICT
    lengths = {p: len(t.split()) for p, t in rows}
    words = []
    meta = []
    for p, t in rows:
        for i, w in enumerate(t.split(), 1):
            words.append(w)
            if w in marks:
                meta.append((marks[w], len(words) - 1, p, i))
    keep = []
    tally = Counter()
    for j, (char, at, p, i) in enumerate(meta):
        if char not in "من":
            continue
        tags = []
        for shape in SEQS:
            if shape[-1] != char or j + 1 < len(shape):
                continue
            seq = meta[j + 1 - len(shape) : j + 1]
            if "".join(a for a, *_ in seq) != shape:
                continue
            if any(b[1] - a[1] > 60 for a, b in zip(seq, seq[1:])):
                continue
            crossing = seq[0][2] != p
            tags.append(("+" if crossing else "") + shape)
            tally["boundary" if crossing else "within", shape] += 1
        if char == "م" and not tags:
            continue
        stop = min(
            len(words), at + 13, meta[j + 1][1] if j + 1 < len(meta) else len(words)
        )
        explicit = []
        if char == "ن":
            tally["all", "n"] += 1
            for wi in range(at + 1, stop):
                # A gloss used in the primary comparison must stay in this paragraph.
                if i + (wi - at) > lengths[p]:
                    break
                hit = gloss(words[wi])
                if hit is not None:
                    explicit.append((GLOSS[hit], wi - at))
            for base in set(tag for tag, d in explicit):
                tally["all", base] += 1
                for shape in tags:
                    tally[shape, base] += 1
        if not (tags or explicit):
            continue
        keep.append(
            dict(
                mode=mode,
                p=p,
                word=i,
                source=words[at],
                series=" ".join(tags),
                window=" ".join(a + "+" + str(b) for a, b in explicit),
            )
        )
    return keep, tally


def main(base, school, out):
    from itertools import chain

    stats = defaultdict(Counter)
    found = []
    for pin, rows in chain(earlier(school), later(base)):
        if not any("نون" in t or "ميم" in t for _, t in rows):
            continue
        for mode in ("exact", "short"):
            keep, tally = read(rows, mode)
            stats[(pin[:2], mode)].update(tally)
            found.extend(dict(pin=pin, **r) for r in keep)
    counts = []
    for (group, mode), d in sorted(stats.items()):
        for tag in ("all", "within", "boundary", *SEQS, *("+" + s for s in SEQS)):
            counts.append(
                dict(
                    section=group,
                    mode=mode,
                    scope=tag,
                    **{q: d[tag, q] for q in ("n", *SEQS, *GLOSS)},
                )
            )
    c.write(out / "nun.csv", found)
    c.write(out / "nun-totals.csv", counts)
    print("Locations", len(found))
    print(
        "Four",
        [
            (v["pin"], v["p"], v["series"], v["window"])
            for v in found
            if "رحمن" in v["series"]
        ][:36],
    )
    print(
        "Three",
        [
            (v["pin"], v["p"])
            for v in found
            if "رحم" in v["series"] and "رحمن" not in v["series"]
        ][:25],
    )
    return found, counts


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
