"""Counts made after the result was known. Usage: python3 after.py COLLECTION"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import score
from extract import HERE, places, letters

MOTIFS = {"shirt or scent": "قم[يا]ص|قمص|رايح|رائح|روايح|روائح|عرف|پيراهان|بوي", "well": "بئر|جب|چاه", "wolf": "ذئب|ذئاب|ذياب|الذئب",
          "sale": "دراهم|درهم|ثمن|بعتم|باعو|باعت|تبيع|فروخت|خريدي|تبديل|مبادله|تشتروا|باخسر", "Egypt": "مصر",
          "Jacob": "يعقوب(?:ها|ان)?", "prison": "سجن|المسجون|مسجونست", "brothers": "برادران|اخوه"}
# letters() writes hamza on ya as plain ya
MOTIFS = {k: re.compile("(?:و|ف|ب|ل|ال|وال|بال|من)?(?:" + v.replace("ئ", "ي") + ")") for k, v in MOTIFS.items()}


def main():
    sheets = {(p["pin"], p["paragraph"]): p["sheet"] for p in places(Path(sys.argv[1]), "BH", "joseph")[0]}
    coded = [p for p in score.load().values() if p["name"] == "joseph"]
    figures = [p for p in coded if p["a"]["who"] == p["b"]["who"] == "F"]
    his = [p for p in figures if p["author"] == "BH" and p["known"] == "0"]
    motifs, none = Counter(), []
    for p in his:
        words = [letters(w) for w in sheets[p["pin"], int(p["paragraph"])].split()]
        found = [m for m, r in MOTIFS.items() if any(r.fullmatch(w) for w in words)]
        motifs.update(found)
        if not found:
            none.append(f"{p['pin']} ¶{p['paragraph']}")
    agreed = [p for p in his if p["a"]["stands"] == p["b"]["stands"]]
    bab = [p for p in figures if p["author"] == "BB" and p["a"]["stands"] == p["b"]["stands"] == "I"]
    out = {"figures by Bahá’u’lláh, without BH00367": len(his), "texts": len({p["pin"] for p in his}),
           "both readers see the story": sum(p["a"]["story"] == p["b"]["story"] == "Y" for p in his),
           "both readers agree who is meant": len(agreed), "who is meant": dict(Counter(p["a"]["stands"] for p in agreed).most_common()),
           "either reader says Ḥusayn son of ‘Alí": sum("I" in (p["a"]["stands"], p["b"]["stands"]) for p in his),
           "words of the story within 40 words (a place can have several)": dict(motifs.most_common()), "no such word": none,
           "the Báb, both readers say Ḥusayn son of ‘Alí": [f"{p['pin']} ¶{p['paragraph']}" for p in sorted(bab, key=lambda p: (p["pin"], int(p["paragraph"])))]}
    (HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
