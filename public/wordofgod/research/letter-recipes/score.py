"""Score the readers' agreed ties between letters and elements against the rule and the older table.

python3 score.py            reads reader-1.json … reader-4.json and key.json, writes ties.csv and result.json
"""
import csv, itertools, json, sys
from fractions import Fraction
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import LETTER_NAMES, normalize
ORDER = ["fire", "air", "water", "earth"]
ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
TABLE = {c: ORDER[i % 4] for i, c in enumerate(ABJAD)}
NAMES = dict(zip(LETTER_NAMES, "ابتثجحخدذرززسشصضطظعغفقكلمنهوي"))
DEVELOPMENT = {("BB00003", n) for n in range(226, 233)}


def letter(item):
    t = normalize(item).replace(" ", "").replace("ة", "ه")
    if len(t) == 1:
        return t
    t = t.removeprefix("ال") if t != "الف" else t
    return NAMES.get(t) or NAMES.get(t + "ء")


def written(whole):
    t = normalize(whole or "").replace(" ", "").replace("ة", "ه")
    if len(t) == 4:
        return t
    t = t.removeprefix("ال")
    return t if len(t) == 4 else None


def fits(word, ties):
    """Can each letter be given its own place in the word where the rule has that element?"""
    return all(word[ORDER.index(e)] == c for c, e in ties)


def chance(word, ties):
    letters = [c for c, _ in ties]
    ways = list(itertools.permutations(ORDER, len(letters)))
    return Fraction(sum(fits(word, list(zip(letters, w))) for w in ways), len(ways))


def load(a, b):
    """Ties that both readers give, by passage: (letter, element) with the whole word if either names one."""
    def index(name):
        out = {}
        for e in json.loads((HERE / name).read_text(encoding="utf-8")):
            for t in e["ties"]:
                if t["kind"] == "letter" and letter(t["item"]):
                    out.setdefault((e["id"], written(e["whole"])), []).append((letter(t["item"]), t["element"]))
        return out
    x, y = index(a), index(b)
    return {k: [t for t in dict.fromkeys(x[k]) if t in y[k]] for k in x if k in y}


def upper(ps, k):
    dist = [Fraction(1)]
    for p in ps:
        dist = [(dist[i] if i < len(dist) else 0) * (1 - p) + (dist[i - 1] * p if i else 0) for i in range(len(dist) + 1)]
    return float(sum(dist[k:]))


def main():
    key = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
    agreed = {**load("reader-1.json", "reader-2.json"), **load("reader-3.json", "reader-4.json")}
    rows, seen = [], set()
    for (code, word), ties in sorted(agreed.items(), key=lambda kv: (key[kv[0][0]], kv[0][1] or "")):
        pin, par = key[code].split("-")
        if not ties:
            continue
        dev = (pin, int(par)) in DEVELOPMENT
        ok = word is not None and len(ties) >= 2
        scored = ok and not dev and (pin, word) not in seen
        if scored:
            seen.add((pin, word))
        rows.append(dict(text=pin, paragraph=par, word=word or "", ties=" ".join(f"{c}={e}" for c, e in ties), letters=len(ties),
            rule=sum(word[ORDER.index(e)] == c for c, e in ties) if ok else "", table=sum(TABLE[c] == e for c, e in ties),
            hit=("yes" if fits(word, ties) else "no") if ok else "", chance=str(chance(word, ties)) if ok else "",
            use="development" if dev else "scored" if scored else "not eligible or repeated"))
    if rows:
        with open(HERE / "ties.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
    result = {}
    for name, start in (("both", "B"), ("Bab", "BB"), ("Bahaullah", "BH")):
        s = [r for r in rows if r["use"] == "scored" and r["text"].startswith(start)]
        hits = sum(r["hit"] == "yes" for r in s)
        plus, minus = sum(r["rule"] > r["table"] for r in s), sum(r["rule"] < r["table"] for r in s)
        n = plus + minus
        result[name] = dict(passages=len(s), texts=len({r["text"] for r in s}), hits=hits,
            p_order=upper([Fraction(r["chance"]) for r in s], hits) if s else None,
            rule_better=plus, table_better=minus, p_position=sum(comb(n, i) for i in range(plus, n + 1)) / 2 ** n if n else None)
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(*r.values(), sep=" | ")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
