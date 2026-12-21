"""Preserve Arabic spelling for display while keeping the original token coordinates."""

from unicodedata import category, name, normalize
from collections import Counter, defaultdict
from pathlib import Path
import sys
from collect import FAMILY, c


def forms(text):
    # Only use the project's normalization to define position, never to display letters.
    out = []
    buf = []
    for ch in normalize("NFKC", text):
        if category(ch).startswith("M") or ch in "ـ\u200c\u200d":
            if buf:
                buf.append(ch)
        elif ch.isalpha() and "ARABIC" in name(ch, ""):
            buf.append(ch)
        elif buf:
            out.append("".join(buf))
            buf = []
    if buf:
        out.append("".join(buf))
    assert [c.inv.normalize(w) for w in out] == c.inv.normalize(text).split()
    return out


def simple(s):
    return "".join(
        ch for ch in s if ch not in "ـ\u200c\u200d" and not category(ch).startswith("M")
    )


def qwords(base):
    for k, _, raw in c.inv.records(base):
        if FAMILY[k] != k:
            continue
        for p, para in enumerate(c.inv.paragraphs(raw), 1):
            v = c.inv.normalize(para).split()
            if "قرانا" not in v:
                continue
            w = forms(para)
            for i, token in enumerate(v):
                if token == "قرانا":
                    yield dict(
                        pin=k,
                        p=p,
                        i=i + 1,
                        original=w[i],
                        letters=simple(w[i]),
                        after=len(v) - i - 1,
                    )


if __name__ == "__main__":
    arr = list(qwords(Path(sys.argv[1])))
    c.write(Path(sys.argv[2]), arr)
    by = defaultdict(set)
    counts = Counter()
    for r in arr:
        k = r["pin"][:2], r["letters"]
        if r["i"] >= 8:
            by[k].add(r["pin"])
            counts[k] += 1
    print(len(arr), [(k, counts[k], len(d)) for k, d in sorted(by.items())])
