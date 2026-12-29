"""Locate verse overlaps. The verse is a landmark only, never a target to reproduce."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import lang, paras, tag, vocab, write
from inventory import normalize
from motion import V
from scales import corpus

QHASH = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
BAN = set("به از اگر اگرچه هر هرچند گفت فرمود فرمايد ميفرمايد گويند ميگويند گفته فرمودند".split())


def index(path):
    s = path.read_text()
    assert tag(s) == QHASH
    q = {
        (row["id"], p["id"]): tuple(normalize(p["text"]).split())
        for row in json.loads(s)
        for p in row["verses"]
    }
    assert len(q) == 6236
    anchors = {}
    for ref, seq in q.items():
        for i in range(len(seq) - 3):
            key = seq[i : i + 4]
            if sum(map(len, key)) >= 13:
                anchors[key] = (ref, i) if key not in anchors else None
    return q, {a: x for a, x in anchors.items() if x}


def locate(seq, q, anchors):
    spans = set()
    for i in range(len(seq) - 3):
        t = anchors.get(tuple(seq[i : i + 4]))
        if t is None:
            continue
        ref, k = t
        verse = q[ref]
        a = i
        b = i + 4
        while a > 0 and k + a - i > 0 and seq[a - 1] == verse[k + a - i - 1]:
            a -= 1
        while b < len(seq) and k + b - i < len(verse) and seq[b] == verse[k + b - i]:
            b += 1
        spans.add((a, -b, ref, k + a - i))
    for a, n, r, i in sorted(spans):
        yield a, -n, r, i


def strict(before, after):
    if any(t in V for t in before) or after[0] in ("و", "كه", "يعني"):
        return 0
    j = next((k for k, v in enumerate(after, 1) if v in V), 0)
    if j < 2 or any(t in BAN for t in before + after[:j]):
        return 0
    return j


def make(raw, out, path):
    forms, _ = vocab(raw)
    q, anchors = index(path)
    windows = defaultdict(list)
    details = []
    audit = Counter()
    for p, b, w in corpus(raw):
        for j, x, ls in paras(b, w):
            if len(ls) < 4:
                continue
            seq = [forms[t] for t in ls]
            used = set()
            for i, k, ref, y in locate(seq, q, anchors):
                audit[p[:2], "overlaps"] += 1
                if i < 4 or k + 4 > len(seq):
                    continue
                audit[p[:2], "room"] += 1
                language = lang(seq[:i] + seq[k:])
                if language not in ["fa", "ar"]:
                    continue
                right = strict(seq[i - 4 : i], seq[k : k + 4]) if language == "fa" else 0
                for arm, r in [("fixed" + language, 4), ("strictfa", right)]:
                    if r == 0 or arm in used:
                        continue
                    used.add(arm)
                    item = (j, x + i + 1, x + k, ref[0], ref[1], y + 1, r)
                    details.append([p, arm, *item])
                    windows[p, arm].append(item)
    write(out, "q-sites", "work arm paragraph start end sura verse word right", details)
    counts = []
    eligible = defaultdict(list)
    temp = {}
    for (p, arm), ls in sorted(windows.items()):
        sizes = []
        if len(ls) >= 12:
            rows = {}
            for key in ["main", "reverse", "internal"]:
                z = []
                for i, (_, a, b, _, _, _, r) in enumerate(ls[:12]):
                    left = list(range(a - 4, a))
                    right = list(range(b + 1, b + r + 1))
                    if key == "internal":
                        if i % 2 == 0:
                            z += left + right
                    elif (i % 2 == 0) == (key == "main"):
                        z += left
                    else:
                        z += right
                    if i == 5:
                        cut = len(z)
                assert z == sorted(set(z))
                rows[key] = (p, z, cut)
            _, v, first = rows["main"]
            sizes = [first, len(v) - first]
            if min(sizes) >= 18:
                eligible[arm, p[:2]].append((tag(f"{arm}/{p}"), p))
                temp[arm, p] = rows
        counts.append([arm, p, len(ls), *(sizes or ["", ""]), int((arm, p) in temp)])
    chosen = {}
    report = []
    for arm in ("strictfa", "fixedfa", "fixedar"):
        for au in ("BB", "BH"):
            choices = eligible[arm, au]
            picked = sorted(choices)[:2]
            report.append(
                [
                    arm,
                    au,
                    sum(n for a, p, n, *_ in counts if p[:2] == au and a == arm),
                    sum(a == arm and p[:2] == au for a, p, *_ in counts),
                    max((n for a, p, n, *_ in counts if a == arm and p[:2] == au), default=0),
                    len(choices),
                    " ".join(p for _, p in picked),
                ]
            )
            for _, p in picked:
                chosen[arm + "-" + p] = temp[arm, p]
    write(out, "q-counts", "arm work opportunities first last eligible", counts)
    write(out, "q-screen", "arm author opportunities works maximum eligible sample", report)
    write(out, "q-overlaps", "author stage total", [[*k, n] for k, n in sorted(audit.items())])
    print("Matching passages", report)
    return chosen


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
