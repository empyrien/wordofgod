"""Retain addresses for candidate parallels without deciding syntax by suffix."""

import sys
from collections import Counter
from pathlib import Path
from sample_texts import firsts, records, paras, vocab, write

HEARTS = {"افئدة", "الافئدة", "وافئدة", "والافئدة"}
VOC = {"يا", "ويا"}
PANEL = ("BH", "BB", "AB", "example")
FIELDS = "ya fa alif stem spaced joined second imperative hearts direct relative linked"


def parallels(w):
    counts = Counter()
    found = []
    for i, word in enumerate(w):
        if word in VOC:
            counts["ya"] += 1
            if i and w[i - 1] in ("انتم", "وانتم"):
                found.append((i, "second", 1))
            if i + 1 < len(w):
                other = w[i + 1]
                if other.startswith("ف"):
                    found.append((i, "fa", 1))
                    if other.startswith("فا"):
                        counts["alif"] += 1
                    if other.startswith("فاست"):
                        found.append((i, "stem", 1))
                    if other == "ف" and i + 2 < len(w):
                        found.append((i, "spaced", 2))
        if word.startswith(("يافاست", "ويافاست")):
            found.append((i, "joined", 0))
        if word in ("فاستبشروا", "فاستبشرون"):
            found.append((i, "imperative", 0))
        if word in HEARTS:
            counts["hearts"] += 1
            if i + 1 >= len(w):
                continue
            if w[i + 1].endswith(("وا", "ون")):
                found.append((i, "direct", 1))
            if w[i + 1] in ("الذينهم", "الذين"):
                counts["relative"] += 1
                k = 2 + int(w[i + 1] == "الذين" and w[i + 2 : i + 3] == ["هم"])
                if i + k < len(w) and w[i + k].endswith(("وا", "ون")):
                    found.append((i, "linked", k))
    counts.update(row[1] for row in found)
    return counts, found


def run(raw, out):
    forms, _ = vocab(raw)
    sites = []
    totals = Counter()
    for author in PANEL[:3]:
        keep = firsts(raw, author)
        for pin, _, _, ends, seq in records(raw, (author,)):
            if pin not in keep:
                continue
            source = "example" if pin == "BH00084" else author
            for j, start, par in paras(ends, seq):
                counts, found = parallels([forms[k] for k in par])
                for key, n in counts.items():
                    totals[source, key] += n
                for index, task, gap in found:
                    sites.append([source, pin, j, start + index + 1, task, gap])
    write(
        out,
        "grammar-counts",
        "source " + FIELDS,
        [[a, *[totals[a, k] for k in FIELDS.split()]] for a in PANEL],
    )
    write(out, "grammar-sites", "source pin paragraph first kind gap", sites)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
