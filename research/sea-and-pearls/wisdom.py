"""Two possible words after al-hikma wa, with all other answers retained."""

import argparse
from collections import Counter
from hashlib import sha256
from math import comb
from pathlib import Path
import csv
import json

# Load local modules before the neighbouring project modules.
from stars import records
from exchange import emit
from compare import HERE, paragraphs


A = "البيان"
T = "التبيان"
W = "الحكمة"


def exposures():
    old = set()
    for f, field in (("stars.csv", "id"), ("sky.csv", "id"), ("pairs.csv", "work")):
        with (HERE / f).open(encoding="utf8") as inp:
            for r in csv.DictReader(inp):
                if r[field][:2] in ("BB", "BH", "AB"):
                    old.add(r[field])
    return old


def tag(w):
    return sha256(" ".join(w).encode("utf8")).hexdigest()[:20]


def candidates(volumes, collection):
    old = exposures()
    result = []
    groups = Counter()
    for x in records(volumes, collection):
        k = x.key
        p = k[:2] if k[:2] in ("BH", "BB", "AB") else "BRL"
        groups[p, "all"] += 1
        if k in old:
            groups[p, "excluded"] += 1
        if k in old and p == "BH":
            continue
        groups[p, "searched"] += 1
        for n, w in paragraphs(x):
            for i in range(2, len(w) - 1):
                if w[i] != W:
                    continue
                z = w[i + 1]
                if z == "و" and i + 2 < len(w):
                    value = w[i + 2]
                    joined = 0
                elif z.startswith("و") and len(z) >= 3:
                    value = z[1:]
                    joined = 1
                else:
                    continue
                r = dict(
                    panel=p,
                    id=k,
                    paragraph=n,
                    position=i + 1,
                    earlier=w[i - 2],
                    prior=w[i - 1],
                    joined=joined,
                    value=value,
                    forecast=T if w[i - 2] == A else A,
                    context=tag(w[max(0, i - 5) : i + 7]),
                    frame=tag([*w[i - 2 : i + 1], "و"]),
                    context_length=len(w[max(0, i - 5) : i + 7]),
                    previously=int(k in old),
                )
                for j in range(1, 7):
                    r[f"cue{j}"] = int(i >= j and w[i - j] == A)
                r["cue40"] = int(A in w[max(i - 40, 0) : i])
                result.append(r)
    return result, {
        p: {key: groups[p, key] for key in ("all", "excluded", "searched")}
        for p in ["BRL", "BB", "BH", "AB"]
    }


def unique(data, k):
    seen = set()
    rows = []
    for r in data:
        if r[k] not in seen:
            rows.append(r)
            seen.add(r[k])
    return rows


def evaluate(rows, cue="cue2"):
    hit = [r for r in rows if r[cue]]
    unmarked = [r for r in rows if not r[cue]]
    win = sum(r["value"] == T for r in hit)
    lost = sum(r["value"] == A for r in hit)
    disagree = win + lost
    common = Counter(r["value"] for r in rows)
    test = dict(
        n=len(rows),
        cue=len(hit),
        win=win,
        lost=lost,
        other=len(hit) - disagree,
        off_cue_t=sum(r["value"] == T for r in unmarked),
        off_cue_b=sum(r["value"] == A for r in unmarked),
        forecast=common[A] + win - lost,
        always=common[A],
        one_sided=sum(comb(disagree, j) for j in range(win, disagree + 1)) / 2**disagree
        if disagree
        else None,
        top=sorted(common.items(), key=lambda item: (-item[1], item[0]))[:4],
        cue_contexts=len({r["context"] for r in hit}),
        cue_frames=len({r["frame"] for r in hit}),
        cue_full_contexts=len({r["context"] for r in hit if r["context_length"] == 12}),
    )
    return test


def run(volumes, collection, dest):
    rows, counts = candidates(volumes, collection)
    dest.mkdir(exist_ok=True, parents=True)
    tests = {}
    for p in ("BH", "BB", "AB", "BRL"):
        for joined in (False, True):
            source = [
                r for r in rows if r["panel"] == p and (joined or not r["joined"])
            ]
            first = unique(source, "id")
            for r in first:
                r["selected_wide" if joined else "selected"] = 1
            code = p + ("-plus" if joined else "")
            tests[code] = dict(
                first=evaluate(first),
                single_context=evaluate(unique(first, "context")),
                single_frame=evaluate(unique(first, "frame")),
                all_positions=evaluate(source),
                offsets={n: evaluate(first, f"cue{n}") for n in (1, 2, 3, 4, 5, 6, 40)},
            )
            print(code, tests[code]["first"])
    for r in rows:
        r.setdefault("selected", 0)
        r.setdefault("selected_wide", 0)
    emit(dest, "wisdom", rows)
    (dest / "wisdom.json").write_text(
        json.dumps(dict(coverage=counts, tests=tests), ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = argparse.ArgumentParser()
    p.add_argument("volumes", type=Path)
    p.add_argument("collection", type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    run(args.volumes, args.collection, args.out)
