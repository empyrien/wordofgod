"""Locate the alternative 121 readings. Display the contexts locally, without exporting them."""

import sys
from pathlib import Path

from corpus import normalize, paragraphs, records


def examine(folder):
    for k, a, raw in records(folder):
        for n, par in enumerate(paragraphs(raw), 1):
            w = normalize(par).split()
            for i, (u, v) in enumerate(zip(w, w[1:])):
                if u == "يا" and v in ("سمي", "كيف", "يصبح"):
                    print(k, n, i + 1, a["Title"][:123], a.get("Recipient", "")[:95])
                    print(" ".join(w[max(i - 6, 0) : i + 17]))
                    if v == "سمي":
                        print(a.get("First line (original)", "")[:70], a["Manuscripts"][:70])
                        for j, p in enumerate(paragraphs(raw), 1):
                            if "يا علي " in normalize(p):
                                print("Also يا علي at paragraph", j)


if __name__ == "__main__":
    examine(Path(sys.argv[1]))
