"""The two possible 170s and the actual ordered letters of the ninth family."""

from collections import defaultdict, Counter
from itertools import chain, groupby
import re
import sys
from forecast import brl
from ladder import LOOK, weight
from nine import author, stem
from ninth import GLYPH, TECH, F
from sources import table, save
from voice import all_works
from school import samples
from copies import reference

NEAR = re.compile(
    r"اسم|اعظم|مثل|قدر|مساو|سواء|طبق|هندسة|هندسه|مرتبه|مرتبة|مراتب|عدد|عده|عدة|حساب|عروج|صعود|نزول|رتبه|رتبة"
)
DOUBLING = re.compile("ضرب|اضعاف|تثليث|مثلت|مثلث|ثلاث|ثلث|ثلاث[هة]|ثلاثا|سهبرابر")
PROPHET = re.compile("^[وفبلك]?(?:موسي|موسا|كليم|الكليم)$")
DIR = re.compile("نز[لو]|صع[دو]|تصاعد|ترق|انتقل|عروج|عرج|ارتقا|رجع|رجوع|عود|هبط|قوس")
SA = re.compile(
    "^[وفبكل]?(?:ال)?(?:عصي|عصا|عصاي|عصاك|عصاه|عصاتي|عصاتك|عصاته|عصيان|عصيهم|عصيك|عصيه|عصينا|عصيت|عصيا|اعصي|عصايا)$"
)
ORD = {"9": "1", "90": "2", "900": "3"}
STAFF = ("عصي", "عصا", "عصاي")

TRI = "تقي"


def flags(w, a, b, margin):
    r = range(max(0, a - margin), min(b + margin + 1, len(w)))
    return [" ".join(w[i] for i in r if expr.search(w[i])) for expr in (NEAR, DIR, PROPHET, DOUBLING)]


def sequence(x, seq, mode, stats, rows):
    w = x.w
    s = stats[author(x) + "/" + mode]
    groups = [(v, [p for p, _ in terms]) for v, terms in groupby(seq, key=lambda u: u[1])]
    for z, (v, positions) in enumerate(groups):
        for length in (3, 4, 5):
            r = groups[z : z + length]
            if len(r) < length:
                continue
            order = "".join(ORD[str(u)] for u, t in r)
            if len(set(order)) != 3:
                continue
            p = [positions[-1]] + [i for a, t in r[1:-1] for i in t] + [r[-1][1][0]]
            a, b = p[0], p[-1]
            if b - a >= 250:
                continue
            s[order] += 1
            others = [
                i for i in range(a + 1, b) if len(w[i]) == 1 and w[i] not in ("و", "ف", "ط", "ص", "ظ")
            ]
            motion = [i for i in range(a + 1, b) if DIR.search(w[i])]
            rows["ninth"].append(
                [
                    x.key,
                    mode,
                    order,
                    x.refs(p),
                    " ".join(w[i] for i in p),
                    b - a + 1,
                    len(others),
                    x.refs(motion),
                    " ".join(w[i] for i in motion),
                    any(TECH.search(t) for t in w[max(0, a - 40) : b + 41]),
                ]
            )


def scan(x, rows, stats):
    w = x.w
    sticks = []
    persons = []
    tri = []
    q = []
    events = []
    letters = []
    panel = "typed" if x.key.startswith("V") and x.key[1:].isdigit() else author(x)
    s = stats[panel + "/counts"]
    for i, t in enumerate(w):
        if t in GLYPH:
            letters.append((i, GLYPH[t]))
        if "عص" in t and SA.fullmatch(t):
            sticks.append(i)
            s["all"] += 1
        if t in LOOK:
            if LOOK[t] == "Q":
                q.append(i)
            if LOOK[t] in ("B", "M"):
                events.append(i)
        if t.endswith("تقي") and stem(t) == TRI:
            tri.append(i)
        if t.endswith(("موسي", "موسا", "كليم")) and PROPHET.search(t):
            persons.append(i)
        if "فرس" in t or "تفري" in t or "فراس" in t:
            if F.search(t):
                stats[panel + "/terms"][t] += 1
    for model, ev in (
        ("full", [(i, n) for i, n in letters if w[i].endswith(("طاء", "صاد", "ظاء"))]),
        ("short", [(i, n) for i, n in letters if len(w[i]) > 1]),
        ("letters", [(i, n) for i, n in letters if len(w[i]) == 1]),
        ("combined", letters),
    ):
        if len(ev) >= 3:
            sequence(x, ev, model, stats, rows)
    for i in sticks:
        word = stem(w[i])
        n = weight(w[i])
        ref = word if word in STAFF else "other"
        s[ref] += 1
        near = [j for j in persons if abs(i - j) <= 100]
        qs = [j for j in q if abs(i - j) <= 100]
        threes = [j for j in tri if abs(i - j) <= 100]
        peaks = [j for j in events if abs(i - j) <= 40]
        seen = any((LOOK[w[j]] == "B" and j < i) or (LOOK[w[j]] == "M" and i < j) for j in peaks)
        s[ref + "_Moses"] += int(bool(near))
        s[ref + "_Q"] += int(bool(qs))
        s[ref + "_triangle"] += int(bool(threes))
        s[ref + "_next"] += int(bool(peaks))
        if near or qs or threes or peaks:
            rows["contexts"].append(
                [
                    x.key,
                    x.loc(i),
                    w[i],
                    n,
                    x.refs(near),
                    x.refs(qs),
                    x.refs(threes),
                    x.refs(peaks),
                    int(seen),
                ]
            )
        for j in qs + threes:
            a, b = sorted([i, j])
            ties = [u for u in persons if a - 100 <= u <= b + 100]
            events_near = [u for u in events if min(abs(u - a), abs(u - b)) <= 40]
            rows["equivalents"].append(
                [
                    x.key,
                    x.loc(i),
                    w[i],
                    n,
                    x.loc(j),
                    w[j],
                    weight(w[j]),
                    j - i,
                    x.refs(ties),
                    x.refs(events_near),
                    *flags(w, a, b, 40),
                ]
            )
    for j in q:
        for u in tri:
            if abs(j - u) > 100:
                continue
            a, b = sorted([j, u])
            rows["third"].append([x.key, x.loc(j), w[j], x.loc(u), w[u], u - j, *flags(w, a, b, 40)])


def main(path, extra, simple, early, schoolpath, volumes, typed):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    for x in chain(
        all_works(path, extra, simple, early), samples(schoolpath), brl(volumes), reference(typed)
    ):
        scan(x, rows, stats)
    for k, v in stats.items():
        if k.endswith("/terms"):
            for t, count in v.items():
                rows["discernment"].append([k.split("/")[0], t, weight(t), count])
    for name, fields in {
        "ninth": "source mode order positions words span other_letters where motion technical",
        "contexts": "source at form total Moses Quddus Taqi main expected_side",
        "equivalents": "source at term n near partner value offset Moses states indicators motion names triple",
        "third": "source at word near other offset indicators motion names triple",
        "discernment": "panel word value tokens",
    }.items():
        table("staff-" + name + ".csv", fields, rows[name])
    save("staff.json", {k: v for k, v in stats.items() if not k.endswith("/terms")})
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
