"""After inspecting the matches, ask how much token attachment accounts for them."""

import sys
from pathlib import Path

from numeral_advice import write
from same_list import groupwords, sets, units
from same_list_results import lexical, load
from unquoted import norm


def hits(words, verse):
    """Three folded verse words even as parts of longer forms. No changes of spelling."""
    w = norm(verse)
    text = "".join(norm(words))
    return [i + 1 for i in range(len(w) - 2) if "".join(w[i : i + 3]) in text]


def run(r, j, t, screen, o):
    data, q = units(r, j, t, screen)
    groups = sets(data)
    calls = load(o)
    details = []
    for label in ["full", "masked", "free"]:
        ids = groups[label] if label != "free" else list(data)
        # Keep all original distractors even on the reduced set.
        shown = groupwords(label, ids, data, q)
        for typ in ["words", "trigrams"] if label != "free" else ["recall"]:
            if typ != "recall":
                matrix = lexical([shown[z] for z in ids], [q[data[z][1]] for z in ids], typ)
            for k, i in enumerate(ids):
                p, v, s, w = data[i]
                spans = hits(w, q[v])
                yes = list(calls[label, i].values())
                right = sum(a == v for a, b in yes) >= 2
                strong = sum(a == v and b == "strong" for a, b in yes) >= 2
                details.append(
                    [
                        label,
                        typ,
                        i,
                        p,
                        v,
                        s,
                        " ".join(map(str, spans)),
                        int(not spans),
                        int(right),
                        int(strong),
                        str(matrix[k][k]) if typ != "recall" else "",
                    ]
                )
    assert hits(["لايظلم", "الناس"], ["لا", "يظلم", "الناس"]) == [1]
    assert hits(["ان", "تجتنبوا", "كبائرالاثم"], ["ان", "تجتنبوا", "كبائر"]) == [1]
    assert not hits(["ان", "قد", "تجتنبوا", "كبائرالاثم"], ["ان", "تجتنبوا", "كبائر"])
    write(
        o,
        "common-spacing",
        "group feature event pin verse status at_folded_verse_words retained two_match two_strong lexical_credit",
        details,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
