"""Recreate paired, masked end-word packets, original lookups and full-clause controls."""

from collections import defaultdict
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "explanations"))
from collect import FAMILY, c  # noqa: E402
from original import forms, simple  # noqa: E402

FOILS = "ذكرنا انزلنا كتبنا ربنا امرنا اسمنا".split()
SEED = 103583
VERB = "قرأنا"
PLAIN = "قرانا"
OTHER = "قرآنا"


def sources(base):
    excluded = {"BH00286"}
    eligible = {}
    alternatives = {}
    extras = defaultdict(dict)
    original = {}
    traces = []
    for k, _, raw in c.inv.records(base, "BH"):
        if k != FAMILY[k]:
            continue
        for n, s in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(s).split()
            if PLAIN in w:
                excluded.add(k)
                actual = forms(s)
                for i, t in enumerate(w):
                    if t != PLAIN:
                        continue
                    letters = simple(actual[i])
                    traces.append(
                        dict(
                            pin=k,
                            p=n,
                            i=i + 1,
                            letters=letters,
                            seen=int(k == "BH00286"),
                        )
                    )
                    if i < 7 or k == "BH00286":
                        continue
                    group = (
                        eligible
                        if letters == VERB
                        else alternatives
                        if letters == OTHER
                        else None
                    )
                    if group is not None and k not in group:
                        group[k] = (k, n, i + 1, tuple(w[i - 7 : i + 1]))
                        original[k] = " ".join(actual[max(i - 14, 0) : i + 15])
            for u in FOILS:
                if u not in extras or k not in extras[u]:
                    if u in w[7:]:
                        i = w.index(u, 7)
                        extras[u][k] = (k, n, i + 1, tuple(w[i - 7 : i + 1]))
    assert (
        len(eligible) == 30
        and len(alternatives) == 1
        and not eligible.keys() & alternatives.keys()
    )
    return traces, eligible, alternatives, excluded, extras, original


def write(path, lines):
    path.write_text("\n".join(lines) + "\n", encoding="utf8")


def packets(base, out):
    q, eligible, other, excluded, others, known = sources(base)
    out.mkdir(exist_ok=True, parents=True)
    c.write(
        out / "eligibility.csv", sorted(q, key=lambda r: (r["pin"], r["p"], r["i"]))
    )
    rng = Random(SEED)
    perm = sorted(eligible)
    rng.shuffle(perm)
    fillers = {}
    for t in FOILS:
        options = sorted(set(others[t]) - excluded)
        rng.shuffle(options)
        assert len(options) >= 10, t
        fillers[t] = options[:10]
        excluded.update(options[:10])
    readers = []
    labels = list(range(1, 21))
    rng.shuffle(labels)
    for n in range(10):
        focus = perm[3 * n : 3 * n + 3]
        rows = [("test", eligible[k]) for k in focus]
        rows.extend((t, others[t][fillers[t][n]]) for t in FOILS)
        if not n:
            rows.append(("madda", next(iter(other.values()))))
        rng.shuffle(rows)
        two = labels[2 * n : 2 * n + 2]
        visible = rng.choice(two)
        for reader in two:
            file = f"W{reader:02d}"
            lines = []
            for j, (kind, (pin, p, i, words)) in enumerate(rows, 1):
                label = f"{file}-{j:02d}"
                surface = words[-1]
                if kind == "test" and reader == visible:
                    surface = VERB
                if kind == "madda":
                    surface = OTHER
                lines.append(label + "  " + " ".join([*words[:-1], surface]))
                readers.append(
                    dict(
                        label=label,
                        packet=n + 1,
                        visible=int(reader == visible),
                        kind=kind,
                        pin=pin,
                        p=p,
                        i=i,
                        last=surface,
                    )
                )
            write(out / (file + ".txt"), lines)
    gold = sorted(known)
    rng.shuffle(gold)
    write(out / "full.txt", [f"F{n:02d}  " + known[k] for n, k in enumerate(gold, 1)])
    c.write(
        out / "full-key.csv",
        [dict(label=f"F{n:02d}", pin=k) for n, k in enumerate(gold, 1)],
    )
    c.write(out / "assignment.csv", readers)
    (out / "prompt.md").write_bytes((HERE / "prompt.md").read_bytes())
    print(len(readers), "presentations", len(gold), "full clauses")


if __name__ == "__main__":
    packets(*map(Path, sys.argv[1:]))
