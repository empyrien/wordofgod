"""Read the frozen source, save metadata only and retain a private evidence log.
python3 -B research/formula-readings/other_cues.py RAW OUT PRIVATE
"""

import json
import sys
from hashlib import sha256
from pathlib import Path

import claude_cues as original
from numeral_advice import alphabet, records, write


def run(raw, out, private):
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    _, t = alphabet(raw)
    rows = [(p, f, l, b, [t[j] for j in w]) for p, f, l, b, w in records(raw, ("BB", "BH"))]
    assert len(rows) == len(set(x[0] for x in rows))
    evidence = {}

    # Read the function's return event to export coordinates, without modifying the
    # algorithm, relying on example formatting, or using a mutable global in it.
    def collect(frame, event, arg):
        if event == "return" and frame.f_code is original.run.__code__ and arg is not None:
            for k in ("trials", "under", "have", "found", "cued", "cued_texts", "mixed"):
                evidence[k] = frame.f_locals[k]

    assert sys.getprofile() is None
    sys.setprofile(collect)
    try:
        result = original.run(rows)
    finally:
        sys.setprofile(None)
    # The private file can include exact phrases and their controls.
    (private / "other-cues.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )
    for k in result:
        if k != "examples":
            print(k, result[k])
    samples = evidence["trials"]
    assert len(samples) == result["pairs"]

    def coordinates(s):
        return [
            s.pin,
            s.fam,
            s.lang,
            s.par,
            s.i + 1,
            s.j,
            s.j + 1,
            s.j + original.K,
            "+".join(sorted(s.kinds)) or "control",
            sha256(s.text.encode()).hexdigest(),
        ]

    matched = []
    examples = []
    for n, (x, y, s, q) in enumerate(samples, 1):
        assert s.fam == q.fam and s.lang == q.lang and not q.kinds
        for name, item, rate in [("cue", s, x), ("comparison", q, y)]:
            have = evidence["have"][item.text]
            alt = [v for v in evidence["under"].get(item.text, ()) if not v.kinds & s.kinds]
            hits = {v.fam for v in alt}
            assert len(hits) / len(have) == rate and hits <= have
            matched.append(
                [n, name, *coordinates(item), len(have), len(hits), format(rate, ".12g")]
            )
            examples.extend([n, name, *coordinates(v)] for v in alt)
    loc = "pair arm work family language paragraph marker_start marker_end text_start text_end types text_sha256"
    write(out, "other-cues-pairs", loc + " denominator introduced rate", matched)
    write(out, "other-cues-reuse", loc, examples)
    fields = [
        ["input_records", len(rows)],
        ["input_words", sum(len(z[4]) for z in rows)],
        ["outside_mixed_records", sum(z[1] not in evidence["mixed"] for z in rows)],
        ["bb_slots", len(evidence["found"])],
        ["bb_marked", len(evidence["cued"])],
        ["bb_distinct_marked", len(evidence["cued_texts"])],
    ]
    for k, v in result.items():
        if k != "examples":
            fields.append([k, format(v, ".12g") if isinstance(v, float) else v])
    write(out, "other-cues-counts", "metric value", fields)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
