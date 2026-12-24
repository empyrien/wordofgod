"""Score the sample of Qur’an verses (addendum 3). Usage: python3 score_quran.py"""
import csv, json, sys
from collections import Counter
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
from score import RULE, PLAIN, kappa


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def fisher(a, n, b, m):
    k = a + b
    return sum(comb(n, i) * comb(m, k - i) for i in range(a, min(n, k) + 1)) / comb(n + m, k)


place, split = read("places-quran.csv"), read("split-quran.csv")
t1, t2, e1, e2 = (read(f"{n}.csv") for n in ("terms-quran-1", "terms-quran-2", "meanings-quran-1", "meanings-quran-2"))
ids = sorted(t1)
term = {i: t1[i]["code"] for i in ids if t1[i]["code"] == t2[i]["code"]}
both = {i: e1[i]["code"] if e1[i]["code"] == e2[i]["code"] else "" for i in ids}
at = lambda i: place[i[:4]]


def block(sel, also=()):
    """`also`: codes that count as right for G besides M."""
    gd, g, x = [[i for i in sel if term.get(i, "-") in c] for c in ("GD", "G", "X")]
    def right(i, code):
        want = {code} | (set(also) if code == "M" else set())
        return sum(e[i]["code"] in want for e in (e1, e2)) / 2
    r, q = [right(i, RULE[term[i]]) for i in gd], [right(i, PLAIN[term[i]]) for i in gd]
    a, b = sum(u > v for u, v in zip(r, q)), sum(v > u for u, v in zip(r, q))
    sign = sum(comb(a + b, k) for k in range(a, a + b + 1)) / 2 ** (a + b)
    ok = {"M", *also}
    m, n = sum(both[i] in ok for i in g), sum(both[i] in ok for i in x)
    fish = fisher(m, len(g), n, len(x)) if g and x else 1
    lo, hi = sorted((sign, fish))
    return {"explanations": len(sel), "texts": len({at(i)["text"] for i in sel}), "coded G or D": len(gd), "only the rule right": a, "only the plain reading right": b,
            "sign p": round(sign, 5), "G terms explained as " + "/".join(sorted(ok)): f"{m} of {len(g)}", "X terms explained so": f"{n} of {len(x)}", "Fisher p": round(fish, 5),
            "adjusted p, smaller and larger": [round(min(1, 2 * lo), 5), round(max(min(1, 2 * lo), hi), 5)]}


no_iqan = [i for i in ids if at(i)["text"] != "BH00002"]
first = {}
for i in ids:
    if term.get(i, "-") in "GD": first.setdefault(at(i)["text"], i)
out = {"term coding, agreement and kappa": kappa([t1[i]["code"] for i in ids], [t2[i]["code"] for i in ids]),
       "meaning coding, agreement and kappa": kappa([e1[i]["code"] for i in ids], [e2[i]["code"] for i in ids]),
       "term codes agreed": dict(Counter(term.values())), "test": block(ids), "without the Íqán": block(no_iqan),
       "one G or D term per text": block(list(first.values()) + [i for i in ids if term.get(i) == "X"]),
       "lenient, A also right for G": block(ids, "A"), "lenient, without the Íqán": block(no_iqan, "A"),
       "meanings by term code, both readers agreed": {c: dict(Counter(both[i] or "readers differ" for i in ids if term.get(i) == c)) for c in "GDWPBUX"}}
(HERE / "result-quran.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with (HERE / "tested-quran.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["id", "text", "paragraph", "verse", "term", "explanation", "term reader 1", "term reader 2", "meaning reader 1", "meaning reader 2", "link"])
    for i in ids:
        w.writerow([i, at(i)["text"], at(i)["paragraph"], at(i)["verse"], split[i]["term"], split[i]["explanation"], t1[i]["code"], t2[i]["code"], e1[i]["code"], e2[i]["code"], at(i)["link"]])
print(json.dumps(out, ensure_ascii=False, indent=1))
