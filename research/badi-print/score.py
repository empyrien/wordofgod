"""Compare the blind readings of the printed Kitáb-i-Badí' with the typed text (places.csv).

python3 score.py   -> writes result.json and prints the differences.
Normalisation (fixed in protocol.md): vowel marks, shadda, tatweel, punctuation,
quotation marks and footnote numbers are dropped; hamza seats become alif; Persian
and Arabic forms of kāf and yá', and alif maqṣúra, are made one; spaces and the
zero-width non-joiner are dropped, so that the joining of words is ignored.
Bracketed figures are kept, as editorial additions.
"""
import csv, json, re, difflib
from pathlib import Path

HERE = Path(__file__).parent
TARGETS = {"G1": ("A", "غريس"), "G2": ("B", "اجبناك"), "G3": ("B", "تسعة"),
           "G4": ("C", "واحد"), "G5": ("D", "المستغاث"), "G6": ("D", "واحد")}
# the word just before each target, used to find the target in a reading
BEFORE = {"G1": "عدد", "G2": "الذي", "G3": "عدد", "G4": "بعدد", "G5": "عدد", "G6": "عدد"}

def norm(s, keep_space=False):
    s = re.sub(r"[\u064B-\u0652\u0654\u0670\u0640]", "", s)
    s = s.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ک": "ك", "ی": "ي", "ى": "ي",
                                   "ۀ": "ه", "ؤ": "و", "ئ": "ي", "\u200c": " "}))
    s = re.sub(r"[\"«»:;,،.!؟?()\-–|]", " ", s)
    s = re.sub(r"[¹²³]", " ", s)                      # footnote calls as superscripts
    s = re.sub(r"(?<![\[\d۰-۹٠-٩])[۰-۹٠-٩](?![\d۰-۹٠-٩\]])", " ", s)  # single-digit footnote calls
    s = re.sub(r"\s+", " ", s).strip()
    return s if keep_space else s.replace(" ", "")


def target_form(reading, g):
    """The word after the typed word before the target, checked against its context."""
    words = norm(reading, keep_space=True).split()
    context = {  # a word that must stand near the target, so that the right occurrence is taken
        "G1": ("غريس", None), "G2": (None, "وعدناك"), "G3": (None, "القيوم"),
        "G4": ("واحد", None), "G5": ("المستغاث", None), "G6": (None, "بلور")}
    first, near = context[g]
    for i in range(len(words) - 1):
        w = words[i]
        if not (w == BEFORE[g] or (BEFORE[g] == "بعدد" and w == "عدد")):
            continue
        cand = words[i + 1]
        if first and not cand.startswith(first[:4]):
            continue
        if near and near not in " ".join(words[max(0, i - 4):i + 4]):
            continue
        return cand
    return None


def main():
    places = {r["kit"]: r for r in csv.DictReader(open(HERE / "places.csv", encoding="utf-8"))}
    R = json.load(open(HERE / "readings.json", encoding="utf-8"))
    out = {"targets": {}, "differences": {}}
    for g, (kit, typed) in TARGETS.items():
        forms = {k: target_form(v["stretch"], g) for k, v in R.items() if k[0] == kit}
        vals = [f for f in forms.values()]
        agreed = vals[0] if len(vals) == 2 and vals[0] == vals[1] and vals[0] else None
        out["targets"][g] = {"typed": typed, "readers": forms, "agreed": agreed,
                             "as_typed": agreed == norm(typed) if agreed else None}
    for kit, row in places.items():
        rs = [R[k]["stretch"] for k in sorted(R) if k[0] == kit]
        if len(rs) < 2:
            continue
        a, b, t = norm(rs[0]), norm(rs[1]), norm(row["typed_stretch"])
        agree = a == b
        sm = difflib.SequenceMatcher(None, t, a, autojunk=False)
        diffs = [(op, t[i1:i2], a[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        sm2 = difflib.SequenceMatcher(None, a, b, autojunk=False)
        rdiffs = [(op, a[i1:i2], b[j1:j2]) for op, i1, i2, j1, j2 in sm2.get_opcodes() if op != "equal"]
        out["differences"][kit] = {"readers_identical": agree, "reader_vs_reader": rdiffs,
                                   "typed_vs_reader1": diffs, "typed_letters": len(t)}
    json.dump(out, open(HERE / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
