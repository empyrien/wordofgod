"""Show the preceding clause only. Rerun with N to release the single selected answer.
python3 -B noun_only.py BRL OUT PRIVATE [N]
"""

import re
import sys
from pathlib import Path

from connectors import parse
from heading import anthology
from invocations import tag
from thirty import canon, write


def windows(file):
    for h, ps, _ in anthology(file):
        if h == 632:
            continue
        for r, (ref, p) in enumerate(ps, 1):
            w = [x for t in p.split() if (x := re.sub(r"[^ء-غف-يپچژگٴ]", "", canon(t)))]
            for j, x in enumerate(w[:-1]):
                if x not in ("كما", "وكما") or w[j + 1] != "ان":
                    continue
                left = w[max(0, j - 16) : j]
                ss = [parse(s)[0] for s in left if parse(s) and parse(s)[0][1] in ("ي", "ه")]
                if len(ss) < 3 or len({a[1] for a in ss}) != 2:
                    continue
                if any(n.removeprefix("و") in ("ظهور", "حجت", "قلم", "برهان") for n, e in ss):
                    continue
                yield (
                    [h, r, ref, j + 1, len(ss), tag(" ".join(left))],
                    " ".join(left + [x, "ان"]),
                    " ".join(w[j + 2 : j + 18]),
                )


def main(file, out, private, n=0):
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    public = []
    review = []
    seen = set()
    for i, (row, left, right) in enumerate(windows(file), 1):
        public.append([i, *row])
        if n:
            if i == n:
                review.append([i, left, right])
        elif tuple(row[:2]) not in seen:
            review.append([i, left, ""])
            seen.add(tuple(row[:2]))
    write(out, "noun-starts", "case record paragraph anchor cue candidates digest", public)
    write(private, "noun-answer" if n else "noun-prefix", "case prefix answer", review)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]), int(sys.argv[4]) if len(sys.argv) == 5 else 0)
