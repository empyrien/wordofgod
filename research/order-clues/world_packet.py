"""Create local masked sets to check a short Persian partial reading."""

from itertools import permutations
from pathlib import Path
import sys, json
from collections import Counter
from hashlib import sha256
from distance_cases import cases, digest
from distance_joins import docs
from distance_model import HERE
from read_screen import load
from stride_controls import key
from number_lookup import write

PIN = "BB00551"
STEP = 7
INDEX = 3359 + 30 * STEP
WIDTH = 8
BASE = list(range(WIDTH))
FLANK = 7


def subject(cache):
    w = next(w for k, w in docs(cache) if k == PIN)
    idx = [INDEX + j * STEP for j in range(-FLANK, WIDTH + FLANK)]
    target = [w[j - 1] for j in idx]
    record = next(
        r for r in load(HERE / "distance-ratings.json")["rows"] if r["uid"] == "CE32E73F"
    )
    assert record["positions"][23:45] == idx
    assert record["overlap"] == [31, 38]
    assert digest(w[j - 1] for j in record["positions"]) == record["digest"]
    return w, idx, target


def swap(i):
    o = BASE[:]
    o[i], o[i + 1] = o[i + 1], o[i]
    return o


def other(t):
    hidden = set(permutations(t)) - {tuple(t)}
    for v in sorted(hidden, key=lambda x: key("world-probe", " ".join(x)))[:8]:
        order = []
        used = set()
        for q in v:
            i = next(i for i, y in enumerate(t) if y == q and i not in used)
            order.append(i)
            used.add(i)
        yield order


def sets(cache):
    w, idx, t = subject(cache)
    controls = []
    for m, _, u in cases(cache, HERE / "distance-prose.tsv"):
        if (m["length"], m["change"], m["language"]) != (45, "intact", "fa"):
            continue
        j = m["source"][1] if m["source"] else 1
        controls.append(
            (
                m["id"],
                m["source"][0] if m["source"] else m["id"],
                list(range(j + 11, j + 33)),
                list(u[11:33]),
            )
        )
    assert len(controls) == 24
    groups = []
    for prefix in ("distance-BH", "distance-P"):
        group = sorted(
            [q[0] for q in controls if q[0].startswith(prefix)],
            key=lambda item: key("world-balance", item),
        )
        assert len(group) == 12
        groups.extend(group[:6])
    for panel in "ab":
        otherorders = (
            [BASE[::-1]] + [swap(k) for k in range(7)] if panel == "a" else list(other(t[7:15]))
        )
        for width in (8, 22):
            rows = []

            def add(label, kind, pin, positions, words, order):
                assert len(positions) == len(words) == 22
                if order is None:
                    order = BASE
                perm = list(range(7)) + [j + 7 for j in order] + list(range(15, 22))
                if width == 8:
                    perm = perm[7:15]
                u = [words[i] for i in perm]
                uid = key("world-mask", label, panel, width)[:8].upper()
                rows.append(
                    dict(
                        uid=uid,
                        case=label,
                        kind=kind,
                        pin=pin,
                        positions=[positions[i] for i in perm],
                        digest=digest(u),
                        text=" ".join(u),
                    )
                )

            add("focal", "focal", PIN, idx, t, None)
            for h in (-3, -2, -1, 1, 2, 3):
                pos = [j + h for j in idx]
                add("side" + str(h), "side", PIN, pos, [w[i - 1] for i in pos], None)
            for i, order in enumerate(otherorders):
                kind = "sample" if panel == "b" else "swap" if i else "reverse"
                add("order" + str(i), kind, PIN, idx, t, order)
            for label, pin, positions, words in controls:
                intact = (label in groups) == (panel == "a")
                add(
                    label,
                    "ordinary" if intact else "switched",
                    pin,
                    positions,
                    words,
                    None if intact else swap(3),
                )
            rows.sort(key=lambda x: key("world-sheet", x["uid"]))
            assert len(rows) == len({r["uid"] for r in rows}) == 39
            yield panel + str(width), rows


def prepare(cache, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    sheets = {}
    keys = {}
    for page, entries in sets(cache):
        text = "".join(q["uid"] + "\t" + q["text"] + "\n" for q in entries).encode()
        (folder / (page + ".tsv")).write_bytes(text)
        keys[page] = [{k: v for k, v in r.items() if k != "text"} for r in entries]
        sheets[page] = dict(
            n=len(entries),
            distinct=len({q["digest"] for q in entries}),
            kinds=Counter(q["kind"] for q in entries),
            sha256=sha256(text).hexdigest(),
        )
    (folder / "key.json").write_text(
        json.dumps(keys, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    return dict(
        note="Each sheet repeats the focal reading and six neighboring phases. The 24 ordinary comparisons are alternated over panels. The other eight are swaps or a reversal on A, and a fixed sample of permutations on B. Several items share most words, a potential cue.",
        sheets=sheets,
    )


if __name__ == "__main__":
    write(prepare(*sys.argv[1:3]), sys.argv[3])
