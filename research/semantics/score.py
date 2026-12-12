"""Resolve every answer from the pinned Arabic/Persian originals and score the two commits."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
from usage import HERE, SNAPSHOT, predict, records, normalize, paragraphs
from inventory import link

GROUPS = {
    "main": "B1 B2 B3 B6 H1",
    "servant": "B4 B5 S1 S2 S3 S4",
    "familiar": "H2 H3 H4",
    "worlds": "S5 S6 S7",
    "local": "S8",
    "new_letters": "R1 R2",
    "new_phrases": "R3",
}


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def forecasts(kind):
    out = {}
    for prefix in ("", "retry-"):
        for row in (HERE / (prefix + kind + ".txt")).read_text().splitlines():
            case, *cells = row.split()
            assert case not in out
            out[case] = [s.split("/") for s in cells]
            assert all(len(x) == 3 for x in out[case])
    return out


def rank(word, guesses):
    return next((i for i, g in enumerate(guesses, 1) if normalize(g) == normalize(word)), None)


def score(items):
    return dict(n=len(items), first=items.count(1), top3=sum(v is not None for v in items))


def pair_check(words, subjects):
    # Repeat allocation with zero-based subject indices. The item numbers start at 1.
    rng = Random(20261211)
    q = list(range(1, 29))
    rng.shuffle(q)
    halves = q[:14], q[14:]
    shifted = {i: j for h in halves for i, j in zip(h, h[1:] + h[:1])}
    rng.shuffle(q)
    pairs = load("paired.json")
    topics = subjects["subject"].split("are ")[1].rstrip(".").replace(" and air", ", air").split(", ")
    result = []
    for index, i in enumerate(q):
        entry = dict(item=i + 1, answer=words[i])
        for agent, half in zip("AB", halves):
            cell = pairs[agent][index]
            assert cell["item"] == i + 1 and cell["letter"] == subjects["letters"][i]
            j = i if i in half else shifted[i]
            assert cell["subject"] == topics[j]
            key = "true" if i in half else "displaced"
            entry[key] = dict(agent=agent, subject=cell["subject"], guess=cell["word"],
                              hit=normalize(cell["word"]) == normalize(words[i]))
        result.append(entry)

    def tally(cases):
        W = sum(x["true"]["hit"] and not x["displaced"]["hit"] for x in cases)
        L = sum(x["displaced"]["hit"] and not x["true"]["hit"] for x in cases)
        return dict(true=sum(x["true"]["hit"] for x in cases),
                    displaced=sum(x["displaced"]["hit"] for x in cases),
                    wins=W, losses=L, ties=len(cases)-W-L, n=len(cases))

    return dict(rows=sorted(result, key=lambda r: r["item"]), all=tally(result),
                without_uncertain=tally([x for x in result if x["item"] != 27]))


def evaluate(folder):
    targets = load("targets.json")
    cues = {**load("cues.json"), **load("retry-cues.json")}
    forecasts_by_arm = {kind: forecasts(kind) for kind in ("theme", "letters")}
    tests = [k for group in GROUPS.values() for k in group.split()]
    assert Counter(tests) == Counter(list(targets)) == Counter(list(cues))
    assert all(x.keys() == targets.keys() for x in forecasts_by_arm.values())
    pins = {v["pin"] for v in targets.values()}
    texts = {k: paragraphs(b) for k, m, b in records(folder) if k in pins}
    cases = {}
    for code in tests:
        r = targets[code]
        cue = cues[code]
        signs = cue["input"] if "input" in cue else list("".join(cue["letters"]).replace(" ", ""))
        n = len(signs)
        assert len(r["words"]) == len(r["index"]) == n
        assert all(len(f[code]) == n for f in forecasts_by_arm.values())
        ps = r["paragraph"] if isinstance(r["paragraph"], list) else [r["paragraph"]] * n
        assert len(ps) == n and r["pin"] in (cue.get("id") or cue["source"])
        rows = []
        for i, (word, pos, p) in enumerate(zip(r["words"], r["index"], ps)):
            para = texts[r["pin"]][p-1]
            token = normalize(para).split()[pos-1]
            assert token == normalize(word), (code, i, token, word)
            x = dict(input=signs[i], word=word, paragraph=p, position=pos,
                     sha256=sha256(para.encode()).hexdigest())
            for arm, f in forecasts_by_arm.items():
                x[arm] = dict(guesses=f[code][i], rank=rank(word, f[code][i]))
            rows.append(x)
        cases[code] = dict(pin=r["pin"], source=link(r["pin"], ps[0]), rows=rows)
    out = dict(commit=SNAPSHOT["commit"], cases=cases, groups={})
    for arm in forecasts_by_arm:
        for code, rec in cases.items():
            rec[arm] = score([x[arm]["rank"] for x in rec["rows"]])
        for name, codes in GROUPS.items():
            subset = [cases[i] for i in codes.split()]
            scores = [t[arm] for t in subset]
            values = score([x[arm]["rank"] for t in subset for x in t["rows"]])
            values["mean_reading_accuracy"] = sum(r["first"]/r["n"] for r in scores)/len(scores)
            values["complete"] = [i for i in codes.split() if cases[i][arm]["first"] == cases[i][arm]["n"]]
            out["groups"].setdefault(name, {})[arm] = values
        out.setdefault("S8_clear", {})[arm] = score([x[arm]["rank"] for j, x in
                enumerate(cases["S8"]["rows"], 1) if j not in (1, 27)])
    out["paired"] = pair_check(targets["S8"]["words"], cues["S8"])
    freq = predict(folder)
    assert freq == load("usage.json")
    out["usage"] = {}
    for scope in ("all", "prayer"):
        rr = [rank(word, [x for x, count in top]) for word, top in
              zip(targets["R1"]["words"], freq[scope])]
        out["usage"][scope] = dict(ranks=rr, **score(rr))
    # These comparisons were motivated by reading the answers. No credit in any score.
    t = normalize(texts["BB00344"][2]).split()
    out["after_reading"] = {
        "R2_later_positions": [len(t)-t[::-1].index(normalize(x["theme"]["guesses"][0]))
                               for x in cases["R2"]["rows"]],
        "B6_initials": "".join(normalize(x["word"]).removeprefix("ال")[0] for x in cases["B6"]["rows"]),
        "B6_input": "".join(cues["B6"]["letters"].split()),
    }
    return out


def table(result):
    s = ["# Arabic predictions and answers", "",
         "Each row preserves the original order. A bold word is a correct first choice. "
         "The other two choices follow in rank order. The comparison column used the same grammar "
         "without the subject summary. The source column gives paragraph and normalized word number.", "",
         "[Study](README.md) · [First forecasts](protocol.md) · [Second forecasts](retry.md) · [Full scores](results.json)"]
    cues = {**load("cues.json"), **load("retry-cues.json")}
    for code, t in result["cases"].items():
        cue = cues[code]
        s.extend(["", "## " + code + " · " + t["pin"], "", cue["subject"] + " " + cue["syntax"], "",
                  "| Input | With subject | Comparison | Answer | Source |",
                  "| --- | --- | --- | --- | --- |"])
        for r in t["rows"]:
            cols = [r["input"]]
            for arm in ("theme", "letters"):
                a,b,c = r[arm]["guesses"]
                if r[arm]["rank"] == 1:
                    a = "**" + a + "**"
                cols.append(" · ".join([a,b,c]))
            cols.extend([r["word"], "[¶{} · {}]({})".format(r["paragraph"],r["position"],
                         link(t["pin"],r["paragraph"]))])
            s.append("| " + " | ".join(cols) + " |")
    s.extend(["", "## S8 · Two additional forecasters", "",
              "Positions 2–29 share a suffix. Position 27 has an uncertain letter label. "
              "The two forecasters traded roles between the two sets of 14.", "",
              "| Place | Local subject | Guess | Displaced subject | Guess | Answer |",
              "| ---: | --- | --- | --- | --- | --- |"])
    for item in result["paired"]["rows"]:
        a, b = item["true"], item["displaced"]
        s.append("| {} | {} | {} | {} | {} | {} |".format(item["item"], a["subject"],
                 a["guess"], b["subject"], b["guess"], item["answer"]))
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    result = evaluate(Path(sys.argv[1]))
    output = {"results.json":json.dumps(result, ensure_ascii=False, indent=2)+"\n",
              "forecasts.md":table(result)}
    for name, text in output.items():
        if "--write" in sys.argv:
            (HERE/name).write_text(text, encoding="utf-8")
        else:
            assert (HERE/name).read_text(encoding="utf-8") == text, name
    for group, arms in result["groups"].items():
        print(group, {k: (v["first"], v["top3"], v["n"]) for k,v in arms.items()})
    print(result["paired"]["all"], result["usage"], result["after_reading"])
