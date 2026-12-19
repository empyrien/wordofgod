"""Checks made after the result was known. Usage: python3 after.py"""
import json
import random
from collections import Counter, defaultdict

import score as s


def main():
    rng = random.Random(s.SEED)
    places = [p for p in s.rows("places.csv") if p["kind"] == "bab"]
    src = [s.codes(f"sources-{i}.csv", "source_id") for i in (1, 2)]
    use = [s.codes(f"uses-{i}.csv", "use_id") for i in (1, 2)]
    keep = []
    for p in places:
        u = [c[p["use_id"]] for c in use]
        if all(x["quoted"] in "AU" and x["about"] != "N" for x in u):
            keep.append((p, [c[p["source_id"]] for c in src], u))
    # 1. places where all four readings settle the matter: who is spoken of in the source, and to whom he applies it
    table, settled, cases = defaultdict(Counter), [], []
    for p, a, u in keep:
        if a[0]["about"] == a[1]["about"] and a[0]["tone"] == a[1]["tone"] and u[0]["about"] == u[1]["about"]:
            table[a[0]["about"]][u[0]["about"]] += 1
            settled.append((p, a[0], u[0]["about"]))
    differ = [(p, a, b) for p, a, b in settled if a["tone"] != "0" and s.PREDICT[a["tone"]] != a["about"]]
    rule = sum(s.PREDICT[a["tone"]] == b for _, a, b in differ)
    plain = sum(a["about"] == b for _, a, b in differ)
    by = {}
    for code in "GBVKOXDE":
        d = [(a, b) for _, a, b in differ if a["about"] == code]
        if d:
            by[code] = dict(places=len(d), rule=sum(s.PREDICT[a["tone"]] == b for a, b in d), plain=sum(a["about"] == b for a, b in d))
    # 2. is the rule specific where it differs from the plain sense? Applications dealt among those places only
    uses = [b for _, _, b in differ]
    hits = 0
    for _ in range(s.DRAWS):
        rng.shuffle(uses)
        hits += sum(s.PREDICT[a["tone"]] == b for (_, a, _), b in zip(differ, uses)) >= rule
    # 3. a mixed prediction: the plain sense, except that words about God or the Báb himself go to the Manifestation
    mixed = sum((("D" if a["about"] in "GB" else a["about"]) == b) for _, a, b in settled)
    # 4. the wider form of the rule, against the plain sense
    wide = lambda a, b: b in ("DV" if a["tone"] == "+" else "E")
    w = [(wide(a, b), a["about"] == b) for _, a, b in settled if a["tone"] != "0"]
    # 5. the share whose referent does not change at all
    out = dict(settled=len(settled), source_to_use={k: dict(v) for k, v in table.items()}, differ=len(differ), rule_right=rule, plain_right=plain,
               by_source=by, specific_where_they_differ=(hits + 1) / (s.DRAWS + 1),
               all_settled=dict(plain=sum(a["about"] == b for _, a, b in settled), rule=sum(s.PREDICT.get(a["tone"]) == b for _, a, b in settled),
                                always_D=sum(b == "D" for _, _, b in settled), plain_but_God_and_Bab_to_D=mixed),
               wider=dict(wide_only=sum(x and not y for x, y in w), plain_only=sum(y and not x for x, y in w)),
               cases=[[p["use_id"], p["source_id"], p["pin"], p["paragraph"], p["source"], p["source_paragraph"], a["about"], a["tone"], b] for p, a, b in differ])
    (s.HERE / "after.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "cases"}, indent=1))
    for c in out["cases"]:
        print(*c)


if __name__ == "__main__":
    main()
