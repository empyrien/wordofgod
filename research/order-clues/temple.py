"""The Temple address in the inventory and the Reference Library.

Run with a joined BB/BH cache and the two summ*.xhtml files. Locations
identify paragraphs in the XML and not visual lines of an edition.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations, groupby, permutations
from math import isqrt
from pathlib import Path
import re, json, sys
from xml.etree import ElementTree as ET

from stage import read
from circle_text import conjunctions
from official_openings import joined
from number_lookup import write
from positions import val

NOUNS = "عين سمع لسان رجل صدر فؤاد".split()
EXPECTED = [17, 18, 19, 20, 21, 31, 36, 61, 64, 67, 72, 81]
ORDER = "AABBBAABBBAA"
LETTER = ("هاء", "ياء", "كاف", "لام")
BASE = ("هذا", "الهيكل")
O = re.compile(r"\bO (?:[^!.,;?\s]+\s+){0,8}Temple\b")
SOURCES = json.loads(Path(__file__).with_name("temple-sources.json").read_text(encoding="utf-8"))


def official(path, ar):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == SOURCES[int(not ar)]["sha256"]
    previous = ""
    for i, p in enumerate(p for p in ET.fromstring(data).iter() if p.tag.endswith("}p")):
        text = "".join(p.itertext()).strip()
        ids = [u.get("id") for u in p.iter() if u.get("class") == "sf"]
        tag = re.match(r"^(\d+)\s+", text)
        numbered = bool(tag and (22 <= i <= 578 if ar else 20 <= i <= 301))
        loc = {"p_index": i, "ids": ids, "number": int(tag.group(1)) if numbered else None}
        # Arabic XHTML ¶238 has "۲۳۸" in the number block but "۲" inline.
        # Use the separate number block for every numbered Arabic paragraph.
        if numbered and ar:
            if int(previous) != loc["number"]:
                loc["inline_number"] = loc["number"]
            loc["number"] = int(previous)
        previous = text
        yield loc, text


def vocatives(lines, detail):
    out = {
        k: []
        for k in [
            "exact",
            "wider",
            "other_haikal",
            "other_haikal_direct",
            "initial_in_ya",
            "letters",
            "at_distance",
            "attached",
        ]
    }
    merged = []
    refs = []
    for loc, w in lines:
        if not w:
            continue
        if w[:2] == ("ان", "يا"):
            out["initial_in_ya"].append(dict(**loc, words=w[:5]))
            if len(w) > 2 and w[2] in LETTER:
                out["letters"].append(dict(**loc, name=w[2], context=w[2:7]))
        refs.extend([(loc, i + 1) for i in range(len(w))])
        merged.extend(w)
        for i, tok in enumerate(w):
            if tok not in ("يا", "ويا", "فيا"):
                continue
            prefix = bool(i and tok == "يا" and w[i - 1] == "ان")
            for j in range(i + 1, min(i + 8, len(w))):
                rec = dict(**loc, ya=i + 1, pre_in=prefix, form=tok, gap=w[i + 1 : j])
                if w[j : j + 2] == BASE:
                    out["wider"].append(rec)
                    if prefix and j - i <= 2:
                        out["exact"].append(rec)
                    if tok != "يا":
                        out["attached"].append(rec)
                if w[j] in ("هيكل", "الهيكل") and w[j - 1] != "هذا":
                    x = dict(**rec, noun=w[j], next=w[j + 1 : j + 2])
                    out["other_haikal"].append(x)
                    if j == i + 1:
                        out["other_haikal_direct"].append(x)
                    else:
                        out["at_distance"].append(x)
    # Check boundary sensitivity separately, retaining every possible larger gap.
    cross = []
    for i, tok in enumerate(merged):
        if tok != "يا" or not i or merged[i - 1] != "ان":
            continue
        for j in range(i + 1, min(i + 8, len(merged) - 1)):
            if tuple(merged[j : j + 2]) == BASE and refs[j + 1][0] != refs[i - 1][0]:
                cross.append([refs[i - 1], refs[j + 1], j - i - 1])
    out["crossing"] = cross
    out["order"] = "".join("B" if x["gap"] else "A" for x in out["exact"])
    out["insertions"] = [x["gap"][0] for x in out["exact"] if x["gap"]]
    out["counts"] = {k: len(v) for k, v in out.items() if isinstance(v, list)}
    out["ya_initial_after_in"] = sum(x["ya"] == 2 for x in out["exact"])
    if not detail:
        out.pop("initial_in_ya")
    return out


def metric(seq):
    r = [(a, len(list(g))) for a, g in groupby(seq)]
    return {
        "runs": len(r),
        "B_pair": [n for t, n in r if t == "B"] == [3, 3],
        "A_ends": seq[0] == seq[-1] == "A",
        "two_A_each_end": seq.startswith("AA") and seq.endswith("AA"),
        "palindrome": seq == seq[::-1],
        "period5": seq[5:] == seq[:-5],
        "target": seq == ORDER,
    }


def orders():
    rows = []
    for z in combinations(range(12), 6):
        rows.append(metric("".join("B" if i in z else "A" for i in range(12))))
    assert sum(x["target"] for x in rows) == 1
    out = {}
    for label, sub in [
        ("six_each", rows),
        ("five_runs", [q for q in rows if q["runs"] == 5]),
        ("A_ends", [q for q in rows if q["A_ends"]]),
        ("five_runs_and_A_ends", [q for q in rows if q["runs"] == 5 and q["A_ends"]]),
        ("two_B_triples", [q for q in rows if q["B_pair"]]),
        ("two_B_triples_and_A_ends", [q for q in rows if q["B_pair"] and q["A_ends"]]),
        ("two_A_at_each_end", [q for q in rows if q["two_A_each_end"]]),
        (
            "two_B_triples_and_two_A_at_each_end",
            [q for q in rows if q["B_pair"] and q["two_A_each_end"]],
        ),
    ]:
        out[label] = dict(
            n=len(sub), **{k: sum(q[k] for q in sub) for k in ["target", "period5", "palindrome"]}
        )
    return out


def triple(seq):
    w = [len(s.split()) for s in seq]
    n = [len(s.replace(" ", "")) for s in seq]
    v = [val(s.replace(" ", "")) for s in seq]
    assert len(seq) == 6 and min(v) > 0
    a, b = sum(v[:3]), sum(v[3:])
    predicates = dict(
        first_square=isqrt(a) ** 2 == a,
        second_square=isqrt(b) ** 2 == b,
        double_square=isqrt(a) ** 2 == a and isqrt(b) ** 2 == b,
        either_square=isqrt(a) ** 2 == a or isqrt(b) ** 2 == b,
    )
    for name, ls in [("words", w), ("letters", n)]:
        predicates[name + "_equal"] = ls[:3] == ls[3:]
        predicates[name + "_equal_totals"] = sum(ls[:3]) == sum(ls[3:])
        predicates[name + "_last_longer"] = max(ls[:2]) < ls[2] and max(ls[3:5]) < ls[5]
        predicates[name + "_equal_earlier_last_longer"] = (
            ls[0] == ls[1] < ls[2] and ls[3] == ls[4] < ls[5]
        )
        predicates[name + "_same_and_last_longer"] = (
            predicates[name + "_equal"] and predicates[name + "_last_longer"]
        )
    predicates["first_square_and_letter_lengths"] = (
        predicates["first_square"] and predicates["letters_same_and_last_longer"]
    )
    return dict(words=w, letters=n, values=v, sums=[a, b], events=predicates)


def all_six(seq):
    ref = triple(seq)
    counts = Counter()
    for chosen in permutations(seq):
        t = triple(chosen)
        counts.update(t["events"])
        counts["same_lengths_as_observed"] += int(t["letters"] == ref["letters"])
        counts["same_sums_in_order"] += int(t["sums"] == ref["sums"])
        counts["orders"] += 1
    assert counts["orders"] == 720
    return dict(observed=ref, counts=dict(counts))


def run(cache, arabic, english):
    ar = list(official(arabic, True))
    en = list(official(english, False))
    for group in [ar, en]:
        assert [loc["number"] for loc, _ in group if loc["number"]] == list(range(1, 277))

    def parse(p):
        return [(loc, joined(t)) for loc, t in p]

    inventory = [
        ({"number": p}, tuple(conjunctions(raw).split()))
        for k, p, raw in read(cache)
        if k == "BH00007"
    ]
    work = parse([(loc, t) for loc, t in ar if loc["number"]])
    summary = {
        "inventory": vocatives(inventory, True),
        "work": vocatives(work, True),
        "collection": vocatives(parse(ar), False),
    }
    for name, key in [("inventory", 2), ("work", 0)]:
        q = summary[name]
        assert (
            [row["number"] - key for row in q["exact"]] == EXPECTED
            and q["order"] == ORDER
            and q["insertions"] == NOUNS
        )
        actions = [w[:6] for loc, w in (inventory if key else work) if loc["number"] == 31 + key]
        assert len(actions) == 1
        summary[name]["hand"] = actions[0]
    english_hits = [
        dict(**loc, offset=m.start() + 1, form=m.group()) for loc, t in en for m in O.finditer(t)
    ]
    return dict(
        **summary,
        english=english_hits,
        english_forms=Counter(q["form"] for q in english_hits),
        binary_orders=orders(),
        six_orders=all_six(NOUNS),
    )


if __name__ == "__main__":
    write(run(*sys.argv[1:-1]), sys.argv[-1])
