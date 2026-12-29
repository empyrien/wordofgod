"""Riddles whose answer something other than the number supplies, and how many names each number would allow.

python3 people.py
"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
from score import abjad
MEN = sorted(set(json.loads((HERE.parent / "recipient-names/names.json").read_text(encoding="utf-8"))["men"].values()))
SINGLE = [n for n in MEN if " " not in n]
PAIRS = [f"{a} {b}" for a in SINGLE for b in SINGLE if a != b]
# text, paragraph, key word, number taken from it, answer, where the answer comes from
CASES = [
    ("BB00079", 17, "الرب", 0, "علي محمد", "The Báb speaks of himself"),
    ("BB00043", 4, "لله", 0, "ديان", "Catalogue’s recipient"),
    ("BB00614", 3, "الوحيد", 0, "يحيى", "Catalogue’s recipient, Azal"),
    ("BB00614", 3, "الوحيد", 0, "يحي", "The same name written with one Yá’ less"),
    ("BB00015", 92, "وحيد", 0, "يحي", "The commentary on Súrah 108 was written for Yaḥyá of Dáráb"),
    ("BB00003", 5173, "العظيم", 0, "شيخ علي", "‘Aẓím, if the question is his"),
    ("BB00003", 2567, "القيوم", 0, "يوسف", "BB00001 ¶1201 says that قيوم is the number of Joseph’s name"),
    ("BB00003", 4268, "بره", 0, "بره", "The same paragraph goes on to speak of the sheep. The letters themselves spell Persian lamb"),
    ("BB00003", 228, "الرحيم", 0, "", ""),
    ("BB00003", 5172, "الممتنع", 0, "", ""),
    ("BB00003", 4779, "قائم محبوب", 0, "", ""),
    ("BB00003", 2455, "الواحد", 0, "", ""),
    ("BB00005", 1579, "الراء", 0, "", ""),
    ("BB00015", 90, "رب", 0, "", ""),
    ("BB00044", 49, "رب", 0, "", ""),
    ("BB00014", 93, "الله اكبر", 14, "آمنة", "Named in the sentence"),
    ("BB00242", 9, "وتر", 4, "", ""),
    ("BH01285", 5, "النبيل", 0, "محمد", "Catalogue’s recipient, Mullá Muḥammad of Qá’in"),
    ("BH06472", 15, "النبيل", 0, "محمد", "Known use of Nabíl"),
    ("BH00008", 52, "سر", 0, "ادرنه", "Named in the sentence"),
]
rows = []
for pin, par, key, less, answer, source in CASES:
    values = sorted({abjad(key) - less, abjad(key.removeprefix("ال")) - less})
    fit = lambda names: [n for n in names if abjad(n) in values]
    single, pairs = fit(SINGLE), fit(PAIRS)
    rows.append(dict(text=pin, paragraph=par, key=key, less=less or "", values=" ".join(map(str, values)), answer=answer,
        answer_value=abjad(answer) if answer else "", agrees={True: "yes", False: "no"}[abjad(answer) in values] if answer else "open",
        source_of_answer=source, single_names_that_fit=len(single), which=" ".join(single), pairs_that_fit=len(pairs)))
with open(HERE / "people.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(SINGLE), "single names,", len(PAIRS), "ordered pairs")
for r in rows:
    print(*[r[k] for k in ("text", "paragraph", "key", "values", "answer", "answer_value", "agrees", "single_names_that_fit", "which", "pairs_that_fit")], sep=" | ")
