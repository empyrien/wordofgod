"""What was noticed after the readings: words whose letters are given to the elements, and the names that go with each element.

python3 after.py COLLECTION   writes words.csv and after.json and checks that each quoted phrase is in the typed text
"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
from score import ORDER, TABLE, normalize
F, A, W, E = ORDER
# word, where, stage, letters in written order with the elements the text gives them, phrases to find
WORDS = [
    ("واحد", "BB00003", "229", "development", [("و", F), ("ا", A), ("ح", W), ("د", E)], ["عنصر النار ستة و الهواء واحدة و الماء ثمانیة و التراب اربعة"]),
    ("رحيم", "BB00003", "206 228", "development, Rá’ found later", [("ر", F), ("ي", W), ("م", E)], ["خذ عدد الراه من عنصر النار", "جزء الترابیة عدد المیم بعد ما اخذت عنصر الماء عدد الیاء"]),
    ("محمد", "BB00014", "54 56 57", "noticed afterwards", [("م", F), ("ح", A), ("د", E)], ["دل بأنه في ركن عنصر النار", "في رتبة عنصر الهوآء وجب  في الحكمة أن يكون حرف الحآء", "حرف  الدال لظهور سر حرف التآء في رتبة التراب"]),
    ("انا", "BB00007", "49", "noticed afterwards", [("ا", F), ("ن", A), ("ا", W)], ["من الألف نار الإبداع ثمّ من النّون هوآء الاختراع ثمّ من الظّاهر الألف مآء الإنشآء", "حرف الغيب لعنصر التّراب"]),
    ("كن", "BB00022", "64", "noticed afterwards", [("ك", F), ("ك", A), ("ن", W), ("ن", E)], ["الكاف مركبة من النار و الهواء", "والنون من الماء و التراب"]),
]
NAMES = [  # text, paragraph, names of fire, air, water, earth
    ("BB00421", "1", ["القابض", "الحى", "الحق", "المميت"]),
    ("BB00065", "22", ["القابض", "الحىّ", "المحيى", "المميت"]),
    ("BB00022", "61", ["", "الحي", "المحيی", "المميت"]),
]


def in_order(word, ties):
    """The elements follow the letters. A word of two letters gives each letter two neighbouring elements."""
    if len(word) == 2:
        return ties == [(word[0], F), (word[0], A), (word[1], W), (word[1], E)]
    at = -1
    for c, e in ties:
        if ORDER.index(e) <= at or word[ORDER.index(e)] != c:
            return False
        at = ORDER.index(e)
    return True


def main():
    texts = {}
    for pin, _, raw in inventory.records(Path(sys.argv[1]), "BB"):
        if pin in {w[1] for w in WORDS} | {n[0] for n in NAMES}:
            texts[pin] = inventory.paragraphs(raw)
    rows = []
    for word, pin, pars, stage, ties, phrases in WORDS:
        joined = normalize(" ".join(texts[pin][int(p) - 1] for p in pars.split()))
        for p in phrases:
            assert normalize(p) in joined, (pin, p)
        rows.append(dict(word=word, text=pin, paragraphs=pars, stage=stage, ties=" ".join(f"{c}={e}" for c, e in ties),
                         in_order="yes" if in_order(word, ties) else "no", letters=len(ties),
                         agree_with_table=sum(TABLE[c] == e for c, e in ties)))
    for pin, par, names in NAMES:
        joined = normalize(texts[pin][int(par) - 1])
        assert all(normalize(n) in joined for n in names if n), pin
    with open(HERE / "words.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
    given = {}
    for _, pin, _, _, ties, _ in WORDS:
        for c, e in ties:
            given.setdefault(c, set()).add(e)
    later = [r for r in rows if r["stage"] == "noticed afterwards"]
    out = dict(words=len(rows), in_order=sum(r["in_order"] == "yes" for r in rows),
               noticed_afterwards=len(later), noticed_in_order=sum(r["in_order"] == "yes" for r in later),
               letters_with_more_than_one_element={c: sorted(v, key=ORDER.index) for c, v in given.items() if len(v) > 1},
               ties=sum(r["letters"] for r in rows), ties_that_agree_with_table=sum(r["agree_with_table"] for r in rows),
               names={p: dict(zip(ORDER, n)) for p, _, n in NAMES})
    (HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(*r.values(), sep=" | ")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
