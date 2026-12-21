"""Count continuations of the exact prefix and variants without free completion."""

from pathlib import Path
import json, re, sys
from collections import defaultdict, Counter
from stage import read
from positions import val
from inventory import catalog

PREFIX = "لا اله الا هو و ان عليا قبل"
EXACT = re.compile(r"(?<!\w)" + PREFIX + r" (\w+)")
FLEX = re.compile(r"(?<!\w)لا اله الا هو(?: ال\w+){0,2} و ?ان (?:ال)?عليا? قبل (\w+)")
SHORT = re.compile(r"(?<!\w)عليا قبل (\w+)")
SLOTS = re.compile(r"(?<!\w)لا اله الا هو(?: ال\w+){0,2} و ?ان ((?:\w+ ){1,6})")
TITLE = re.compile(r"(?<!\w)حروف (?:ال)?(?:ثلا?ث[ةه]? قبل رباع|سبع[ةه]?)\b")
BOTH = re.compile(r"(?<!\w)علي ?محمد(?!\w).{0,120}?(?<!\w)حسين (?:و ?)?علي(?!\w)")


def test(folder, files, proof=None):
    ep = {
        k: int(row["Title"].split()[2])
        for k, row in catalog(folder).items()
        if k.startswith("BB") and row["Title"].startswith("Kitab al-Vahid ")
    }
    contexts = {
        k: {"number": ep[k], "formula": [], "designation": []}
        for k in sorted(ep, key=ep.__getitem__)
    }
    out = defaultdict(lambda: {l: Counter() for l in ["strict", "flex", "short"]})
    exact_hits = []
    joint = []
    for cache in files:
        for k, i, t in read(cache):
            a = k[:2]
            if "علي" in t and "حسين" in t and BOTH.search(t):
                joint.append([k, i])
            if k in ep:
                for m in SLOTS.finditer(t):
                    if proof:
                        print("formula", k, i, m[1], file=proof)
                    contexts[k]["formula"].append([i, m[1].split()[:3]])
                for m in TITLE.finditer(t):
                    contexts[k]["designation"].append([i, m[0]])
            if "علي" not in t or "قبل" not in t:
                continue
            for label, rule in [("strict", EXACT), ("flex", FLEX), ("short", SHORT)]:
                for m in rule.finditer(t):
                    out[a][label][m[1]] += 1
                    if label == "strict":
                        exact_hits.append([k, i, 1 + t.count(" ", 0, m.start()), m[1]])
                    if proof and label != "short":
                        print(label, k, i, t[max(m.start() - 10, 0) : m.end() + 25], file=proof)
    return dict(
        prefix=PREFIX,
        continuations=out,
        exact_hits=exact_hits,
        letters=contexts,
        ordered_names_in_120_chars=joint,
        comparison={
            s: val(s.replace(" ", ""))
            for s in ["هو", "يا", "اي", "ها", "علي", "العلي", "محمد", "نبيل", "باب", "كهف"]
        },
    )


if __name__ == "__main__":
    proof = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
    result = test(Path(sys.argv[1]), sys.argv[2:4], proof)
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    for k, v in result["continuations"].items():
        print(k, {lab: (sum(c.values()), c.most_common(5)) for lab, c in v.items()})
    print("ordered names", len(result["ordered_names_in_120_chars"]))
