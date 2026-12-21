"""Check whether the ruby follows wine, a name of permanence or a change of direction.
All searches are lexical. The tables keep ambiguous matches as well as the narrower counts."""

from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import csv
import gzip
import re
import sys

from names import write, dump
from sources import works
from school import samples
from directions import cue
from gems import raw_gems, positions, NAMES, ROLE, R, C, liquid, labelled, refs, Hits
from colours import index
from connector import FAMILY

HERE = Path(__file__).resolve().parent
HOUSE = index(
    (
        "بيت بيوت دار ديار حجرة حجره حجر حجرات غرفة غرفه غرف غرفات قصر قصور خانه خانها سرا ايوان مسكن مساكن",
    ),
    ("", "هم", "ها", "ه", "ك", "ي", "نا"),
)
DEATH = re.compile(
    r"(?:[وف]?بعد|[وف]?پس)(?: از)? (?:ال)?(?:موت|وفاة|وفات|مرگ|فوت|ممات|صعود|رحلت|انقضاء|ارتحال)[^ ]*(?= |$)"
)
# 'bab' also arises from adding a preposition to water in Persian.
AMBIGUOUS = {"باب", "وباب", "فباب", "بالباب", "الباب", "والباب", "فالباب", "للباب", "بباب", "وللباب"}


def read(file):
    path = HERE / file
    with (gzip.open if file.endswith(".gz") else open)(path, "rt", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def by_scope(key):
    sub = key[:2]
    yield sub
    if sub in ("BB", "BH") and key not in ("BB00004", "BH00084"):
        yield sub + "-other"


def neighbors():
    stats = defaultdict(Counter)
    for row in read("near-gem.csv.gz"):
        if row["group"] not in ("liquid", "noun", "name"):
            continue
        unambiguous = row["coloured"] == "1" and row["word"] not in AMBIGUOUS
        for scope in by_scope(row["id"]):
            for span in (4, 12, 40):
                if abs(int(row["distance"])) > span:
                    continue
                for strict in ("all", "filtered"):
                    if strict == "filtered" and not unambiguous:
                        continue
                    key = scope, span, strict, row["group"], row["gem"], row["rank"]
                    c = stats[key]
                    c["pairs"] += 1
                    c["nearest"] += int(row["closest"])
                    c["tie"] += int(row["closest"]) * int(row["tie"])
                    c["isolated"] += int(
                        not any(row[a + "_between"] for a in ("gems", "nouns", "colours"))
                    )
    write(
        "gem-relations.csv",
        "scope radius filter family gem target pairs nearest tied clear",
        [(*k, c["pairs"], c["nearest"], c["tie"], c["isolated"]) for k, c in stats.items()],
    )


def drink_test():
    rows = read("drink-links.csv.gz")
    counts = defaultdict(Counter)
    unique = defaultdict(set)
    hitset = defaultdict(set)
    examples = []
    for row in rows:
        k = row["id"]
        d = row["drink"]
        root = row["root"]
        seq = row["gems12"]
        for scope in by_scope(k):
            for strict in ("all", "filtered"):
                if strict == "filtered" and row["word"] in AMBIGUOUS:
                    continue
                for r in ("any", root or "-"):
                    key = scope, strict, d, r
                    c = counts[key]
                    c["tests"] += 1
                    c["any"] += bool(seq)
                    c["own"] += d in seq
                    c["by_name"] += bool(root and root in seq)
                    c["ruby"] += "4" in seq
                    unique[key].add(row["cluster"])
                    if "4" in seq:
                        hitset[key].add(row["cluster"])
        if seq:
            examples.append(
                tuple(
                    row[f] for f in "id start cluster drink word next root gems12 at12 words12".split()
                )
            )
    write(
        "gem-drinks.csv",
        "scope filter drink complement positions any same_row by_root ruby families families_ruby",
        [
            (
                *k,
                c["tests"],
                c["any"],
                c["own"],
                c["by_name"],
                c["ruby"],
                len(unique[k]),
                len(hitset[k]),
            )
            for k, c in counts.items()
        ],
    )
    write("gem-drink-hits.csv", "id start cluster drink word next root gems12 at12 words12", examples)


def orders():
    counts = defaultdict(Counter)
    swaps = defaultdict(Counter)
    for r in read("invocations.csv"):
        if r["scope"] != "one" or r["both_articles"] != "1":
            continue
        a, b = r["third"], r["fourth"]
        for s in ("all", r["position"]):
            k = r["id"][:2], s
            c = counts[k]
            c["pairs"] += 1
            c["signature"] += r["without_conjunction"] == "3 4 6 6"
            c["raw"] += r["lengths"] == "3 4 6 6"
            c["first"] += a == "الاقدس"
            c["last"] += b == "الاقدس"
            c["forward"] += (a, b) == ("الامنع", "الاقدس")
            c["backward"] += (a, b) == ("الاقدس", "الامنع")
            if a != b:
                q = swaps[(*k, *sorted((a, b)))]
                orient = "a" if a < b else "b"
                q[orient] += 1
                signals = set("".join(cue(t) for t in r["direction"].split()))
                for z in signals:
                    q[orient + z] += 1
                q[orient + "r"] += bool(r["roles"])
    write(
        "invocation-counts.csv",
        "author position pairs shape raw aqdas_first aqdas_last amna_aqdas aqdas_amna",
        [
            (*k, *(v[a] for a in "pairs signature raw first last forward backward".split()))
            for k, v in counts.items()
        ],
    )
    write(
        "invocation-orders.csv",
        "author position first second ab ba ab_down ba_down ab_up ba_up ab_return ba_return ab_roles ba_roles",
        [
            (*k, *(v[a] for a in "a b aD bD aA bA aR bR ar br".split()))
            for k, v in swaps.items()
            if v["a"] and v["b"]
        ],
    )


def surroundings(x, stones, out, verbs):
    gs = Hits(stones)
    names = Hits(positions(x.w, NAMES))
    roles = Hits(positions(x.w, ROLE))
    nouns = Hits(positions(x.w, R))
    colours = Hits(positions(x.w, C))
    cups = Hits(list(liquid(x.w)))
    rooms = Hits(positions(x.w, HOUSE))
    for j, (i, r) in enumerate(stones):
        start = max(0, i - 40)
        stop = i + 41
        active = rooms.within(i, 40)
        before = DEATH.findall(" ".join(x.w[start:i]))
        after = DEATH.findall(" ".join(x.w[i + 1 : stop]))
        direct = [(a, b) for a, b in active if i - 3 <= a < i]
        a, b = i + 1, min(stop, stones[j + 1][0] if j + 1 < len(stones) else stop)
        near = names.between(a, b - 1)
        out.append(
            (
                x.key,
                x.loc(i),
                r,
                x.w[i],
                FAMILY.get(x.key, x.key),
                gs.letters(start, stop - 1),
                labelled(x, active),
                refs(x, direct),
                " ".join(before),
                " ".join(after),
                names.letters(a, b - 1),
                labelled(x, near),
                roles.letters(a, b - 1),
                nouns.letters(a, b - 1),
                colours.letters(a, b - 1),
                cups.letters(a, b - 1),
            )
        )
        if near:
            verbs[x.author]["has"] += 1
            verbs[x.author]["first_matches"] += near[0][1] == r
            verbs[x.author]["any_matches"] += r in names.letters(a, b - 1)


def main(collection, school, prayers):
    houses = []
    stats = defaultdict(Counter)
    for x in chain(works(collection, Path(prayers)), samples(Path(school))):
        if x.author not in ("BB", "BH", "AB", "SA", "SK"):
            continue
        gems = list(raw_gems(x.w))
        if gems:
            surroundings(x, gems, houses, stats)
    write(
        "gem-settings.csv",
        "id at gem form cluster near_gems houses preceding_house death_before death_after name_seq names roles roots colours drinks",
        houses,
    )
    dump("gem-settings.json", stats)
    neighbors()
    drink_test()
    orders()


if __name__ == "__main__":
    main(*sys.argv[1:])
