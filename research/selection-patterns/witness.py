"""Sensitivity to a textual break. A marker check, not a manuscript transcription."""

from pathlib import Path
import sys

from anchored import selection
from sample_texts import source_map, table, tag, vocab, write

# Tokens from a visual collation, normalized to match the counting convention.
LEFT = "ما القيناك من اسرار البيان".split()
RIGHT = "بان شمس الحقيقة و النقطة".split()
PRINTED = "8512754bca0d3bf2d845e862310c515fe07caf86c01f850c475be802dda13f53"


def locate(seq, phrase):
    starts = [i for i in range(len(seq)) if seq[i : i + len(phrase)] == phrase]
    if len(starts) != 1:
        raise ValueError(f"Expected one landmark, got {len(starts)}")
    return starts[0]


def run(raw, out):
    pin = "BH00012"
    near = [r for r in table(out, "anchor-near") if int(r["difference"]) == 10]
    src = source_map(raw, {pin} | {r["pin"] for r in near})
    f, a = vocab(raw)
    forms = [f[t] for t in src[pin][1]]
    assert tag(" ".join(forms[8218:8597])) == PRINTED
    start = locate(forms, LEFT) + len(LEFT)
    end = locate(forms, RIGHT)
    assert 0 < start < end
    write(
        out,
        "witness-interval",
        "pin from through words left right printed_from printed_through printed_sha256 interval_sha256",
        [
            [
                pin,
                start + 1,
                end,
                end - start,
                start - len(LEFT) + 1,
                end + 1,
                8219,
                8597,
                PRINTED,
                tag(" ".join(forms[start:end])),
            ]
        ],
    )
    # Post hoc counterfactuals, NEVER candidate readings or spelling claims.
    rows = []
    for r in near:
        i = int(r["first"]) - 1
        seq = src[r["pin"]][1][i : i + 57]
        left = int(r["start"]) - 1 + 38
        right = int(r["end"]) + 38
        for rule in ("inventory", "remove-ten-from-preposition", "remove-ten-from-every-final-ya"):
            delta = [
                10
                * int(
                    (rule == "remove-ten-from-preposition" and f[t] == "في")
                    or (rule == "remove-ten-from-every-final-ya" and f[t].endswith("ي"))
                )
                for t in seq
            ]
            vals = [a[t] - d for t, d in zip(seq, delta)]
            reason, cuts, _, choices = selection(vals, 26, 1)
            rows.append(
                [
                    r["pin"],
                    rule,
                    sum(d > 0 for d in delta),
                    sum(vals[left:right]),
                    reason,
                    choices,
                    57 - sum(y - x for x, y, v in cuts) if reason == "hit" else "",
                ]
            )
    write(out, "witness-what-if", "pin rule altered nearby_sum status third_choices retained", rows)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
