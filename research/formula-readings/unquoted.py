"""Preregistered five-way choices for the unquoted-verse study. No text leaves PRIVATE.
python3 -B unquoted.py RAW QURAN_JSON SIMPLE EVENTS OUT PRIVATE
"""

import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from claude_returns import fold
from moon_limits import source
from numeral_advice import alphabet, records, write


def norm(w):
    return [v for x in w if (v := fold(x))]


def tri(w):
    return set(zip(w, w[1:], w[2:]))


def score(a, b):
    a = set(a)
    b = set(b)
    return len(a & b) / (len(a) * len(b)) ** 0.5 if a and b else 0.0


def pick(gaps, words, q):
    for e in gaps:
        p = e["pin"]
        a = int(e["last_word"])
        b = int(e["first_word"]) - 1
        g = words[p][a:b]
        assert len(g) == int(e["gap"])
        v = int(e["boundary"]) + 1
        assert int(e["from_last"]) == v - 1 and int(e["to_first"]) == v + 1
        seen = p.startswith("BH") or v in (12019, 31027)
        span = range(int(e["from_first"]), int(e["to_last"]) + 1)
        gt = tri(norm(g))
        universe = range(v - 10, v + 11)
        choices = [
            i
            for i in universe
            if i in q and i // 1000 == v // 1000 and i not in span and not gt & tri(norm(q[i]))
        ]
        choices.sort(key=lambda i: (abs(len(q[i]) - len(q[v])), abs(i - v), i))
        flag = (
            "short"
            if len(g) < 8
            else "trigram"
            if gt & tri(norm(q[v]))
            else "few"
            if len(choices) < 4
            else ""
        )
        yield dict(
            id=int(e["event"]),
            pin=p,
            a=a,
            b=b + 1,
            s=v // 1000,
            v=v,
            seen=int(seen),
            flag=flag,
            options=[v] + choices[:4],
            g=g,
        )


def key(s):
    return sha256(("unquoted-28:" + s).encode()).hexdigest()


def run(r, j, t, events, o, d):
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    q = {s * 1000 + i: list(w) for (s, i), w in source(j, t)["simple"].items()}
    gaps = [
        e
        for e in csv.DictReader(events.open())
        if e["rule"] == "submitted" and e["source"] == "simple" and e["movement"] == "skip"
    ]
    assert len(gaps) == 56
    pins = {e["pin"] for e in gaps}
    _, v = alphabet(r)
    words = {p: [v[i] for i in w] for p, _, _, _, w in records(r, ("BH", "BB")) if p in pins}
    rows = list(pick(gaps, words, q))
    verses = set()
    chapters = set()
    for x in sorted(rows, key=lambda r: (r["seen"], r["v"], r["pin"], r["a"])):
        if not x["flag"]:
            if x["v"] in verses:
                x["flag"] = "repeat"
            else:
                verses.add(x["v"])
                x["flag"] = "exposed" if x["seen"] else "extra" if x["s"] in chapters else "primary"
                chapters.add(x["s"])
    write(
        o,
        "unquoted-screen",
        "event work left right words middle exposed status options",
        (
            [
                x["id"],
                x["pin"],
                x["a"],
                x["b"],
                len(x["g"]),
                x["v"],
                x["seen"],
                x["flag"],
                " ".join(map(str, x["options"])),
            ]
            for x in rows
        ),
    )
    print(Counter(x["flag"] for x in rows))
    eligible = [x for x in rows if x["flag"] in ("primary", "extra", "exposed")]
    print("exposed", [(x["pin"], x["v"], x["flag"]) for x in rows if x["seen"]])
    # Disjoint batches. Each model call contains at most one item per chapter.
    scores = []
    m = []
    deck = {}
    for wname in ("last", "prior"):
        groups = []
        for x in sorted(eligible, key=lambda r: key(wname + ":" + str(r["id"]))):
            if wname == "prior" and len(x["g"]) < 110:
                continue
            g = x["g"][-55:] if wname == "last" else x["g"][-110:-55]
            for group in groups:
                if len(group) < 6 and all(y["s"] != x["s"] for y, _ in group):
                    break
            else:
                group = []
                groups.append(group)
            group.append((x, g))
            sv = [score(norm(g), norm(q[i])) for i in x["options"]]
            leaders = [i for i, num in zip(x["options"], sv) if num == max(sv)]
            scores.append(
                [
                    wname,
                    x["id"],
                    x["flag"],
                    *["%.8f" % s for s in sv],
                    " ".join(map(str, leaders)),
                    int(x["v"] in leaders),
                    len(leaders),
                ]
            )
        for run in range(1, 4):
            for ii, group in enumerate(groups, 1):
                tag = wname[0] + str(ii) + "r" + str(run)
                pack = []
                for jj, (x, g) in enumerate(
                    sorted(group, key=lambda y: key(tag + " item " + str(y[0]["id"]))), 1
                ):
                    opts = sorted(
                        x["options"], key=lambda i: key(tag + " " + str(x["id"]) + " " + str(i))
                    )
                    card = (
                        f"Item {jj}\n"
                        + " ".join(g)
                        + "\n"
                        + "\n".join(l + "  " + " ".join(q[i]) for l, i in zip("ABCDE", opts))
                    )
                    m.append(
                        [
                            tag,
                            jj,
                            wname,
                            run,
                            x["id"],
                            *opts,
                            "ABCDE"[opts.index(x["v"])],
                            sha256(card.encode()).hexdigest(),
                        ]
                    )
                    pack.append(card)
                deck[tag] = "\n\n".join(pack)
        print(wname, "cases", sum(map(len, groups)), "batches", list(map(len, groups)))
    (d / "packets.json").write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n")
    write(o, "unquoted-choices", "packet item part reader event A B C D E answer card_sha256", m)
    write(
        o,
        "unquoted-overlap",
        "part event status target foil1 foil2 foil3 foil4 best target_best ties",
        scores,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
