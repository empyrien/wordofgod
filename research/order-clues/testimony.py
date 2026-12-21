"""Exact testimony controls and variant searches for an eight-letter title."""

import json, re, sys
from pathlib import Path
from collections import Counter, defaultdict
from stage import read
from positions import val

TWO = re.compile(r"(?=(?<!\w)(و ?ان) ((?:\S+ ){1,8}?)مظهر (نفسه|امره)\b)")
TEST = re.compile(r"(?<!\w)لا اله الا هو(?: ال\S+){0,2} $")
EIGHT = re.compile(
    r"\b[وبلف]?(?:ال)?(?:حرف|احرف|حروف)ا? (?:ال)?ثمان(?:ي?[هة]?|ي?)\b|\b[وبلف]?(?:ال)?ثمان(?:ي?[هة]?|ي?) (?:ال)?(?:حرف|احرف|حروف)ا?\b|\b(?:هشت (?:حرف|حروف)|(?:حرف|حروف) هشت)\b"
)
GATE = re.compile(r"(?<!\w)[وبلف]?(?:ال)?باب ?(?:ال)?باب\b")


def form(cache, proof=None):
    results = {"نفسه": [], "امره": []}
    broad = defaultdict(list)
    other = defaultdict(list)
    total = Counter()
    for k, i, t in read(cache):
        if "مظهر" in t:
            for m in TWO.finditer(t):
                x, pred = m[2].strip(), m[3]
                strict = bool(TEST.search(t[: m.start()]))
                if m[1] == "و ان":
                    broad[pred].append([k, i, x])
                if strict:
                    results[pred].append([k, i, x])
        if ("ثمان" in t or "هشت" in t) and ("حرف" in t or "حروف" in t):
            for m in EIGHT.finditer(t):
                other["eight"].append([k, i, m.group()])
                if proof:
                    print("eight", k, i, t[max(0, m.start() - 45) : m.end() + 62], file=proof)
        if "باب" in t:
            for m in GATE.finditer(t):
                word = m.group()
                if "باب الباب" not in word and "بابالباب" not in word:
                    continue
                other["gate"].append([k, i, word])
                if proof:
                    print("gate", k, i, t[max(0, m.start() - 37) : m.end() + 42], file=proof)
        if k == "BB00666":
            total.update(t.split())
            for w in ["باب الباب", "بهاء الله", "بابالباب", "بهاءالله"]:
                if re.search(r"(?<!\w)" + w + r"(?!\w)", t):
                    other["local"].append([k, i, w])
    return dict(
        testimony=results,
        plain_count={k: len(v) for k, v in broad.items()},
        eight_letters=other,
        both=sorted({r[0] for r in other["eight"]} & {r[0] for r in other["gate"]}),
        eight_letter_candidates={
            s: [len(s.replace(" ", "")), val(s.replace(" ", ""))]
            for s in ["باب الباب", "بهاء الله", "بها الله"]
        },
    )


if __name__ == "__main__":
    proof = open(sys.argv[4], "w", encoding="utf8") if len(sys.argv) > 4 else None
    result = {
        role: form(cache, proof) for role, cache in zip(("primary", "commentary"), sys.argv[1:3])
    }
    Path(sys.argv[3]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
