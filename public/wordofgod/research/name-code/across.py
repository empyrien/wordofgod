"""Names spelled by letters that are called one after another in the same text.

python3 across.py COLLECTION
"""
import csv, importlib.util, itertools, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
KNOWN = {"BH04809", "BH01614", "BH03402"}
TABLE = {n for n in X.K.TABLE.values() if len(n) >= 3}
BARE = {}
for n in TABLE:
    BARE.setdefault(X.bare(n), set()).add(n)
names = lambda row: sorted(n for n in BARE.get(X.bare(row), ()) if row == n or "ا" not in row[1:])
letter = lambda w: X.LETTER.get(w) if w not in ("ا", "يا", "را") else None


def called(w):
    """Blocks of letters, each called with «يا»."""
    i, out = 1, []
    while i < len(w):
        if w[i - 1] in ("يا", "ايها") and letter(w[i]):
            block = [letter(w[i])]
            j = i + 1
            while j + 1 < len(w) and w[j] in ("قبل", "بعد", "و"):
                x = w[j + 1]
                l = X.LETTER.get(x) or (x.startswith("و") and len(x) > 2 and X.LETTER.get(x[1:]))
                if not l or (w[j] == "و" and x in X.WORDS) or x == "را":
                    break
                block = [l] + block if w[j] == "بعد" else block + [l]
                j += 2
            out.append(block); i = j
        i += 1
    return out


rows = []
for pin, row, raw in X.K.inventory.records(Path(sys.argv[1])):
    if not pin.startswith("BH"):
        continue
    blocks = called(X.K.normalize(raw.decode("utf-8-sig")).split())
    s = "".join(k for k, _ in itertools.groupby(l for b in blocks for l in b))
    if len(s) < 3 or len(blocks) < 2:
        continue
    whole = names(s)
    if len(s) <= 8:
        orders = set(itertools.permutations(s))
        chance = sum(bool(names("".join(o))) for o in orders) / len(orders)
    else:
        chance = 0.0
    inside = sorted({n for a in range(len(s)) for b in range(a + 3, len(s) + 1) for n in names(s[a:b])})
    rows.append(dict(pin=pin, recipient=row["Recipient"], called=" ".join("".join(b) for b in blocks), row=s, spells=" ".join(whole), chance=round(chance, 5), contains=" ".join(inside), known=int(pin in KNOWN)))
test = [r for r in rows if not r["known"]]
hits = sum(bool(r["spells"]) for r in test)
out = dict(texts_with_enough_letters=len(rows), tested=len(test), spelled=hits, expected=round(sum(r["chance"] for r in test), 3), p=X.poisson_binomial([r["chance"] for r in test], hits),
           known_cases={r["pin"]: r["spells"] for r in rows if r["known"]}, texts_whose_letters_could_spell_a_name=sum(r["chance"] > 0 for r in test))
(HERE / "across.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with open(HERE / "across.csv", "w", newline="", encoding="utf-8") as f:
    c = csv.DictWriter(f, rows[0], lineterminator="\n"); c.writeheader(); c.writerows(rows)
print(json.dumps(out, ensure_ascii=False, indent=1))
for r in rows:
    if r["spells"] or r["contains"] or r["chance"]: print(r)
