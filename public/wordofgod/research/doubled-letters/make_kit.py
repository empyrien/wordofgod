"""Write the readers' kit from votes.csv and named.csv. Usage: python3 make_kit.py COLLECTION

The kit gives each place and the question, without the hypothesis or the two values.
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

SPAN = 45


def passage(text, word, number):
    import re, unicodedata
    text = "".join(c for c in unicodedata.normalize("NFKC", text) if not unicodedata.category(c).startswith("M"))
    text = re.sub(r"\d+", lambda m: str(int(m.group())), text)
    words = text.split()
    plain = [inventory.normalize(w) for w in words]
    nums = [i for i, w in enumerate(words) if str(number) in w]
    at = ([i for i, w in enumerate(plain) if word in w and any(abs(i - j) <= 10 for j in nums)] + [i for i, w in enumerate(plain) if w == word] + nums + [i for i, w in enumerate(plain) if w == word]
          + [i for i, w in enumerate(plain) if word in w] + [len(words) // 2])
    i = at[0]
    return " ".join(words[max(0, i - SPAN):i + SPAN])


def main(folder):
    votes = list(csv.DictReader(open(HERE / "votes.csv", encoding="utf-8")))
    named = list(csv.DictReader(open(HERE / "named.csv", encoding="utf-8")))
    want = {(r["pin"], int(r["paragraph"])) for r in votes}
    texts = {}
    for pin, _, raw in inventory.records(folder):
        if any(p == pin for p, _ in want):
            for k, t in enumerate(inventory.paragraphs(raw), 1):
                if (pin, k) in want:
                    texts[pin, k] = t
    items, key = [], {}
    for n, r in enumerate(votes, 1):
        iid = f"V{n:02d}"
        key[iid] = dict(kind="vote", **{k: r[k] for k in ("sample", "author", "stem", "number", "form", "pin", "paragraph")})
        items.append(f"### {iid}\nWord: {r['word']}  Number: {r['number']}\n\n{passage(texts[r['pin'], int(r['paragraph'])], r['word'], r['number'])}\n")
    for n, r in enumerate(named, 1):
        iid = f"N{n:03d}"
        key[iid] = dict(kind="named", **{k: r[k] for k in ("author", "pin", "paragraph", "word")})
        items.append(f"### {iid}\nWord: {r['word']}\n\n{r['context']}\n")
    (HERE / "reader-items.md").write_text("\n".join(items), encoding="utf-8")
    (HERE / "reader-key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(votes), "votes,", len(named), "named places")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
