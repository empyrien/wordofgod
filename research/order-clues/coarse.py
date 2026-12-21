"""How often do the two combined groups 190 | 361 recur? See remaining-witness-plan.
Never substitute an editorial expansion for a diplomatic reading silently.
"""

import re, sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import accumulate
from stage import records, paragraphs, normalize
from circle_text import conjunctions
from remaining import Q, B, blocks, READINGS
from end361 import collected, hexid, qrows
from positions import val
from kawthar import load
from number_lookup import write

HON = "عليه بهاء الله".split()
assert [val(s) for s in HON] == [115, 9, 66]
assert [val(s) for s in B] == [114, 76, 50, 311]
assert [sum(map(len, Q[:3])), sum(map(len, Q[3:]))] == [8, 19]


def blank():
    return dict(
        starts=0,
        within=Counter(),
        cross=Counter(),
        matched_lengths=Counter(),
        flags=Counter(),
        pairs=Counter(),
        different=set(),
        examples=[],
        shortlist=[],
        first=Counter(),
        last=Counter(),
        exact_lengths=0,
        lead_190=Counter(),
        lengths_only=Counter(),
        near_lengths=Counter(),
    )


def score(d, k, w, ends, at):
    n = len(w)
    x = list(map(val, w))
    letters = [0] + list(accumulate(map(len, w)))
    key = d["lengths_only"]
    for i in range(n):
        if x[i] <= 0:
            continue
        d["starts"] += 1
        short = letters[i] + 8
        long = short + 19
        L = None
        for b in range(i, n):
            if x[b] <= 0 or letters[b + 1] > long:
                break
            if letters[b + 1] == short:
                L = b + 1
            if letters[b + 1] == long:
                key["27"] += 1
                if L is not None:
                    key["8/19"] += 1
                    if sum(x[i:L]) == 190:
                        key["190"] += 1
                    if sum(x[L : b + 1]) == 361:
                        key["361"] += 1
        if x[i] > 195:
            continue
        options = {}
        a = 0
        for mid in range(i + 1, n):
            v = x[mid - 1]
            if v <= 0:
                break
            a += v
            if a > 195:
                break
            if a < 185:
                continue
            if a == 190:
                d["lead_190"]["all"] += 1
                if w[i:mid] == HON:
                    d["lead_190"]["blessing"] += 1
            z = 0
            for b in range(mid + 1, n + 1):
                v = x[b - 1]
                if v <= 0:
                    break
                z += v
                if z > 366:
                    break
                if z < 356:
                    continue
                err = (a - 190, z - 361)
                dist = max(map(abs, err))
                length = letters[mid] - letters[i] == 8 and letters[b] - letters[mid] == 19
                if length:
                    d["near_lengths"][dist] += 1
                item = (dist, sum(map(abs, err)), mid, err, length)
                if b not in options or options[b] > item:
                    options[b] = item
        for b, (dist, _, mid, err, length) in options.items():
            start, stop = at(i), at(b - 1)
            local = start[0] == stop[0]
            d["within" if local else "cross"][dist] += 1
            if length:
                d["matched_lengths"][dist] += 1
            if dist and not length:
                continue
            left = letters[mid] - letters[i]
            right = letters[b] - letters[mid]
            both = hexid(w[i:b])
            pos = [k, start, stop, mid - i, b - mid, left, right, both]
            if length:
                d["shortlist"].append(pos + [err])
            if dist:
                continue
            d["different"].add(both)
            d["pairs"][f"{left}/{right}"] += 1
            l = 114 in accumulate(x[i:mid])
            r = 50 in accumulate(x[mid:b])
            flags = []
            if local:
                flags.append("within")
            if length:
                flags.append("8/19")
                d["exact_lengths"] += 1
            if l:
                flags.append("114/76")
            if r:
                flags.append("50/311")
            if l and r:
                flags.append("four")
            if w[i:mid] == HON:
                flags.append("blessing")
            if w[i:b] == Q:
                flags.append("quote")
            if "".join(w[i:b]) == "".join(B):
                flags.append("remaining")
            if b == n:
                flags.append("ending")
            if b in ends:
                flags.append("unit_end")
            d["flags"].update(flags)
            d["first"][hexid(w[i:mid])] += 1
            d["last"][hexid(w[mid:b])] += 1
            d["examples"].append(pos + [flags])


def finish(d):
    d["different"] = len(d["different"])
    for f in ("first", "last"):
        d[f] = dict(distinct=len(d[f]), common=d[f].most_common(8))
    assert len(d["examples"]) == d["within"][0] + d["cross"][0]
    assert d["exact_lengths"] == d["matched_lengths"][0]
    return d


def inventory_wording(folder):
    out = {}
    for k, m, r in records(Path(folder), "BH"):
        if k not in ("BH01747", "BH00484"):
            continue
        raw = paragraphs(r)[12]
        # Preserve numerals and editorial boundary for the specific word only.
        mark = re.findall(r"([٠-٩۰-۹]+)\s+([٠-٩۰-۹]+)\s*(\[[^\]]+\])", raw)
        out[k] = {"marks": [[int(a), int(b), normalize(c)] for a, b, c in mark]}
        for label, line in [("expanded", raw), ("unexpanded", re.sub(r"\[[^\]]+\]", "", raw))]:
            # A digit is *not* an Arabic letter. A gap is a wall, never a join.
            if label == "unexpanded":
                line = re.sub(r"[٠-٩۰-۹]+", " x ", line)
                words = []
                for ix, part in enumerate(line.split(" x ")):
                    if ix:
                        words.append("#")
                    words.extend(conjunctions(normalize(part)).split())
            else:
                words = conjunctions(normalize(line)).split()
            spans = []
            for j, t in enumerate(words):
                if t == "عليه" and "الابهي" in words[j : j + 5]:
                    take = words[j : j + 7]
                    spans.append(
                        [j + 1, [val(a) for a in take], list(map(len, take)), hexid(take)]
                    )
            out[k][label] = spans
    return out


def run(main, uth, full, cache, more, it, folder):
    out = {
        "notes": "Each within or cross bin counts spans once at their smallest maximum absolute error. matched_lengths uses that chosen split. near_lengths counts all 8/19 splits, even if a different split has smaller error. Each example gives the work, first and last [unit, word], widths, lengths, SHA-256 prefix, flags or signed differences. The first-group count requires at least one word to follow. The two special BH examples show token weights and lengths with -1 for a numerical gap.",
        "readings": inventory_wording(folder),
    }
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, _ = load(f, p, kind)
        d = blank()
        for k, w, e, at in collected(qrows(q)):
            score(d, k, w, e, at)
        out[kind] = finish(d)
    for rule in READINGS:
        by = defaultdict(blank)
        for k, w, ends, at in collected(blocks((cache, more, it), rule)):
            score(by[k[:2]], k, w, ends, at)
        out[rule] = {k: finish(v) for k, v in by.items()}
        print(
            rule,
            [
                (k, len(v["examples"]), v["exact_lengths"], v["flags"]["four"])
                for k, v in by.items()
            ],
        )
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:8]), sys.argv[8])
