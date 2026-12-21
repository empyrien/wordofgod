"""Local concordance. Preserve the words around both tested relationships."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import pairwise
import sys
from squares import HERE, c, value, quran, save
from ends import later

PREFIX = ("", "و", "ف")
FRAME = {"ذكر", "وذكر", "فذكر"}
TITLES = {
    p + a: b
    for a, b in (("عزيز", "حكيم"), ("العزيز", "الحكيم"), ("عزيزا", "حكيما"))
    for p in PREFIX
}
REVEAL = {p + "يوحي" for p in PREFIX}


def markers(v):
    kinds = {"epithets": [], "reveals": [], "mercy": []}
    for j, (a, b) in enumerate(pairwise(v)):
        if a in TITLES and TITLES[a] == b:
            kinds["epithets"].append(j)
        if a in REVEAL and b == "اليك":
            kinds["reveals"].append(j)
        if a in FRAME and b in ("رحمة", "رحمت") and v[j + 2 : j + 3] == ["ربك"]:
            kinds["mercy"].append(j)
    return kinds


def feature(k, p, v):
    hits = markers(v)
    eps, rev, mer = hits.values()
    gap = min((abs(a - b) for a in eps for b in rev), default=None)
    return dict(
        pin=k,
        p=p,
        kh=int(v[:1] == ["كهيعص"]),
        titles=len(eps),
        direct=len(rev),
        maryam=len(mer),
        close=int(gap is not None and gap <= 10),
        gap=gap,
        together=int(bool(eps and mer)),
        relevant=int(
            bool(
                (eps and mer) or (gap is not None and gap <= 10 and v[:1] == ["كهيعص"])
            )
        ),
        **{t: " ".join(str(i + 1) for i in js) for t, js in hits.items()},
    )


def verse_data(q):
    rows = []
    for (n, i), v in q.items():
        r = feature("Q" + str(n), i, v)
        if r["titles"] or r["direct"] or r["maryam"]:
            end = int(len(v) >= 2 and v[-2] in TITLES and TITLES[v[-2]] == v[-1])
            rows.append(
                {
                    **r,
                    "end": end,
                    "preceded_by_allah": int(end and v[-3:-2] == ["الله"]),
                    "last": " ".join(v[-3:]),
                }
            )
    return rows


def openings(ps):
    places = [p for p, t in ps if t.startswith("بسم الله")]
    assert len(places) == 111
    d = dict(ps)
    for chapter, b in enumerate(places, 1):
        # Chapter 1 has no Joseph epigraph. In 19 the initials stand alone.
        p = b + (1 if chapter == 1 else 2)
        t = d[p].split()
        has = t[0] not in ("الله", "الحمد")
        start = t[0] if has else ""
        w = t[1:] if has else t
        if not w:
            assert chapter == 19
            p += 1
            w = d[p].split()
        if chapter == 80:
            assert start == "كهيعص" and p == 1908
        row = feature("BB00002", p, w[:30])
        row.update(
            chapter=chapter,
            heading=start,
            kh=int(start == "كهيعص"),
            actual=min(30, len(w)),
        )
        yield row


def direct(k, p, v):
    for i, (a, b) in enumerate(pairwise(v)):
        if a != "ربك" or b != "عبده":
            continue
        left = v[max(0, i - 2) : i]
        frame = int(len(left) == 2 and left[0] in FRAME and left[1] in ("رحمة", "رحمت"))
        w = v[i + 2] if i + 2 < len(v) else ""
        amount = value(w) if w else None
        yield dict(
            pin=k,
            p=p,
            word=i + 1,
            left=" ".join(left),
            frame=frame,
            word_after=w,
            number=amount,
            same=int(w == "زكريا"),
            hit=int(w != "زكريا" and amount == 238),
        )


def analyze(base):
    counts = defaultdict(Counter)
    locations = []
    replacements = []
    opening_rows = []
    for k, ps in later(base):
        sec = k[:2]
        count = counts[sec]
        count["texts"] += int(bool(ps))
        if k == "BB00002":
            opening_rows = list(openings(ps))
        for p, t in ps:
            count["paragraphs"] += 1
            if not any(piece in t for piece in ("عزيز", "يوحي", "ذكر", "ربك")):
                continue
            v = t.replace("ۥ", "").replace("ۦ", "").split()
            if k[:2] in ("BB", "BH") and "ربك عبده" in t:
                replacements.extend(direct(k, p, v))
            row = feature(k, p, v)
            if not any(row[f] for f in ("titles", "direct", "maryam")):
                continue
            locations.append(row)
            for f in ("titles", "direct", "maryam", "close", "together", "relevant"):
                count[f] += row[f]
            count["both"] += int(row["titles"] > 0 and row["direct"] > 0)
            count["has_title"] += int(row["titles"] > 0)
    return counts, locations, opening_rows, replacements


def main(base, qfile, out):
    out.mkdir(parents=True, exist_ok=True)
    vs = verse_data(quran(qfile))
    stats, rows, heads, names = analyze(base)
    for f, r in (
        ("quran-echo", vs),
        ("locations", rows),
        ("chapters", heads),
        ("words", names),
    ):
        c.write(out / (f + ".csv"), r)
    save(out / "literary.json", stats)
    print(dict(stats))
    print(
        "Qur’an",
        [
            (t, sum(r[t] for r in vs))
            for t in ("titles", "end", "preceded_by_allah", "direct", "close")
        ],
    )
    print(
        "Q with both", [(r["pin"], r["p"]) for r in vs if r["titles"] and r["direct"]]
    )
    print(
        "Chapter hits",
        [
            (r["chapter"], r["heading"], r["titles"], r["direct"], r["maryam"])
            for r in heads
            if r["titles"] or r["direct"] or r["maryam"]
        ],
    )
    print(
        "Next words",
        len(names),
        sum(r["frame"] for r in names),
        sum(r["hit"] for r in names),
    )
    return vs, stats, rows, heads, names


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
