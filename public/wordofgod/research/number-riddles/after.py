"""Looked at after both rounds: other ways of taking the numbers, and which random names would also point to copper.

python3 after.py COLLECTION
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
import score
from score import abjad
readers = [json.loads((HERE / f"reader-{i}.json").read_text(encoding="utf-8")) for i in (1, 2, 3, 4)]
names = {}
for r in readers:
    for blank in r.values():
        for s in blank:
            for n in s["arabic"] + s["persian"]:
                names.setdefault(n, set()).add(s["meaning"])
fit = lambda values: sorted(n for n in names if abjad(n) in values)
d = (abjad("المتكارم"), abjad("متكارم"))
out = {
    "different_names_in_the_four_lists": len(names),
    "any_name_in_any_list_that_fits": {b: fit(score.allowed(*k)) for b, k in score.KEYS.items()},
    "D_if_3_is_added": fit({x + 3 for x in d}),
    "D_if_nothing_is_taken_away": fit(set(d)),
    "D_if_the_letter_names_are_counted_111_and_3": fit({x - 114 for x in d}),
    "wax_شمع": abjad("شمع"),
    "copper": {w: abjad(w) for w in ("مس", "نحاس")},
    "divine_names_that_would_give_مس_too": [n for n in score.pool(sys.argv[1]) if score.allowed(n, 0) & {100}],
    "elixir_and_witness": {w: abjad(w) for w in ("الاكسير", "اكسير", "الشهيد", "شهيد", "باء")},
}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
