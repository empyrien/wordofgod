"""Reconstruct the twelve address bodies and verb-tagging forms from BH00007."""

import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))
from across import paras, source_map, tag, vocab, write

PIN = "BH00007"
TASK = """Act as a conservative Arabic morphologist. Mark all finite verbs in each numbered Arabic paragraph below, including imperatives, imperfects, perfects, copulas such as كان, passive and prefixed forms. Exclude nouns, particles, participles, verbal nouns, and ambiguous forms if unsure. Tag the verb token itself, never a separate preceding particle. Only the supplied words. No reconstruction. Use no tools. Give exactly one line per paragraph: its ID, a space, then space-separated ascending verb indices in ASCII numerals, or a single - for no verbs. Example: P99 3 7 11. No headings, explanations, extra punctuation, or translations."""


def bodies(raw):
    forms, _ = vocab(raw)
    b, w, v = source_map(raw, {PIN})[PIN]
    result = {}
    for j, a, words in paras(b, w):
        t = [forms[i] for i in words]
        if t[:2] != ["ان", "يا"]:
            continue
        if t[2:4] == ["هذا", "الهيكل"]:
            n = 4
        elif t[3:5] == ["هذا", "الهيكل"]:
            n = 5
        else:
            continue
        stop = t.index("يا", n) if "يا" in t[n:] else len(t)
        result[f"P{j}"] = ("temple" if n == 4 else "member", a + n + 1, tuple(v[a + n : a + stop]))
    assert Counter(q[0] for q in result.values()) == {"temple": 6, "member": 6}
    return result


def packets(data):
    for panel in [1, 2]:
        # Three passages per form, unrelated ordering in the two rounds.
        ids = sorted(data, key=lambda x: tag("tag/" + str(panel) + "/" + x))
        for k in range(4):
            show = ids[k::4]
            rows = [
                p + " " + " ".join(f"{i}={t}" for i, t in enumerate(data[p][2], 1)) for p in show
            ]
            yield panel, k + 1, show, TASK + "\n" + "\n".join(rows)


def run(raw, out, private):
    rows = []
    data = bodies(raw)
    for panel, k, ids, s in packets(data):
        (private / f"morph-{panel}-{k}.txt").write_text(s)
        for p in ids:
            g, x, words = data[p]
            rows.append([p, g, x, len(words), panel, k, tag(" ".join(words)), tag(s)])
    write(out, "addresses", "id addressee start size panel packet sha256 prompt", rows)
    print("Lengths", [(p, x, len(t)) for p, (_, x, t) in data.items()])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
