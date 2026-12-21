"""Compare 2+1 with conventional and rival scopes. No probabilistic intent model."""

from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, TWELVE, FOURTEEN, label, arrangements  # noqa: E402
from passages import value  # noqa: E402
from openings import save  # noqa: E402

READINGS = {"twelve": TWELVE, "prepend": "M" + TWELVE, "fourteen": FOURTEEN}
CORE = (((4, 5), (8, 9)), ((9, 10),))


def positions(s, dist=1, ring=False):
    pairs = {"AM": [], "MA": []}
    for i in range(len(s) if ring else len(s) - dist):
        j = (i + dist) % len(s)
        if (t := s[i] + s[j]) in pairs:
            pairs[t].append((i + 1, j + 1))
    return tuple(tuple(v) for v in pairs.values())


def show(title, s, d=1, ring=False):
    am, ma = positions(s, d, ring)

    def short(v):
        return " ".join(f"{a}-{b}" for a, b in v)

    return dict(
        series=title,
        sequence=s,
        step=d,
        wrap=int(ring),
        n_AM=len(am),
        n_MA=len(ma),
        AM=short(am),
        MA=short(ma),
    )


def comparison():
    rows = []
    for tag, s in READINGS.items():
        for d in range(1, len(s)):
            for ring in [False, True]:
                rows.append(show(tag, s, d, ring))
        rows.append(show(tag + "_A_M_only", "".join(x for x in s if x in "AM")))
    for tag, s in {
        "seals": "MAHSFAMJUAMAHM",
        "first_seven": FOURTEEN[:7],
        "second_seven": FOURTEEN[7:],
        "first_positions": "MAFHSJU",
        "later_positions": "AMAMAHM",
        "different_first": "MAHSFJU",
        "twelve_1": TWELVE[:6],
        "twelve_2": TWELVE[6:],
        "father_line_Husayn": TWELVE[0] + TWELVE[2:],
        "child_line_back": (TWELVE[0] + TWELVE[2:])[::-1],
    }.items():
        rows.append(show(tag, s))
    return rows


def streams(src):
    n = len(src)
    places = set(range(n))
    for ai in combinations(range(n), src.count("A")):
        for mi in combinations(sorted(places.difference(ai)), src.count("M")):
            r = ["O"] * n
            for a in ai:
                r[a] = "A"
            for m in mi:
                r[m] = "M"
            yield "".join(r)


def census():
    values = []
    for tag, full in READINGS.items():
        target = label(full)
        shift = len(target) - len(TWELVE)
        offset = tuple(tuple((i + shift, j + shift) for i, j in lnk) for lnk in CORE)
        stats = {"all": Counter(), "endpoints": Counter(), "prefix_and_end": Counter()}
        for s in streams(target):
            am = s.count("AM")
            ma = s.count("MA")
            match = (am, ma) == (2, 1)
            pair = positions(s) if match else None
            row = Counter(
                n=1,
                both=int(match),
                same_positions=int(pair == CORE),
                relative_to_twelve=int(pair == offset),
                reversed_counts=int((am, ma) == (1, 2)),
                ring_both=int(
                    (am + int(s[-1] + s[0] == "AM"), ma + int(s[-1] + s[0] == "MA"))
                    == (2, 1)
                ),
            )
            stats["all"].update(row)
            if s[0] == target[0] and s[-1] == target[-1]:
                stats["endpoints"].update(row)
                if s[: shift + 1] == target[: shift + 1]:
                    stats["prefix_and_end"].update(row)
        assert stats["all"]["n"] == arrangements(target)
        for which, r in stats.items():
            values.append(dict(series=tag, filter=which, **r))
    return values


def list_match():
    z = []
    for row in c.read(HERE.parent / "seven-signs" / "lists.csv"):
        a, b = positions(row["names"])
        z.append(dict(**row, n_AM=len(a), n_MA=len(b), same_three=int((a, b) == CORE)))
    return z


def equations():
    cases = [
        "علي",
        "محمد",
        "نبيل",
        "حسين",
        "علي محمد",
        "محمد علي",
        "وتر",
        "الوتر",
        "رب",
        "الرب",
        "بر",
        "البر",
        "بسم",
        "البسم",
        "ملك",
        "الملك",
        "قدر",
        "القدر",
        "حمد",
        "الحمد",
        "و",
        "هو",
        "الله",
    ]

    def total(t):
        return value(t.replace(" ", ""))

    eq = {s: total(s) for s in cases}
    cases2 = {}
    for op, m, w, rb, br in [
        ("bare", "محمد", "وتر", "رب", "بر"),
        ("articles", "محمد", "الوتر", "الرب", "البر"),
        ("bare_doubled", "محممد", "وتر", "ربب", "برر"),
        ("articles_doubled", "محممد", "الوتر", "الربب", "البرر"),
    ]:
        x = total(("عليي" if op.endswith("doubled") else "علي") + m)
        cases2[op] = dict(
            one_pair=x,
            three=3 * x,
            witr=total(w),
            rb=total(rb),
            br=total(br),
            three_pairs_with_three_connectors=3 * (x + total("و")),
        )
    return dict(
        values=eq,
        checks=cases2,
        seven_times={u: 7 * eq[u] for u in ["حمد", "الحمد", "رب", "الرب"]},
        directions_at_fixed_total=["AM AM MA", "AM MA AM", "MA AM AM"],
    )


def run(out):
    rows = comparison()
    counts = census()
    actual = list_match()
    c.write(out / "steps.csv", rows)
    c.write(out / "census.csv", counts)
    c.write(out / "roster.csv", actual)
    save(out / "values.json", equations())
    return rows, counts, actual


if __name__ == "__main__":
    run(HERE)
