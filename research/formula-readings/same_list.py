"""Construct common alternatives and a no-menu reading test, retaining all main windows."""

import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from string import ascii_uppercase

from claude_returns import fold
from moon_limits import source
from numeral_advice import alphabet, records, write
from unquoted import norm


def h(s):
    return sha256(s.encode()).hexdigest()


def key(tag, n):
    return h("same-set-28/" + tag + "/" + str(n))


def units(r, j, t, screen):
    q = {s * 1000 + i: list(w) for (s, i), w in source(j, t)["simple"].items()}
    rr = [
        x for x in csv.DictReader(screen.open()) if x["status"] in ("primary", "extra", "exposed")
    ]
    pins = {x["work"] for x in rr}
    _, v = alphabet(r)
    w = {p: [v[i] for i in t0] for p, _, _, _, t0 in records(r, ("BB", "BH")) if p in pins}
    data = {
        int(x["event"]): (
            x["work"],
            int(x["middle"]),
            x["status"],
            w[x["work"]][max(int(x["left"]), int(x["right"]) - 56) : int(x["right"]) - 1],
        )
        for x in rr
    }
    assert len(data) == len({t[1] for t in data.values()}) == 32
    return data, q


def sets(data):
    main = [i for i, (p, v, s, w) in data.items() if s == "primary"]
    count = Counter(v // 1000 for p, v, s, w in data.values() if s != "exposed")
    groups = {"full": main, "masked": main}
    for c, n in sorted(count.items()):
        if n >= 4:
            groups[f"ch{c}"] = [
                i for i, (p, v, s, w) in data.items() if s != "exposed" and v // 1000 == c
            ]
    return groups


def groupwords(label, ii, data, q):
    hide = {s for i in ii for s in norm(q[data[i][1]])} if label == "masked" else set()
    return {i: [("□" if fold(z) in hide else z) for z in data[i][-1]] for i in ii}


def generate(r, j, t, screen, o, d):
    data, q = units(r, j, t, screen)
    groups = sets(data)
    packs = {}
    m = []
    coverage = []
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    for label, ii in groups.items():
        words = groupwords(label, ii, data, q)
        print(label, len(ii))
        for i in ii:
            coverage.append([label, i, len(words[i]), len(words[i]) - words[i].count("□")])
        for j in (1, 2, 3):
            name = label + "r" + str(j)
            seq = sorted(ii, key=lambda i: key(name + "/context", i))
            opts = sorted([data[i][1] for i in ii], key=lambda x: key(name + "/verses", x))
            packet = (
                "\n".join(L + "  " + " ".join(q[v]) for L, v in zip(ascii_uppercase, opts)) + "\n\n"
            )
            packet += "\n".join(str(k) + ". " + " ".join(words[i]) for k, i in enumerate(seq, 1))
            packs[name] = packet
            for k, i in enumerate(seq, 1):
                m.append(
                    [
                        name,
                        label,
                        j,
                        k,
                        i,
                        " ".join(map(str, opts)),
                        ascii_uppercase[opts.index(data[i][1])],
                        h(packet),
                    ]
                )
    for j in (1, 2):
        a = sorted(data, key=lambda i: key("recall" + str(j), i))
        for z in range(0, len(a), 4):
            name = "free" + str(z // 4 + 1) + "r" + str(j)
            ids = a[z : z + 4]
            packet = "\n".join(str(k) + ". " + " ".join(data[i][-1]) for k, i in enumerate(ids, 1))
            packs[name] = packet
            m.extend(
                [name, "free", j, k, i, "", data[i][1], h(packet)] for k, i in enumerate(ids, 1)
            )
    write(o, "common-decks", "packet group reader item event options key packet_sha256", m)
    write(o, "common-coverage", "group event original shown", coverage)
    (d / "same.json").write_text(json.dumps(packs, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
