"""Do letter rules draw the answer’s terms out of the parable? Usage: python3 parable.py COLLECTION"""
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

TERMS = ["بهاء", "واو", "ستة", "الف"]
VAL = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
FOLD = str.maketrans({"ؤ": "و", "ئ": "ي", "ء": None, "ى": "ي", "ة": "ه", "ک": "ك", "ی": "ي"})
norm = lambda t: inventory.normalize(t).translate(FOLD).split()
value = lambda w: sum(VAL.get(c, 0) for c in w)
# The number of بهاء is 8 or, with the hamza counted, 9. ستة may end in ه (5) or ت (400).
NUMBERS = {"بهاء": {8, 9}, "واو": {13}, "ستة": {465, 860}, "الف": {111}}


def fits(words):
    a, z = "".join(w[0] for w in words), "".join(w[-1] for w in words)
    streams = {"first": a, "first, backwards": a[::-1], "last": z, "last, backwards": z[::-1]}
    out = {}
    for t in TERMS:
        k = norm(t)[0]
        how = [n for n, s in streams.items() if k in s] + [f"number {w}" for w in words if value(w) in NUMBERS[t]]
        if how:
            out[t] = how
    return out


def main():
    folder = Path(sys.argv[1])
    book = [w for _, _, raw in inventory.records(folder, "BB00002") for p in inventory.paragraphs(raw) for w in norm(p)]
    start = " ".join(norm("فاضرب علی اهل المدينة ضرباً علی المثلين"))
    k = next(i for i in range(len(book)) if " ".join(book[i:i + 7]) == start) - 2  # “O solace of the eye” is typed as two words
    end = " ".join(norm("قد کان حول النّار محموداً"))
    e = next(i for i in range(k, len(book)) if " ".join(book[i:i + 5]) == end) + 5
    n = e - k
    target = fits(book[k:e])
    starts = [*range(k - n, -1, -n), *range(e, len(book) - n + 1, n)]
    scores = [len(fits(book[i:i + n])) for i in starts]
    hit = sum(s >= len(target) for s in scores)
    res = {"words": n, "parable": " ".join(book[k:e]), "fits": target, "score": len(target), "controls": len(scores),
           "mean_control_score": round(sum(scores) / len(scores), 2), "at_least_as_high": hit,
           "p": round((hit + 1) / (len(scores) + 1), 4),
           "control_scores": {str(s): scores.count(s) for s in range(5)}}
    (HERE / "parable.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
