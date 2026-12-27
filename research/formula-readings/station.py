"""Every place in BB, BH or AB where the quoted fragment خير عند ربك occurs.
python3 -B research/formula-readings/station.py RAW OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

from numeral_advice import alphabet, records, write

# Search after removing spaces, then return whole-word positions and mark any interior match.
LAND = "خيرعندربك"
PRE = r"و?البا?قيا?تالصا?لحا?ت$"
POST = r"(?P<term>مقا?ما?|ثوا?با?)(?P<end>وخير(?:املا?|مردا?))?"
ORD = {"BH00369", "BH01219", "BH01790", "BH02286"}


def run(root, out, private):
    _, words = alphabet(root)
    trans = str.maketrans("ىةأإآٱئؤ", "يهاااايو")
    v = [w.translate(trans) for w in words]
    found = []
    see = []
    cu = []
    for p, f, l, stop, ids in records(root, ("BB", "BH", "AB")):
        w = [v[i] for i in ids]
        s = "".join(w)
        if LAND not in s:
            continue
        split = list(accumulate(map(len, w)))
        for m in re.finditer(LAND, s):
            pre = re.search(PRE, s[max(0, m.start() - 34) : m.start()])
            a = m.start() - (len(pre[0]) if pre else 0)
            post = re.match(POST, s[m.end() : m.end() + 18])
            b = m.end() + (len(post[0]) if post else 0)
            left = bisect_right(split, a)
            right = bisect_right(split, b - 1)
            par = bisect_right(stop, left) + 1
            rl = post["term"] if post else ""
            end = post["end"] if post and post["end"] else ""
            # Use formal labels in the public record. Show the actual words in local audit files.
            stem = "station" if rl.startswith("م") else "reward" if rl else "other"
            tri = "18" if "امل" in end else "19" if "مرد" in end else "open"
            nxt = next(
                (j + 1 for j in range(right + 1, min(right + 151, len(w))) if "مقام" in w[j]), 0
            )
            prev = w[max(0, left - 150) : left]
            after = w[right + 1 : right + 151]
            hidden = [
                "[....]" if re.search(r"مقا?م|ثوا?ب", x) else x
                for x in prev + ["[quotation]"] + after
            ]
            item = [
                p,
                f,
                l,
                par,
                left + 1,
                right + 1,
                int(bool(pre)),
                stem,
                tri,
                "known" if p in ORD else "other",
                int(a == 0 or a in split),
                int(b in split),
                nxt,
                sha256(" ".join(hidden).encode()).hexdigest(),
            ]
            found.append(item)
            see.append(
                [
                    p,
                    par,
                    left + 1,
                    " ".join(prev[-9:]),
                    " ".join(w[left : right + 1]),
                    " ".join(after[:16]),
                ]
            )
            cu.append([len(cu) + 1, p, left + 1, " ".join(hidden)])
    hist = Counter(
        (p[:2], t, initial, stem, tri) for p, f, l, j, a, b, initial, stem, tri, t, *_ in found
    )
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    write(
        out,
        "station-places",
        "work family lang para first last full form ending scope aligned_first aligned_last next_station masked_sha256",
        found,
    )
    write(
        out,
        "station-counts",
        "panel scope full form ending hits",
        [[*k, n] for k, n in sorted(hist.items())],
    )
    write(private, "station-check", "work para word context text after", see)
    write(private, "station-reader", "id work start text", cu)
    print("Occurrences:", len(found), "records", len(set(q[0] for q in found)), hist)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
