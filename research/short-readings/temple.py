"""Fixed and verb units in the twelve Temple paragraphs. Uses saved independent tags."""

import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))
from across import tag, write
from addresses import PIN, bodies, packets
from exchange import read


def agreed(data, out):
    replies = {r["review"]: r for r in read(out, "morph-sessions")}
    tags = {(r["id"], int(r["panel"])): r for r in read(out, "morph-tags")}
    assert len(tags) == 24 and len(replies) == 8
    spans = {}
    for panel, k, ids, body in packets(data):
        for p in ids:
            row = tags[p, panel]
            assert str(k) == row["packet"]
            receipt = replies[row["session"]]
            assert (
                receipt["prompt"] == tag(body + "\n")
                and receipt["stop"] == "end_turn"
                and receipt["error"] == "0"
            )
            assert tag(p + " " + (row["verbs"] or "-")) == row["digest"]
            vals = list(map(int, row["verbs"].split()))
            assert vals == sorted(set(vals)) and all(1 <= i <= len(data[p][2]) for i in vals)
            spans[p, panel] = set(vals)
    return {p: spans[p, 1] & spans[p, 2] for p in data}


def make(raw, out):
    data = bodies(raw)
    verbs = agreed(data, out)
    windows = {}
    counts = []
    saved = []
    for p, (kind, x, t) in data.items():
        words = sorted(verbs[p])
        valid = []
        for i, j in pairwise(words):
            ok = 3 <= j - i <= 7
            if ok:
                valid.append(list(range(x + i - 1, x + j - 1)))
            saved.append([p, x + i - 1, x + j - 2, j - i, int(ok), len(valid) if ok else ""])
        windows[p] = valid
        counts.append([p, kind, len(t), len(words), len(valid), len(t) // 4])
    write(out, "verb-pairs", "paragraph start end words ok accepted", saved)
    write(out, "room", "paragraph group body verbs spans blocks", counts)
    sizes = []
    rows = {}
    units = []

    def say(arm, kind, par, ix, ls, j):
        units.append(
            [arm, kind, par, ix, j, ls[0], ls[-1], int(ls[0] - data[par][1] + 1 in verbs[par])]
        )

    # Strict ten-step request on all available addresses, advancing only on success.
    selected = []
    for p in data:
        i = len(selected)
        if i == 10:
            break
        if i < len(windows[p]):
            span = windows[p][i]
            say("all", "main", p, i + 1, span, i + 1)
            selected.append(span)
    n = sum(map(len, selected[:5]))
    sizes.append(["all", 10, len(selected), n, int(len(selected) == 10 and 18 <= n <= 25), ""])
    if len(selected) == 10 and 18 <= n <= 25:
        raise ValueError("Unexpected complete ten-unit case. Retain and report separately.")
    for group in ("member", "temple"):
        ps = [p for p in data if data[p][0] == group]
        for kind, need in [("verb", 6), ("block", 6), ("block", 4)]:
            if kind == "block" and need == 4 and "block-" + group + "-6" in rows:
                continue
            arm = f"{kind}-{group}-{need}"
            selected = ps[:need]
            width = 2 if kind == "verb" else need
            matrix = defaultdict(list)
            missing = []
            for p in selected:
                _, a, t = data[p]
                if kind == "verb":
                    matrix[p] = windows[p][:2]
                else:
                    matrix[p] = [
                        list(range(a + 4 * i, a + 4 * i + 4))
                        for i in range(min(len(t) // 4, width))
                    ]
                if len(matrix[p]) < width:
                    missing.append(p)
            if missing:
                sizes.append([arm, need, need - len(missing), "", 0, " ".join(missing)])
                continue
            rows[arm] = {}
            for r in range(width):
                key = "main" if r == 0 else "rotate" + str(r)
                seq = []
                for i, p in enumerate(selected):
                    j = (i + r) % width
                    values = matrix[p][j]
                    say(arm, key, p, j + 1, values, i + 1)
                    seq.extend(values)
                    if i + 1 == (3 if kind == "verb" or need == 4 else 4):
                        cut = len(seq)
                rows[arm][key] = (PIN, seq, cut)
            sizes.append([arm, need, need, rows[arm]["main"][2], 1, ""])
    write(out, "temple-counts", "group needed usable opening complete absent", sizes)
    write(out, "temple-units", "group arm paragraph within sequence start stop verb_first", units)
    print("Temple", sizes)
    return rows


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
