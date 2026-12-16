"""Record literal addresses and candidate explanations of the two points in BB00006."""

from collections import Counter, defaultdict
import json, re, sys
from pathlib import Path
from stage import read
from positions import val

ALIF = r"(?:[وفبل]?ال)?الف"
BA = r"(?:[وفبل]?ال)?با(?:ء|ي)?"
PREDICATES = {
    "gate": r"(?<!\w)[وف]?يا ?باب(?!\w)",
    "he": r"(?<!\w)[وف]?يا ?هو(?!\w)",
    "soft": rf"(?<!\w){ALIF} (?:ال)?(?:لين|مقصور)\w*",
    "long": rf"(?<!\w){ALIF} (?:ال)?(?:ممدود|مبسوط|قائم|مستقيم|منتصب|كشيد|راست)\w*",
    "two_b": r"(?<!\w)(?:[بلوف]?ال|[وفب])?با(?:ئ|ء)(?:ين|ان)\b|\bدو با(?:ء|ي)\b",
    "middle": rf"(?<!\w){ALIF} (?:في )?(?:بين|ميان|في) (?:ال)?با(?:ء|ئ|ي)?(?:ين|ان)\b",
    "between": rf"(?<!\w){ALIF}(?: \w+){{0,5}} (?:بين|ميان) (?:[\w]+ )?{BA} و ?{BA}(?!\w)",
    "vocative": r"(?<!\w)[وفلب]?(?:ال)?(?:حرف|حروف|اداة|ادات) (?:ال)?ندا[ءي]?(?!\w)",
    "compare": r"(?<!\w)(?:شبه|ك|بمثل|كمثل|مثل|بمثابة|بمنزلة|مانند|مثلما) ?(?:حرف )?(?:ال)?ندا[ءي]?(?!\w)",
    "two_points": rf"(?<!\w){ALIF}(?: \w+){{0,5}} (?:بين|ميان) (?:ال)?نقطت[اي]ن\b",
    "paired": rf"(?<!\w){ALIF} (?:ال)?(?:لين|مقصور)\w*(?: \w+){{0,20}} (?:و ?|ثم )?(?:{ALIF} )?(?:ال)?(?:ممدود|مبسوط|قائم|مستقيم|منتصب|كشيد|راست)\w*",
    "point": r"(?:نقط[هة]|نقطت[اي]ن) (?:تحت |زير )?(?:ال)?با[ءي]?\b",
}
RULES = {k: re.compile(p) for k, p in PREDICATES.items()}
FILTER = re.compile(r"يا ?(?:با|هو)|الف |با[ءئي]?[اي]ن\b|ندا[ءي]?\b|نقط[هةت]|دو با")


def run(cache, proof=None):
    out = defaultdict(lambda: defaultdict(list))
    phrases = defaultdict(Counter)
    for k, i, t in read(cache):
        if not FILTER.search(t):
            continue
        for rule, exp in RULES.items():
            for m in exp.finditer(t):
                s = m.group()
                a = k[:2]
                if rule in ("gate", "he"):
                    phrases[a][s] += 1
                row = [k, i, 1 + t.count(" ", 0, m.start()), s]
                out[a][rule].append(row)
                if proof:
                    print(rule, *row[:3], t[max(0, m.start() - 55) : m.end() + 61], file=proof)
    return dict(
        values={s: val(s.replace(" ", "")) for s in ["يا", "باب", "يا باب", "يا هو"]},
        counts={a: {l: len(d.get(l, [])) for l in RULES} for a, d in out.items()},
        address_forms=phrases,
        occurrences=out,
    )


if __name__ == "__main__":
    proof = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    data = run(sys.argv[1], proof)
    print(data["counts"], data["address_forms"])
    Path(sys.argv[2]).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
