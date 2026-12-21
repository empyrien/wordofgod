"""Start at two ordinary nouns, with all later words hidden at selection."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from realms import HERE, ORIGIN, WORLDS, c, words
from spacing import RUBY, POWER

M, J, L, N = "ملكوت جبروت لاهوت ناسوت".split()
EXPECT = {"M": [L, "ياقوت", N, "جلال", "جمال"], "L": [M, N]}
NAMES = {**WORLDS, **RUBY}
GLOSS = {**NAMES, **words(["جلال", "جمال"])}
POWER_H = words(["قوه"])


def positions(w):
    marks = [(i, WORLDS[x]) for i, x in enumerate(w) if x in WORLDS]
    for (i, v), (j, z) in zip(marks, marks[1:]):
        if v in (M, L) and z == J and j - i <= 19:
            yield ("M" if v == M else "L"), i, j


def word(w, i):
    return w[i] if 0 <= i < len(w) else "-"


def read(w, i, j, t):
    g = j - i
    expected = EXPECT[t]
    n = 3 if t == "M" else 2
    indices = [j + x * g for x in range(1, len(expected) + 1)]
    targets = [word(w, p) for p in indices]
    correct = [int(GLOSS.get(x) == y) for x, y in zip(targets, expected)]
    full = int(all(correct[:n]))
    scan = []
    for x in w[j + 1 :]:
        if x in NAMES:
            scan.append(NAMES[x])
        if len(scan) == n:
            break
    out = dict(
        gap=g,
        room=int(indices[n - 1] < len(w)),
        targets=" ".join(targets),
        bits="".join(map(str, correct)),
        right=full,
        scan=int(scan == expected[:n]),
        scan_words=" ".join(scan),
    )
    for offset, key in ((-1, "left"), (1, "rightward")):
        rx = [
            int(GLOSS.get(word(w, p + offset)) == y) for p, y in zip(indices, expected)
        ]
        out[key] = int(all(rx[:n]))
        out[key + "_bits"] = "".join(map(str, rx))
    out["overlap"] = (
        "spacing"
        if full and not out["scan"]
        else ("scan" if out["scan"] and not full else "")
    )
    out["extension"] = int(all(correct[n:])) if t == "M" else ""
    out["entire"] = int(all(correct)) if t == "M" else ""
    out["room5"] = int(indices[-1] < len(w)) if t == "M" else ""
    out["split"] = " ".join(
        str(q + 1)
        for q, (p, z) in enumerate(zip(indices, expected))
        if not correct[q] and p + 1 < len(w) and GLOSS.get(w[p] + w[p + 1]) == z
    )
    return out


def extra(update, books):
    _, _, new, _ = c.manifest()
    available, blocked = c.catalogue(update, c.NEW)
    found = set()
    for pin, paragraphs in c.inventory(update, c.NEW, available, blocked, "BH", new):
        found.add(pin)
        for n, w in paragraphs.items():
            yield "added", pin, n, w
    assert found == new
    for pin, n, w in c.library(books):
        yield "library", pin, n, w


def trace(w, i, j, t):
    # Index every contiguous seven-word window covering both start anchors
    # or the first subsequent position. No assumption that the earlier copy matched.
    prediction = 2 * j - i
    return [
        tuple(w[q : q + 7])
        for q in range(max(0, j - 6), min(len(w) - 6, prediction + 1))
        if (q <= i and j < q + 7) or (q <= prediction < q + 7)
    ]


def score(rows):
    count = len(rows)
    keys = ["room", "right", "left", "rightward", "scan"]
    if count and rows[0]["kind"] == "M":
        keys += ["entire", "extension", "room5"]
    result = dict(n=count, **{k: sum(x[k] for x in rows) for k in keys})
    result["wins"] = sum(x["right"] > x["scan"] for x in rows)
    result["losses"] = sum(x["right"] < x["scan"] for x in rows)
    for k in ("bits", "left_bits", "rightward_bits"):
        result[k] = [sum(int(b) for b in group) for group in zip(*(x[k] for x in rows))]
    if count and rows[0]["kind"] == "M":
        result["next_after_full"] = sum(x["bits"].startswith("1111") for x in rows)
    return result


def tally(out):
    results = {}
    for group in ("BB", "BH", "added", "library"):
        for typ in ("M", "L"):
            rows = [r for r in out if r["set"] == group and r["kind"] == typ]
            for key, keep in [
                ("all", rows),
                ("main", [x for x in rows if x["main"]]),
                ("first", [x for x in rows if x["first"]]),
                ("outside_site", [x for x in rows if x["outside_first"]]),
                ("outside_family", [x for x in rows if x["new_family"] and x["first"]]),
                (
                    "other_site_same_family",
                    [x for x in rows if not x["new_family"] and x["outside_first"]],
                ),
            ]:
                if group in ("added", "library") and key not in ("all", "first"):
                    continue
                results["/".join((group, typ, key))] = score(keep)
    return results


def scan(collection, update, books):
    fam = {
        x["pin"]: x["main"]
        for x in c.read(HERE.parent / "text-families/components.csv")
    }
    previous = defaultdict(list)
    previous_family = set()
    rows = c.read(HERE / "windows.csv")
    for r in rows:
        previous[r["pin"], int(r["paragraph"])].append((int(r["start"]), int(r["end"])))
        previous_family.add(r["family"])
    data = []
    looking = defaultdict(list)
    for group, pin, n, w in extra(update, books):
        for typ, i, j in positions(w):
            record = dict(
                set=group,
                pin=pin,
                paragraph=n,
                kind=typ,
                start=i + 1,
                second=j + 1,
                **read(w, i, j, typ),
            )
            record.update(prior=0, new_family="", main=1, example="")
            data.append(record)
            if record["right"]:
                for key in trace(w, i, j, typ):
                    looking[key].append(record)
    for pin, _, raw in c.inv.records(collection):
        recordable = fam[pin] != fam[ORIGIN]
        for n, s in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(s).split()
            if looking:
                for k in range(len(w) - 6):
                    key = tuple(w[k : k + 7])
                    if key in looking:
                        for hit in looking[key]:
                            if not hit["example"]:
                                hit["example"] = f"{pin}.{n}.{k + 1}"
            if not recordable:
                continue
            for typ, i, j in positions(w):
                prior = any(a <= i + 1 and j + 1 <= b for a, b in previous[pin, n])
                record = dict(
                    set=pin[:2],
                    pin=pin,
                    paragraph=n,
                    kind=typ,
                    start=i + 1,
                    second=j + 1,
                    **read(w, i, j, typ),
                )
                record.update(
                    prior=int(prior),
                    new_family=int(fam[pin] not in previous_family),
                    main=int(fam[pin] == pin),
                    example="",
                )
                data.append(record)
    seen = set()
    outside = set()
    data.sort(key=lambda r: (r["set"], r["pin"], r["paragraph"], r["start"]))
    for t in data:
        key = (t["pin"], t["kind"])
        t["first"] = int(t["main"] and key not in seen)
        seen.add(key)
        t["outside_first"] = int(t["main"] and not t["prior"] and key not in outside)
        if not t["prior"]:
            outside.add(key)
    return data


def predecessors(collection):
    windows = defaultdict(list)
    for r in c.read(HERE / "spacing.csv"):
        if r["spacing"] == "M" and r["main"] == "1":
            windows[r["pin"]].append(r)
    observations = []
    for pin, _, raw in c.inv.records(collection):
        if pin not in windows:
            continue
        ps = c.inv.paragraphs(raw)
        for r in windows[pin]:
            w = c.inv.normalize(ps[int(r["paragraph"]) - 1]).split()
            i = int(r["inner_position"]) - 1
            j = i - 2 if w[i - 1] == "و" else i - 1
            assert w[i] == r["inner_word"] and w[i - 1] == r["before"]
            observations.append(
                dict(
                    pin=pin,
                    paragraph=r["paragraph"],
                    position=i + 1,
                    primary=r["primary"],
                    token=w[i],
                    direct=int(w[i - 1] in POWER),
                    previous=w[j],
                    skipped=int(j == i - 2),
                    power=int(w[j] in POWER),
                    heh=int(w[j] in POWER_H),
                )
            )
    return sorted(
        observations, key=lambda r: (r["pin"], int(r["paragraph"]), r["position"])
    )


def main(collection, update, books, out):
    out.mkdir(exist_ok=True, parents=True)
    data = scan(collection, update, books)
    pred = predecessors(collection)
    stats = tally(data)
    for r in ("1", "0"):
        x = [s for s in pred if s["primary"] == r]
        stats["before/" + r] = {
            k: sum(t[k] for t in x) for k in ("direct", "skipped", "power", "heh")
        }
        stats["before/" + r]["n"] = len(x)
    c.write(out / "forward.csv", data)
    c.write(out / "before.csv", pred)
    c.save(out / "forward.json", stats)
    for k, x in stats.items():
        print(
            k,
            " ".join(
                str(x[y]) for y in ("n", "right", "scan", "bits", "entire") if y in x
            )
            if "right" in x
            else x,
        )
    print(Counter((r["set"], r["right"]) for r in data))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
