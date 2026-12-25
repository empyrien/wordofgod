"""Generate masked excerpts and a separate public address sheet. Do not publish the excerpts."""
import sys
from collections import defaultdict
from pathlib import Path
import re
import hashlib
import csv
from candidates import eastern, table

BOOK = re.compile("كتاب(ال)?هيا?كل")
Q = "BH00085"


def stable(s):
    return hashlib.sha256(s.encode()).hexdigest()


def main(raw, out):
    out.mkdir()
    keep = defaultdict(list)
    terms = set()
    for line in (raw / "forms.tsv").open(encoding="utf-8"):
        if not line.startswith("BH"):
            continue
        k, p, *w = line.split()
        v = eastern("".join(w))
        if "مستغاث" in v:
            terms.add(k)
        for m in BOOK.finditer(v):
            keep[k].append((int(p), m.group()))
    full = defaultdict(dict)
    for line in (raw / "forms.tsv").open(encoding="utf-8"):
        if not line.startswith("BH"):
            continue
        k, p, *w = line.split()
        if k in keep:
            full[k][int(p)] = w
    question = " ¶ ".join(" ".join(w) for w in [full[Q][22], full[Q][25][:31]])
    assert eastern(question).endswith(eastern("الی الحق سبیلا"))
    key = []
    content = {}
    for k in sorted(keep):
        here = set(v[0] for v in keep[k])
        use = sorted(set(p+r for p in here for r in [-1, 0, 1]) & full[k].keys())
        if k == Q:
            use.remove(22)
        paragraphs = []
        for p in use:
            data = full[k][p][31:] if k == Q and p == 25 else full[k][p]
            if paragraphs and paragraphs[-1][0]+1 != p:
                paragraphs.append((p-1, "[…]"))
            paragraphs.append((p, " ".join(data)))
        body = " ¶ ".join(text for _, text in paragraphs)
        content[k] = body
        key.append([k, " ".join(str(p) for p in sorted(here)),
                    " ".join(str(p) for p in use), " ".join(sorted(set(v[1] for v in keep[k]))),
                    int(k in terms), len(body.split()), stable(body)])
    table(out, "comparison", "pin at paragraphs forms mustaghath_in_work words_with_marks sha256", key)
    decks = []
    for reader in ("amber", "pine", "lake"):
        deck = ["Question context", question]
        for j, k in enumerate(sorted(keep, key=lambda x: stable(reader + "-" + x)), 1):
            deck.extend(["\nItem %d" % j, content[k]])
            decks.append((reader, j, k))
        (out / (reader+".txt")).write_text("\n".join(deck)+"\n", encoding="utf-8")
    table(out, "order", "reader item pin", decks)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
