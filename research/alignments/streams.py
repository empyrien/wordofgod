"""Scan BB, BH and AB for the two sets of nineteen-letter readings in fixed-order-plan.md."""

from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import sys

from sentences import normalize, save
from rows import ROWS, letters, get_record
from number_words import all_original
from circle_text import BASMALA, SIX

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "letter-streams"))
from read import series, letters as streams, sum_lists  # noqa: E402
from reserve import runs  # noqa: E402

TARGETS = dict(
    old_invocation=letters(BASMALA),
    old_names=letters(SIX),
    invocation=letters(ROWS[0]),
    names=letters(ROWS[1]),
    verse=letters(ROWS[2]),
)
assert set(map(len, TARGETS.values())) == {19}
LISTS = {"old_names": SIX.split(), "names": ROWS[1].split()}
CUES = {"يا", "هو", "انك", "انت", "و"}


def close(s, t):
    # Every match with <=2 substitutions must contain a complete block.
    seen = set()
    for a, b in ((0, 6), (6, 12), (12, 19)):
        i = a
        while (i := s.find(t[a:b], i)) >= 0:
            j = i - a
            i += 1
            if j in seen or j + 19 > len(s):
                continue
            seen.add(j)
            wrong = [m + 1 for m, x in enumerate(t) if s[j + m] != x]
            if len(wrong) <= 2:
                yield j, wrong


def clean_words(w):
    return {t.removeprefix("ال") for t in {w, w.removeprefix("و")}}


def explicit(w):
    for tag, terms in LISTS.items():
        index = defaultdict(list)
        for j, t in enumerate(terms):
            index[t].append(j)
        for i, word in enumerate(w):
            for start in sorted(
                {a for alt in clean_words(word) for a in index.get(alt, [])}
            ):
                pos = [i + 1]
                for p in range(i + 1, len(w)):
                    if start + len(pos) == len(terms):
                        break
                    if terms[start + len(pos)] in clean_words(w[p]):
                        pos.append(p + 1)
                    elif w[p] not in CUES and w[p].removeprefix("و") not in CUES:
                        break
                if len(pos) >= 2:
                    yield tag, start + 1, pos


def scan(folder):
    panels = {
        k: {
            "extent": Counter(),
            "starts": Counter(),
            "matches": [],
            "maxima": Counter(),
            "whole": [],
        }
        for k in ("BB", "BH", "AB")
    }
    for k, items in groupby(all_original(Path(folder)), key=lambda row: row[0]):
        p = panels[k[:2]]
        ps = [normalize(r).split() for _, _, r in items]
        w = sum_lists(ps)
        p["extent"].update(records=1, paragraphs=len(ps), tokens=len(w))
        for tag, start, pos in explicit(w):
            p["maxima"][f"{tag}_{start}_{len(pos)}"] += 1
            if len(pos) >= 3:
                p["whole"].append([k, tag, start, pos])
        for marker, side, words in series(ps):
            if len(words) < 19:
                continue
            for mode, raw in streams(words):
                for rule in ("raw", "collapsed", "strict"):
                    if rule == "raw":
                        s = raw
                        loc = None
                    else:
                        s, loc = runs(raw, words, rule == "strict")
                    if len(s) < 19:
                        continue
                    p["starts"][rule] += len(s) - 18
                    for tag, t in TARGETS.items():
                        for j, wrong in close(s, t):
                            places = (
                                loc[j : j + 19]
                                if loc
                                else [a + 1 for a, _ in words[j : j + 19]]
                            )
                            p["matches"].append(
                                dict(
                                    id=k,
                                    tag=tag,
                                    marker=marker,
                                    side=side,
                                    mode=mode,
                                    rule=rule,
                                    places=places,
                                    differences=wrong,
                                    text=s[j : j + 19],
                                )
                            )
    return panels


def initials(record):
    raw = record[6].split()[1::2]
    readings = {}
    for name, ws in [("article", raw), ("bare", [w.removeprefix("ال") for w in raw])]:
        for pos, i in [("start", 0), ("end", -1)]:
            s = "".join(w[i] for w in ws)
            readings[f"{name}_{pos}"] = dict(
                letters=s,
                equal={
                    tag: sum(a == b for a, b in zip(s, t)) for tag, t in TARGETS.items()
                },
            )
    return readings


def check():
    for t in TARGETS.values():
        assert list(close("XX" + t + "Y", t)) == [(2, [])]
        for j in range(19):
            for k in range(j, 19):
                s = "".join(x if i not in {j, k} else "!" for i, x in enumerate(t))
                assert list(close(s, t)) == [(0, sorted({j + 1, k + 1}))]
    for tag, names in LISTS.items():
        assert (tag, 1, [2, 4, 6, 8, 10, 12]) in list(
            explicit(("ويا " + " يا ".join("ال" + w for w in names)).split())
        )


if __name__ == "__main__":
    check()
    folder, path, out = sys.argv[1:]
    save(
        Path(out) / "streams.json",
        dict(controls=initials(get_record(path)), panels=scan(folder)),
    )
