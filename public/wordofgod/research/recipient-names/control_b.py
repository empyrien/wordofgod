"""Why control B failed: how often texts have enough separate letters, and the known case BH03402. Reads no word or paragraph stream."""
import json, sys
from collections import Counter
import common as c
folder = sys.argv[1]
marks = lambda words: "".join(w if len(w) == 1 and w != "و" else c.LETTERS.get(w, "") for w in words)
D = c.load(folder)
n = Counter(min(len(marks(d["words"])), 10) for d in D)
runs, names = Counter(), Counter()
for d in D:
    run = best = 0
    for w in d["words"]:
        run = run + 1 if marks([w]) else 0
        best = max(best, run)
    runs[min(best, 6)] += 1
raw = {p: r for p, _, r in c.inventory.records(c.Path(folder), "BH034")}["BH03402"]
known = marks(c.norm(raw.decode("utf-8-sig")).split())
every, called = c.letter_marks(c.normalize(raw.decode("utf-8-sig")).split())
recip = sum(1 for p, row, _ in c.inventory.records(c.Path(folder)) if p[:2] in ("BB", "BH")
            and any(w in c.LETTERS_ROMAN for w in c.re.findall(r"[a-z]+", row["Recipient"].lower().replace("-", " "))))
out = dict(texts=len(D), separate_letters_per_text={str(k): n[k] for k in sorted(n)}, longest_unbroken_run={str(k): runs[k] for k in sorted(runs)},
           recipients_given_by_letter_in_catalogue=recip, BH03402=dict(letters=known, mihdi_found="مهدي" in known, in_sample=any(d["pin"] == "BH03402" for d in D),
                         corrected_letters=every, corrected_called=called, corrected_mihdi_found="مهدي" in every or "مهدي" in called))
json.dump(out, open(c.HERE / "control-b.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
