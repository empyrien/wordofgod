"""Four known allusions. This is a concordance, separate from the six-word test."""

from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import re
import sys

from ends import c, earlier, later

ACTIONS = {
    "cock": "صاحالديك",
    "crow": "نعقالغراب",
    "peacock": "انتشرتاجنحهالطاوو?س",
    "dove": "هدرت(?:الحمامه|الورقاء)",
}
PHRASES = {
    "point": "النقطهالبارزعنهاالهاءبالالفبلااشباعولاانشقاق",
    "birds": "و".join(ACTIONS.values()),
    "gate": "باباللهلايعرفالابذكراللهعنده",
    **ACTIONS,
}
CLUES = ("الخفي", "الاخفي", "ختامهمسك")
PATS = {k: re.compile(p) for k, p in PHRASES.items()}
TAGS = ("SA", "SK", "BB", "BH", "AB")


def scan(pin, rows):
    seen = defaultdict(list)
    results = []
    offset = 0
    for p, s in rows:
        words = s.split()
        t = s.replace(" ", "").replace("ة", "ه")
        if not any(
            part in t
            for part in (
                "البارز",
                "الديك",
                "الغراب",
                "الطاو",
                "هدرت",
                "بابالله",
                *CLUES,
            )
        ):
            offset += len(words)
            continue
        indexes = [j + 1 for j, w in enumerate(words) for _ in w]

        def where(start, stop):
            i, j = indexes[start], indexes[stop - 1]
            return dict(pin=pin, p=p, i=i, q=p, j=j, at=offset + i, to=offset + j)

        allactions = []
        for label, pattern in PATS.items():
            for mat in pattern.finditer(t):
                x = where(mat.start(), mat.end())
                results.append(dict(**x, tag=label))
                if label in ACTIONS:
                    allactions.append((mat.start(), mat.end(), label))
        if len(set(k for _, _, k in allactions)) == 4:
            x = where(min(allactions)[0], max(allactions)[1])
            results.append(
                dict(**x, tag="all_" + "_".join(k for _, _, k in sorted(allactions)))
            )
        for phrase in CLUES:
            for mat in re.finditer(phrase, t):
                x = where(mat.start(), mat.end())
                seen[phrase].append(x)
        offset += len(words)

    def span(a, b, label):
        return dict(
            pin=a["pin"],
            p=a["p"],
            i=a["i"],
            q=b["q"],
            j=b["j"],
            at=a["at"],
            to=b["to"],
            tag=label,
        )

    for a in seen[CLUES[0]]:
        for b in seen[CLUES[1]]:
            if 0 < b["at"] - a["at"] <= 10:
                results.append(span(a, b, "hidden"))
                for d in seen[CLUES[2]]:
                    if 0 < d["at"] - b["at"] <= 38:
                        results.append(span(a, d, "close"))
    # Follow-up only. The allusion in BH04736 names the two words in reverse.
    for b in seen[CLUES[1]]:
        for a in seen[CLUES[0]]:
            if 0 < a["at"] - b["at"] <= 10:
                results.append(span(b, a, "extra_hidden_reverse"))
                for d in seen[CLUES[2]]:
                    if 0 < d["at"] - a["at"] <= 38:
                        results.append(span(b, d, "extra_reverse_close"))
    return results


def main(base, folder, out):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    coverage = defaultdict(Counter)
    for k, ps in chain(earlier(folder), later(base)):
        coverage[k[:2]].update(works=1, nonempty=int(bool(ps)), paragraphs=len(ps))
        rows.extend(scan(k, ps))
    rows.sort(key=lambda r: (r["pin"], r["at"], r["tag"]))
    bywork = defaultdict(list)
    for r in rows:
        if r["tag"] in ("point", "birds", "gate", "close"):
            bywork[r["pin"]].append(r["tag"])
    table = [
        dict(pin=k, n=len(v), kinds=len(set(v)), sequence=" ".join(v))
        for k, v in bywork.items()
    ]
    summary = []
    for a in TAGS:
        for tag in sorted({r["tag"] for r in rows}):
            sel = [r["pin"] for r in rows if r["pin"].startswith(a) and r["tag"] == tag]
            summary.append(
                dict(section=a, pattern=tag, places=len(sel), works=len(set(sel)))
            )
    c.write(out / "passages.csv", rows)
    c.write(out / "order.csv", table)
    c.write(out / "totals.csv", summary)
    c.save(out / "collection.json", dict(coverage))
    print([r for r in table if r["kinds"] >= 2][:12])
    return rows, table, summary


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
