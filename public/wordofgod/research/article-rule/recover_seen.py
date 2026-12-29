"""Rebuild seen-places.csv, the list of places that earlier studies had cited when each search was run.

Usage: python3 recover_seen.py BEFORE AFTER
BEFORE is an export of commit 64eb8db, the state of the repository during the runs of 12 to 16 December 2026.
AFTER is an export of commit 504107f, which added the studies of those days.
The first version of run.py read this list from whatever files were in the repository at that moment and did
not save it. The addendum in protocol.md tells how the list was recovered and checked.
"""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = re.compile(r"id=(B[BH]\d{5})(?:&|&amp;)paragraph=(\d+)")

# The studies of those days, in the order in which they were made.
BEFORE_ARTICLE_RULE = """quotation-copies letter-openings recipient-names day-register missing-days two-oceans
letter-meanings name-code number-riddles letter-recipes letter-rank place-letters asked-sentences bab-answers
hidden-claims letter-instructions counted-words bab-quoted joseph-name two-men lost-words acrostics
verse-acrostics line-acrostics name-acrostics year-words""".split()
BEFORE_DOUBLED_LETTERS = """short-quotes marked-quotes letter-objects names-photographs number-objects
restored-runs disputed-runs loose-paraphrase""".split()


def links(folder):
    out = set()
    for path in folder.rglob("*"):
        if path.suffix in (".md", ".csv"):
            out |= {(p, int(k)) for p, k in LINK.findall(path.read_text(encoding="utf-8", errors="ignore"))}
    return out


def main(before, after):
    for name in BEFORE_ARTICLE_RULE + BEFORE_DOUBLED_LETTERS + ["article-rule"]:
        if not (after / "research" / name).is_dir():
            sys.exit(f"no folder research/{name} in {after}")
    stages = [("article-rule", links(before / "research").union(*(links(after / "research" / n) for n in BEFORE_ARTICLE_RULE))),
              ("doubled-letters", set().union(*(links(after / "research" / n) for n in BEFORE_DOUBLED_LETTERS))),
              ("doubled-letters stage 2", links(after / "research" / "article-rule"))]
    rows, have = [], set()
    for name, places in stages:
        rows += [(p, k, name) for p, k in places - have]
        have |= places
        print(name, len(have), "places")
    with open(HERE / "seen-places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pin", "paragraph", "seen_from"])
        w.writerows(sorted(rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
