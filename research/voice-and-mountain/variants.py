"""Post hoc checks on missing spaces, quotation context and a feminine ending."""

import re
from collections import Counter
from pathlib import Path
import sys

from images import c, EXCLUDE, paragraphs, evaluate
from order import record

ANCHORS = {
    "every": "عليكلجبل",
    "shin_first": "خاشعاخاضعا",
    "dad_first": "خاضعاخاشعا",
    "frame": "لرايتهخاشعا",
    "parables": "تلكالامثال",
    "names": "لهالاسماءالحسني",
}
TAGS = ("BB", "BH", "AB")


def places(pin, p, t):
    # Keep offsets in original normalized tokens, including fused spellings.
    joined = "".join(t)
    if not any(s in joined for s in ANCHORS.values()):
        return
    index = [i for i, w in enumerate(t) for _ in w]
    for label, s in ANCHORS.items():
        for m in re.finditer(s, joined):
            i, j = index[m.start()], index[m.end() - 1]
            prior = t[max(0, i - 19) : i]
            next_19 = t[j + 1 : j + 20]
            after = "".join(t[j + 1 : j + 81])
            yield dict(
                pin=pin,
                p=p,
                i=i + 1,
                j=j + 1,
                anchor=label,
                oath=int(any(w in ("تالله", "وتالله", "فتالله") for w in prior)),
                descent=int(any("نزل" in w for w in prior)),
                saw=int("لرايته" in "".join(next_19)),
                mountain=int("جبل" in "".join(prior)),
                unseen=int("علمالغيب" in after or "عالمالغيب" in after),
                sequence=int(
                    bool(re.search(r"عا?لمالغيب.*لهالاسماءالحسني.*يسبحله", after))
                ),
                names=int("لهالاسماءالحسني" in after),
                praise=int("يسبحله" in after),
                joining=" ".join(t[i : j + 1]),
            )


def main(base, out):
    # First repeat the pair exclusion treating ta marbuta as ha. Keep all other
    # decisions frozen, including which word was first. This only removes works.
    out.mkdir(parents=True, exist_ok=True)
    extra = set()
    hits = []
    for k, p, t in paragraphs(base):
        hits.extend(places(k, p, t))
        if k not in EXCLUDE and any("خ" in w and "ع" in w for w in t):
            if any(record(k, p, [w.replace("ة", "ه") for w in t], Counter(), [])):
                extra.add(k)
    hits.sort(key=lambda r: (r["pin"], r["p"], r["i"], r["anchor"]))
    maincalls = c.read(Path(__file__).with_name("first.csv"))
    calls = [
        {**r, "correct": int(r["correct"])} for r in maincalls if int(r["window"]) == 3
    ]
    results = []
    for label, skip in (
        ("fold", extra),
        ("questionable", {"BB00076"}),
        ("both", extra | {"BB00076"}),
    ):
        for key, scope in [
            ("BB", ["BB"]),
            ("BH", ["BH"]),
            ("both", ["BB", "BH"]),
            ("AB", ["AB"]),
        ]:
            part = [r for r in calls if r["pin"][:2] in scope]
            keep = [r for r in part if r["pin"] not in skip]
            results.append(
                dict(
                    check=label,
                    scope=key,
                    omitted=" ".join(r["pin"] for r in part if r["pin"] in skip),
                    **evaluate(keep),
                )
            )
    c.write(out / "anchors.csv", hits)
    c.write(out / "sensitivity.csv", results)
    summary = []
    for a in TAGS:
        for s in ANCHORS:
            rows = [r for r in hits if r["pin"].startswith(a) and r["anchor"] == s]
            summary.append(
                dict(
                    author=a,
                    anchor=s,
                    n=len(rows),
                    works=len({r["pin"] for r in rows}),
                    oath=sum(r["oath"] for r in rows),
                    oath_descent=sum(r["oath"] * r["descent"] for r in rows),
                    with_mountain=sum(r["mountain"] for r in rows),
                    sequential=sum(r["sequence"] for r in rows),
                    names_praise=sum(r["names"] * r["praise"] for r in rows),
                    unseen_names_praise=sum(
                        r["unseen"] * r["names"] * r["praise"] for r in rows
                    ),
                )
            )
    c.write(out / "anchor-counts.csv", summary)
    c.save(out / "further-exclusions.json", sorted(extra))
    return hits, results, summary


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
