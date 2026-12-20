"""Forecast the end of an open interval, including the five-word Persian case.

See sunset-plan.md. No answer determines whether its own row exists.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from typing import NamedTuple
from corners import BH, args, panels, value, save, save_zip
from readings import FOLDER, position, annotations, read
from measure import BOTH, VALUES, signature
from four_places import saved_zip, grouped
from hearing import mode

SUN = "شمس"
SCENE = "شمس بيان از مطلع وحي رحمن بقسمي در زبر و الواح اشراق فرموده كه ملكوت بيان و جبروت تبيان".split()
DISC = "BH00587"
T = "ت"
LETTER = {v: k for k, v in VALUES.items()}
LOW, HIGH = "ملكوت", "جبروت"
PAIRS = {
    (c + d + h, d + r): (s, ("w" if c else "") + ("article" if d else "bare"))
    for h, r, s in [(LOW, HIGH, 1), (HIGH, LOW, -1)]
    for d in ("", "ال")
    for c in ("", "و")
}
EMPTY = "—"


class Site(NamedTuple):
    test: str
    length: int
    i: int
    j: int
    m: str
    x: str
    full: int
    tier: str
    sign: int


def art(x):
    return "ال" if x.startswith("ال") else ""


def change(x, letter=T, sign=1):
    a = art(x)
    b = x[len(a) :]
    if not b or not letter:
        return EMPTY
    if sign == 1:
        return a + letter + b
    if b.startswith(letter) and len(b) > 1:
        return a + b[1:]
    return EMPTY


def variants(m, x, sign):
    a, b = value(m), value(x)
    up = con = down = ""
    if a is not None and b is not None:
        up, down, con = b + a, b - a, b + sign * a
    c = LETTER.get(a)
    return (up, down, con, change(x, c), change(x, c, sign))


def raw(w, joined=False):
    """Yield sites in source order within each test and each length."""
    n = len(w)
    for i, z in enumerate(w):
        if z == SUN and i + 1 < n:
            x = w[i + 1]
            s = -1 if change(x, T, -1) != EMPTY else 1
            tier = "literal" if x in BOTH else "general"
            for name, distance in [("sun", n - i), ("back", i + 2)]:
                for length in range(5, min(40, distance) + 1):
                    j = i + length - 1 if name == "sun" else i + 2 - length
                    yield Site(name, length, i, j, z, x, int(distance >= 40), tier, s)
        if joined or z != "و" or not 2 <= i < n - 2:
            continue
        p, x, r = w[i - 2], w[i - 1], w[i + 1]
        if (p, r) in PAIRS:
            sign, tier = PAIRS[p, r]
            yield Site("realm", 5, i - 2, i + 2, SUN, x, 1, tier, sign)
        elif x in BOTH:
            yield Site(
                "other",
                5,
                i - 2,
                i + 2,
                SUN,
                x,
                1,
                "other",
                -1 if change(x, T, -1) != EMPTY else 1,
            )
        # Here i is the conjunction. Y is at i+2 and X at j+1.
        # At length 8 there is one intervening word before P.
        for j in range(max(0, i - 37), i - 4):
            if w[j + 1] != x:
                continue
            m = w[j]
            long = len(m) >= 2 and min(len(x), len(p), len(r)) >= 3
            yield Site(
                "pair",
                i + 3 - j,
                j,
                i + 2,
                m,
                x,
                int(i >= 37),
                "long" if long else "short",
                1,
            )


def tag(g, k):
    return "discovery" if k == DISC else "BH" if g in BH else g


def sites(ps):
    for no, (n, w) in enumerate(ps.items(), 1):
        for a in raw(w):
            yield no, n, "written", w, a, a.i, a.j
        if SUN not in w:
            continue
        joined = list(grouped(w))
        indices = [i for i, v in enumerate(w) if v != "و"]
        if len(joined) > len(indices):
            indices.append(len(w) - 1)
        assert len(indices) == len(joined)
        for a in raw(joined, True):
            yield no, n, "joined", joined, a, indices[a.i], indices[a.j]


def complete(a):
    return a.length == 19 or a.test in ("realm", "other")


def has_sun(w):
    return (i for i, x in enumerate(w) if x == SUN)


def shape(w, j, x):
    return w[j - 3 : j - 1] == [x, "و"]


def forecast(fmt, a, w):
    up, down, cons, letter, exact = variants(a.m, a.x, a.sign)
    # Ordinary comparison uses the true preceding word. The five-place
    # forecast never uses that word, nor does the arithmetic prediction.
    prev = w[a.j - 1] if a.j else ""
    five = ""
    five_rev = ""
    if fmt == "written" and a.test == "sun" and a.length == 19:
        five = " ".join([LOW, a.x, "و", HIGH, letter])
        five_rev = five if a.sign == 1 else " ".join([HIGH, a.x, "و", LOW, exact])
    return dict(
        add=up,
        subtract=down,
        signed=cons,
        insert=letter,
        direct=exact,
        five=five,
        flex=five_rev,
        prev=prev,
    )


def document(panel, g, k, no, n, fmt, w, a, i, j, lang):
    fields = forecast(fmt, a, w)
    prev = fields.pop("prev")
    early = a.j - 4 if fields["five"] else a.j
    mask = signature(
        " ".join(
            "_" if early <= d <= a.j else w[d]
            for d in range(min(a.i, early), max(a.i + 2, a.j + 1))
        )
    )
    return dict(
        panel=panel,
        group=g,
        id=k,
        lang=lang,
        no=no,
        fmt=fmt,
        test=a.test,
        length=a.length,
        start=position(n, i),
        at=position(n, j),
        slot=a.j + 1,
        opening=a.m if a.test not in ("realm", "other") else "",
        x=a.x,
        full=a.full,
        tier=a.tier,
        sign=a.sign,
        **fields,
        ordinary=prev,
        mask=mask,
        earlier="",
        para="",
        work="",
        library="",
        strict=0,
        five_strict="",
    )


class Controls:
    """BB mode by preceding token, holding out a whole BB work."""

    def __init__(self):
        self.all = defaultdict(Counter)
        self.own = defaultdict(Counter)
        self.cache = {}

    def learn(self, k, ps):
        for w in ps.values():
            for fmt, v in [("written", w), ("joined", list(grouped(w)))]:
                for p, y in zip(v, v[1:]):
                    self.all[fmt, p][y] += 1
                    self.own[k, fmt, p][y] += 1

    def pick(self, k, fmt, p):
        k = k if k.startswith("BB") else ""
        key = k, fmt, p
        if key not in self.cache:
            d = self.all.get((fmt, p), {})
            if k and key in self.own:
                d = d - self.own[key]
            self.cache[key] = mode(d)
        return self.cache[key]


def flags(rows, selections, volumes):
    bh = [r for r in rows if r["panel"] == "BH"]
    group = []
    parents = []
    for r in bh:
        if r["five"]:
            n, j = r["at"].split(".")
            group.append(
                dict(r, at=" ".join(position(n, i) for i in range(int(j) - 5, int(j))))
            )
            parents.append(r)
    all_rows = bh + group
    annotations(all_rows, selections, volumes)
    points = defaultdict(set)
    paragraphs = set()
    for source, sites0 in [
        ("records", read(FOLDER / "guesses.csv")),
        ("corners", saved_zip(FOLDER / "corner-guesses.csv.gz")),
    ]:
        for z in sites0:
            for pt in z["at"].split():
                points[z["id"], pt].add(source)
                paragraphs.add((z["id"], pt.split(".")[0]))
    for r in all_rows:
        k = r["id"]
        earlier = set().union(*(points.get((k, p), set()) for p in r["at"].split()))
        if earlier:
            r["earlier"] = (r["earlier"] + " " + " ".join(sorted(earlier))).strip()
        if (k, r["at"].split(".")[0]) in paragraphs:
            r["para"] = 1
            r["strict"] = 0
    for r, extended in zip(parents, group, strict=True):
        r["five_strict"] = extended["strict"]


def seal(h, k, n, fmt, a, w):
    # Includes every length, in source order. Mode comparisons can be
    # reconstructed from the committed code and the BB panel.
    h.update(
        f"{k} {n} {fmt} {a!r} {variants(a.m, a.x, a.sign)!r} {w[a.j - 1] if a.j else ''}\n".encode()
    )


def collect(opts):
    sizes = defaultdict(Counter)
    selections = {}
    control = Controls()
    hashes = defaultdict(sha256)
    rows = []
    for g, k, ps, lang in panels(opts):
        label = tag(g, k)
        sizes[label]["works"] += 1
        sizes[label]["words"] += sum(map(len, ps.values()))
        if label == "BB":
            control.learn(k, ps)
        for no, n, fmt, w, a, i, j in sites(ps):
            sizes[label][fmt + "_" + a.test] += 1
            seal(hashes[label], k, n, fmt, a, w)
            if not complete(a):
                continue
            rows.append(document(label, g, k, no, n, fmt, w, a, i, j, lang))
            if label == "BH":
                selections[k] = ps
    flags(rows, selections, opts.volumes)
    for r in rows:
        r["ordinary"] = control.pick(r["id"], r["fmt"], r["ordinary"])
    for label, stat in sizes.items():
        stat["sha256"] = hashes[label].hexdigest()
    return rows, sizes


def checks():
    assert len(SCENE) == 19 and sum(map(value, SCENE)) == 4220
    assert len(list(grouped(SCENE))) == 17
    assert [value(x) for x in (SUN, SCENE[1], SCENE[-1])] == [400, 63, 463]
    assert change("التبيان", T, -1) == "البيان" and change("الت", T, -1) == EMPTY
    assert variants(SUN, "تبيان", -1) == (863, 63, 63, "تتبيان", "بيان")
    assert change("البيان") == "التبيان" and change("ال") == EMPTY
    used = [a for a in raw(SCENE) if complete(a)]
    assert [a.test for a in used] == ["sun", "realm", "pair"]
    assert all(a.j == 18 and a.x == "بيان" for a in used)
    assert forecast("written", used[0], SCENE)["five"].split() == SCENE[-5:]
    assert all(
        a.j == 0
        for a in raw(SCENE[:-2] + [SUN, "تبيان"])
        if a.test == "back" and a.length == 19
    )
    assert list(raw("فتح الحق في كتاب الحق و قوله ذكر".split()))[0].length == 8
    assert not list(raw("فتح الحق كتاب الحق و قوله ذكر".split()))
    assert PAIRS["والجبروت", "الملكوت"] == (-1, "warticle")
    assert ("جبروت", "الملكوت") not in PAIRS
    assert len([a for a in raw(SCENE[:-1]) if complete(a)]) == 0
    assert shape(SCENE, 18, "بيان")
    assert list(raw(SCENE[:-1] + ["ز"])) == list(raw(SCENE))
    assert all(a.full == 1 for a in raw([SUN] + ["X"] * 39) if a.test == "sun")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opt = args()
    table, counts = collect(opt)
    save_zip(opt.out / "sunset-guesses.csv.gz", table)
    save(opt.out / "sunset-sources.json", counts)
    print(len(table), "primary forecasts")
    print(Counter((r["test"], r["fmt"]) for r in table if r["panel"] == "BH"))
