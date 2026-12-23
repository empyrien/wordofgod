"""Post-score checks of printed parallels, word order and near matches.

Use after freezing the reading sheets. This module never selects or changes
a path. The only source it opens is the original search's discovery panel.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
from itertools import groupby
from pathlib import Path

from verify import Audit, shape, lexical


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def table(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(rows)


def windows(seq):
    return zip(seq, seq[1:], seq[2:], seq[3:])


def bits(length, indexes):
    return [int(i in indexes) for i in range(length)]


def longest(xs, value):
    return max((sum(1 for _ in g) for k, g in groupby(xs) if k == value), default=0)


def location(audit, p, index):
    q = audit.place(p, index)
    return (q["pin"], q["paragraph"], q["word"])


def record(audit, p):
    r = audit.rows[p][2]
    return audit.records[r][1]


def copies(audit, run, kept):
    """Find maximal diagonal matches by intersecting four-word shape lists."""
    patterns = defaultdict(list)
    codes = [shape(name) for name in audit.names]
    for j, entry in enumerate(kept, 1):
        shapes = [codes[w] for w in entry["run"]["words"]]
        for i, gram in enumerate(windows(shapes)):
            patterns[gram].append((j, i))
    actual = Counter()
    for p, (first, end, *_) in enumerate(audit.rows):
        seen = defaultdict(list)
        shapes = [codes[w] for w in audit.words[first:end]]
        for offset, gram in enumerate(windows(shapes)):
            for number, i in patterns.get(gram, ()):
                seen[number, offset - i].append(i)
        for (number, shift), hits in seen.items():
            for _, group in groupby(enumerate(hits), key=lambda x: x[1] - x[0]):
                indices = [a for _, a in group]
                i, size = indices[0], len(indices) + 3
                at = first + i + shift
                text = " ".join(audit.names[w] for w in audit.words[at:at + size])
                actual[(number, i + 1, *location(audit, p, at), size, text)] += 1
    records = read(run / "real/copies.json")
    expected = Counter((x["passage"], x["first_word_of_passage"], x["pin"], x["paragraph"],
                        x["word"], x["words"], x["typed"]) for x in records)
    assert actual == expected, (len(actual - expected), len(expected - actual))
    whole = []
    for number, x in enumerate(kept, 1):
        size = len(x["run"]["words"])
        found = [r for r in records if r["passage"] == number and r["words"] == size]
        assert found
        for r in found:
            whole.append((number, r["pin"], r["paragraph"], r["word"], size,
                          int(r["typed"] == x["text"]["typed"]),
                          int(r["typed"] == x["text"]["second"])))
    return len(records), whole


def from_hit(audit, item):
    p, r = item["paragraph"], item["run"]
    i = audit.rows[p][0] + r["start"]
    return dict(paragraph=p, first=i, words=r["words"], changed=r["changed"])


def near(audit, probes):
    """Exact sequences or one substituted, deleted or inserted normalized token.

    Each query has at least eight words. At most one edit leaves one of its
    two halves intact. A four-word anchor at the start of that half must
    occur at its original offset or one token to either side. Test all those
    starts and all three possible lengths in this same paragraph.
    """
    starts = defaultdict(list)
    trials = {}
    for label, q in probes:
        p, i, target = q["paragraph"], q["first"], q["words"]
        assert len(target) >= 8
        for side, sentence in (("alternate", target), ("source", list(audit.words[i:i + len(target)]))):
            tag = label, side
            trials[tag] = p, i, sentence
            for offset in (0, len(sentence) // 2):
                starts[tuple(sentence[offset:offset + 4])].append((tag, offset))

    def edit(a, b):
        if len(a) == len(b):
            changes = []
            for j, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    if changes:
                        return
                    changes.append(j + 1)
            return ("replace", changes[0]) if changes else ("identical", 0)
        left, right = (a, b) if len(a) > len(b) else (b, a)
        for j in range(len(left)):
            if j == len(right) or left[j] != right[j]:
                if left[j + 1:] == right[j:]:
                    return ("delete" if len(a) > len(b) else "insert", j + 1)
                return

    out = []
    for p, (first, end, *_) in enumerate(audit.rows):
        words = list(audit.words[first:end])
        candidates = set()
        for at, gram in enumerate(windows(words)):
            for tag, pos in starts.get(gram, ()):
                for k in (0, -1, 1):
                    a = at - pos + k
                    if a >= 0:
                        candidates.add((tag, a))
        for tag, a in sorted(candidates):
            original, start, target = trials[tag]
            for size in range(len(target) - 1, len(target) + 2):
                if a + size > len(words):
                    continue
                if p == original and max(first + a, start) < min(first + a + size, start + len(target)):
                    continue  # no overlapping snippets of the same underlying occurrence
                result = edit(target, words[a:a + size])
                if result:
                    method, j = result
                    x = audit.names[target[j - 1]] if j and method != "insert" else ""
                    y = audit.names[words[a + j - 1]] if j and method != "delete" else ""
                    out.append((*tag, *location(audit, p, first + a), size,
                                int(record(audit, p) == record(audit, original)), method, j, x, y))
    return out


def readings(audit, probes, run, other):
    """Seek the literal four-word sequences of each order in other families."""
    cards = read(run / "packet/key/sets.json")
    if other:
        assert (other / "packet/verdict.json").is_file()
        cards += read(other / "packet/key/sets.json")
    names = [("set" + s["name"], s) for s in cards] + probes
    wants = defaultdict(list)
    for label, item in names:
        parent = record(audit, item["paragraph"])
        for at, gram in enumerate(windows(item["words"])):
            wants[gram].append((label, parent, at))
    found = {}
    for p, (a, b, *_) in enumerate(audit.rows):
        family = record(audit, p)
        for j, gram in enumerate(windows(audit.words[a:b])):
            for label, exclude, at in wants.get(gram, ()):
                if family != exclude and (label, at) not in found:
                    found[label, at] = location(audit, p, a + j)
    rows = []
    for label, q in names:
        i, p, words = q["first"], q["paragraph"], q["words"]
        changed = q["changed"]
        typed = list(audit.words[i:i + len(words)])
        assert changed == [int(x != y) for x, y in zip(typed, words)]
        grammatical = sum(x != y and not lexical(audit.names[x], audit.names[y]) for x, y in zip(typed, words))
        occupied = {j + k for j in range(len(words) - 3) if (label, j) in found for k in range(4)}
        if "elsewhere" in q:
            assert occupied == {k for t in q["elsewhere"] for k in range(t["first"] - 1, t["last"])}
        status = q.get("next_best", {})
        rows.append([label, q.get("kind", "real"), q.get("pairing", 0), *location(audit, p, i),
                     len(words), sum(changed), grammatical, longest(changed, 0), len(occupied),
                     longest(bits(len(words), occupied), 1), sum(changed[j] for j in occupied),
                     status.get("gap", ""), status.get("normalized", "")])
    return rows, [(label, start + 1, *where) for (label, start), where in sorted(found.items())]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("checks", type=Path, help="folder holding lexical.json")
    p.add_argument("destination", type=Path)
    p.add_argument("--followup", type=Path)
    args = p.parse_args()
    run, folder = args.run, args.destination
    if not __debug__ or not (run / "packet/verdict.json").is_file():
        raise SystemExit("Finish the reading first, then run with assertions enabled.")
    audit = Audit(run)
    kept = [x for x in read(run / "real/passages.json") if not x["doubt"]]
    diagnostic = read(args.checks / "lexical.json")
    secondary = [x for x in diagnostic["real"]["first_passages"] if not x["doubt"]]
    probes = [(f"passage{i:02d}", from_hit(audit, f)) for i, f in enumerate(kept, 1)]
    probes += [(f"lexical{i:02d}", from_hit(audit, f)) for i, f in enumerate(secondary, 1)]
    probes += [("maximum", from_hit(audit, read(run / "real/best.json")))]
    count, complete = copies(audit, run, kept)
    print(count, "shape matches verified,", len(complete), "full spans", flush=True)
    variants = near(audit, probes)
    print(len(variants), "non-overlapping text matches within one token", flush=True)
    rows, phrases = readings(audit, probes, run, args.followup)
    folder.mkdir(parents=True, exist_ok=False)
    table(folder / "whole.csv", "passage pin paragraph word length source alternate", complete)
    table(folder / "close.csv", "label form pin paragraph word length same_family operation index before after", variants)
    table(folder / "item.csv",
          "label kind map pin paragraph word length changed grammatical longest_unchanged known_coverage "
          "longest_covered_run overlap_changed gap alternative", rows)
    table(folder / "phrases.csv", "label first pin paragraph word", phrases)
    print(len(rows), "passages and", len(phrases), "attested four-word positions recorded")


if __name__ == "__main__":
    main()
