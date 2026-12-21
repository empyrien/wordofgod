"""Spelling, repetition and conjunction diagnostics, decided after first results."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from order import c, SEEN, record, first, paragraphs, commentary


def change(t):
    return [w.replace("ة", "ه") for w in t]


def main(base, out):
    out.mkdir(parents=True, exist_ok=True)
    meta = {**c.inv.catalog(base), **commentary.ab_catalog(base)}
    arm = defaultdict(list)
    original = {}
    for k, p, t in paragraphs(base):
        if k in SEEN or not any(
            "خ" in w and "ع" in w and ("ض" in w or "ش" in w) for w in t
        ):
            continue
        for mode, tokens in [("primary", t), ("fold_ta", change(t))]:
            for r in record(k, p, tokens, Counter(), []):
                if r["exact"] or not r["paired"]:
                    continue
                i, j = r["i"] - 1, r["j"] - 1
                middle = t[i + 1 : j]
                simple = middle == ["و"] or not middle and t[j].startswith("و")
                r.update(
                    waw=int(simple),
                    stereo=int("خ_وع" in r["shape"]),
                    lang=meta[k]["Language"] or "unknown",
                    original_a=t[i],
                    original_b=t[j],
                )
                arm[mode].append(r)
                if mode == "primary":
                    original[k, p, i, j] = r
    results = []
    special = []
    for mode in ("primary", "fold_ta"):
        arm[mode].sort(key=lambda r: (r["pin"], r["p"], r["i"]))
        for tag in ("BB", "BH", "AB"):
            allrows = [r for r in arm[mode] if r["pin"].startswith(tag)]
            chosen = first(allrows, "pin")
            for name, group in [
                ("first", chosen),
                ("joined_by_waw", [r for r in chosen if r["waw"]]),
                ("different_syntax", [r for r in chosen if not r["waw"]]),
                ("omit_noun", [r for r in chosen if not r["stereo"]]),
                (
                    "different_and_not_noun",
                    [r for r in chosen if not r["stereo"] and not r["waw"]],
                ),
                (
                    "first_without_waw",
                    first([r for r in allrows if not r["waw"]], "pin"),
                ),
                (
                    "first_without_noun",
                    first([r for r in allrows if not r["stereo"]], "pin"),
                ),
                ("first_per_context", first(chosen, "context")),
                (
                    "unchanged_surface_values",
                    [
                        r
                        for r in chosen
                        if not (r["left"][:1] in "وف" or r["right"][:1] in "وف")
                    ],
                ),
                (
                    "unopposed_work",
                    [
                        r
                        for r in chosen
                        if not any(
                            s["down"] != r["down"] and s["pin"] == r["pin"]
                            for s in allrows
                        )
                    ],
                ),
            ] + [
                (x, [r for r in chosen if r["lang"] == x])
                for x in sorted({r["lang"] for r in chosen})
            ]:
                results.append(
                    dict(
                        mode=mode,
                        author=tag,
                        sample=name,
                        n=len(group),
                        down=sum(r["down"] for r in group),
                        up=sum(1 - r["down"] for r in group),
                    )
                )
        for r in arm[mode]:
            if (
                mode == "primary"
                or (r["pin"], r["p"], r["i"] - 1, r["j"] - 1) not in original
            ):
                special.append(
                    dict(
                        mode=mode,
                        **{
                            k: r[k]
                            for k in (
                                "pin",
                                "p",
                                "i",
                                "j",
                                "original_a",
                                "original_b",
                                "shape",
                                "down",
                                "lang",
                                "waw",
                                "stereo",
                            )
                        },
                    )
                )
    c.write(out / "checks.csv", results)
    c.write(out / "forms.csv", special)
    return results, special


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
