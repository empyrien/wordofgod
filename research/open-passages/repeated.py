"""Read through four repeated words at three fixed distances.
python3 -B repeated.py RAW OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

from strips import PIN, panels, records, source_map, tag, write

ORDER = [(a, l) for l in ("ar", "fa", "-") for a in ("BH", "BB")]
# Within the first four slots give both language panels of BH before BB.
ORDER[:4] = [("BH", "ar"), ("BH", "fa"), ("BB", "ar"), ("BB", "fa")]


def points(w, d):
    return {
        i
        for i in range(1, len(w) - d - 1)
        if w[i] == w[i + d] and w[i - 1] != w[i + d - 1] and w[i + 1] != w[i + d + 1]
    }


def switches(first, accepted, d):
    jumps = [first]
    for k in range(3):
        here = jumps[-1] + d
        j = next((v for v in range(here + 3, here + 10) if v in accepted), None)
        if j is None:
            break
        jumps.append(j)
    return jumps


def assemble(jumps, d):
    idx = list(range(jumps[0] - 4, jumps[0] + 1))
    for i, j in pairwise(jumps):
        idx += list(range(i + d + 1, j + 1))
    start = jumps[-1] + d + 1
    idx += list(range(start, start + 8))
    cut = idx.index(jumps[2]) + 3
    assert idx[cut - 1] == jumps[2] + d + 2
    assert [i for i, j in pairwise(idx) if j > i + 1] == jumps
    return idx, cut


def cases(raw):
    counted = defaultdict(Counter)
    members = defaultdict(set)
    options = defaultdict(list)
    for pin, f, lang, b, w in records(raw, ("BB", "BH")):
        g = (pin[:2], lang)
        for d in (18, 19, 20):
            xs = points(w, d)
            c = counted[d, g]
            c["works"] += 1
            for i in sorted(xs):
                if i < 4:
                    continue
                v = switches(i, xs, d)
                for k in range(1, len(v) + 1):
                    c[k] += 1
                if len(v) != 4 or v[-1] + d + 8 >= len(w):
                    continue
                c["kept"] += 1
                members[d, g].add(f)
                options[d, g].append((tag(f"cross19/{pin}/{i + 1}"), f, pin, v))
    rows = []
    choices = {}
    for d in (18, 19, 20):
        used = set()
        for g in ORDER:
            c = counted[d, g]
            rows.append(
                [d, *g, c["works"], *[c[k] for k in range(1, 5)], c["kept"], len(members[d, g])]
            )
            options[d, g].sort(reverse=True)
        for _ in range(6):
            before = len(used)
            for g in ORDER:
                q = options[d, g]
                while q and q[-1][1] in used:
                    q.pop()
                if q:
                    tie, f, pin, v = q.pop()
                    used.add(f)
                    choices[d, len(used)] = (pin, v, f, g[1], tie)
                if len(used) == 6:
                    break
            if len(used) in (6, before):
                break
    return rows, choices


def main(raw, data, priv):
    for name, digest in PIN.items():
        assert sha256((raw / name).read_bytes()).hexdigest() == digest
    assert switches(4, {4, 25, 26, 27, 48, 73}, 19) == [4, 26, 48, 73]
    assert points((1, 2, 3, 4, 2, 5), 3) == {1}
    assert points((4, 2, 3, 4, 2, 5), 3) == set()
    assert points((1, 2, 3, 4, 2, 3), 3) == set()
    data.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    rows, choices = cases(raw)
    write(
        data,
        "repeat-counts",
        "distance author language works one two three four complete families",
        rows,
    )
    src = source_map(raw, {q[0] for q in choices.values()})
    loc = []
    early = []
    longer = []
    for (d, k), (p, jumps, f, l, tie) in sorted(choices.items()):
        ix, cut = assemble(jumps, d)
        _, w, display = src[p]
        assert all(w[i] == w[i + d] for i in jumps)
        loc.append([d, k, p, f, l, " ".join(str(i + 1) for i in jumps), cut, len(ix), tie])
        group = f"repeat-{k}"
        for length, pack in ((cut, early), (len(ix), longer)):

            def add(condition, places):
                pack.append((group, condition, p, places, [display[j] for j in places]))

            add(str(d), ix[:length])
            if d == 19:
                add("prose", list(range(ix[0], ix[0] + length)))
                if length == cut:
                    add("words", sorted(ix[:cut], key=lambda j: tag(f"mix/{p}/{j}")))
    write(data, "repeat-places", "distance rank work family language jumps first total tie", loc)
    panels(early, "bridge", 5, priv, data)
    panels(longer, "full", 4, priv, data)
    print(len(choices), len(early), len(longer))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
