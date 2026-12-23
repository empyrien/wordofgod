"""All stated center and letter checks, with one-based positions.

Run from the root using Python 3.9+.
python3 -B research/opus-pentacle/center.py .work/collection .work/center
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import importlib.util
import json
import sys

from mim import inclusion, normalize, txt

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "letter_examples", HERE.parent / "letter-meanings" / "extract.py")
names = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names)
assert len(names.NAMES) == 28
MARKERS = "اول اولي ثاني ثان اخر اخير دوم نخست".split()
CENTER = "مركز"
MIM = "ميم"
NAME = "محمد"


def variants():
    """Keep homographs. In particle-heavy Persian many matches will be false."""
    heads = defaultdict(set)
    for letter, forms in names.NAMES.items():
        for w in forms.split():
            heads[letter].update((w, w.rstrip("ء")))
    result = {}
    for letter, forms in heads.items():
        for start, article, w, end in product(
                ("", "و", "ف"), ("", "ال"), forms,
                ("", "ي", "ه", "ها", "هما", "ك", "نا", "كم", "هم", "هن", "ش", "م", "شان")):
            stems = [w]
            if end and w.endswith("ء"):
                stems += [w[:-1]+s for s in "ئو"]
            for stem in stems:
                key = start+article+stem+end
                if key in result and result[key] != letter:
                    raise ValueError("Conflicting spelling: "+key)
                result[key] = letter
    return result


FORMS = variants()


def groups(nums):
    """Number of connected components of overlapping 30-word neighborhoods."""
    return sum(n == 0 or p - nums[n-1] >= 30 for n, p in enumerate(nums))


def pos(indices):
    return " ".join(str(i+1) for i in indices)


def close(a, b, ms, qs):
    """Pairs within 6. List every name and ordinal compatible with both."""
    lo, hi = min(a,b), max(a,b)
    m = [i for i in ms if hi - 29 <= i <= lo + 29]
    q = [i for i in qs if hi - 29 <= i <= lo + 29]
    joint = [(x,y) for x,y in product(m,q) if max(hi,x,y)-min(lo,x,y) < 30]
    return m, q, joint


def audit(pin, label, paras, tally, links, opportunities, contexts):
    words, starts = [], []
    for p, raw in paras:
        line = normalize(raw).split()
        words.extend(line)
        starts.extend((p, n+1) for n in range(len(line)))
    tally["records"] += 1
    tally["words"] += len(words)
    centers = [i for i, w in enumerate(words) if CENTER in w]
    common = [i for i,w in enumerate(words) if MIM in w or w == "م"]
    ms = [i for i,w in enumerate(words) if NAME in w]
    qs = [i for i,w in enumerate(words) if any(t in w for t in MARKERS)]
    tally["centers"] += len(centers)
    tally["wide_mim"] += len(common)
    tally["names"] += len(ms)
    tally["ordinal_fragments"] += len(qs)
    tally.update("tokens_"+FORMS[w] for w in words if w in FORMS)
    for a in centers:
        for b in range(max(a-6, 0), min(len(words), a+7)):
            w = words[b]
            if a == b or (w not in FORMS and b not in common):
                continue
            letter = FORMS.get(w, "-")
            mode = ("name" if letter != "-" else "broad")
            m, q, joint = close(a, b, ms, qs)
            hits = " ".join(f"{i+1}/{j+1}" for i,j in joint)
            links.append([pin, label, a+1, *starts[a], words[a], b+1, *starts[b],
                          w, mode, letter, int(b in common), pos(m), pos(q), hits])
            if contexts:
                print(pin, starts[a][0], a+1, w, "both" if hits else "-",
                      " ".join(words[max(0,a-9):a+11]))
    for i in common:
        _, _, triples = close(i, i, ms, qs)
        if not triples:
            continue
        near = [a for a in centers if 0 < abs(a-i) <= 6 and any(
            max(i, a, n, q)-min(i, a, n, q) < 30 for n,q in triples)]
        opportunities.append([pin, label, i+1, *starts[i], words[i],
                              int(FORMS.get(words[i]) == "م"),
                              " ".join(f"{n+1}/{q+1}" for n,q in triples), pos(near)])


def details(items):
    positions = defaultdict(set)
    for pin, label, index, *_ in items:
        positions[pin].add(index)
    return dict(pairs_or_tokens=len(items), positions=sum(map(len,positions.values())),
                records=len(positions), families=len({r[1] for r in items}),
                local_groups=sum(groups(sorted(nums)) for nums in positions.values()))


def summary(tally, links, opp):
    ordinary = [r for r in links if r[10] == "name"]
    broad = [r for r in links if r[12]]
    narrow = [r for r in ordinary if r[11] == "م"]
    return dict(totals=tally, by_letter=Counter(r[11] for r in ordinary),
                all_letters=details(ordinary), strict_mim=details(narrow),
                wide_mim=details(broad), by_letter_with_name_and_ordinal=Counter(
                    r[11] for r in ordinary if r[-1]),
                any_letter_joint=details([r for r in ordinary if r[-1]]),
                wide_mim_joint=details([r for r in broad if r[-1]]),
                strict_opportunities=details([r for r in opp if r[6]]),
                wide_opportunities=details(opp),
                strict_opportunities_without_center=details([r for r in opp if r[6] and not r[-1]]),
                wide_opportunities_without_center=details([r for r in opp if not r[-1]]))

def check():
    assert len(names.NAMES) == 28 and FORMS["ميمه"] == "م"
    assert FORMS["حائه"] == "ح" and FORMS["والهاء"] == "ه"
    assert not FORMS.get("م") and "م" not in FORMS
    assert close(7, 9, [0], [30])[2] == []
    assert close(7, 9, [0], [29])[2] == [(0,29)]
    assert groups([1, 6, 30, 60]) == 2
    a,b = [],[]
    audit("BB", "BB", [(1, "محمد والميم"), (2,"الاخر مركز يحيى")], Counter(), a,b,False)
    assert len(a)==1 and a[0][2:5] == [4,2,2] and a[0][-1]=="1/3"
    assert len(b)==1 and b[0][-1]=="4"
    a,b = [],[]
    audit("BH", "X", [(1, "محمد والحميم الاول "+"و "*6+"مركز")], Counter(), a,b,False)
    assert not a and len(b)==1 and not b[0][-1] and not b[0][6]


def run(base, folder, contexts):
    folder.mkdir(exist_ok=True, parents=True)
    counts = {"BB": Counter(), "BH": Counter()}
    links, opp = [], []
    for pin, label, paras in inclusion.readings(base):
        audit(pin, label, paras, counts[pin[:2]], links, opp, contexts)
    assert sum(v["records"] for v in counts.values()) == 12312
    links.sort()
    opp.sort()
    txt(links, folder, "center-pairs.csv",
        "pin family center paragraph offset term letter_index letter_paragraph "
        "letter_offset spelling method letter wide_mim names ordinals name_ordinal_pairs")
    txt(opp, folder, "mim-opportunities.csv",
        "pin family mim paragraph offset term strict name_ordinal_pairs centers")
    results = {a:summary(v, [r for r in links if r[0].startswith(a)],
                         [r for r in opp if r[0].startswith(a)])
               for a,v in counts.items()}
    out = json.dumps(results, ensure_ascii=False, sort_keys=True, indent=2)
    (folder/"center.json").write_text(out+"\n",encoding="utf8")
    print(sha256(out.encode()).hexdigest(),len(links),len(opp))


if __name__ == "__main__":
    check()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--contexts",action="store_true")
    cfg = parser.parse_args()
    run(cfg.base, cfg.folder, cfg.contexts)
