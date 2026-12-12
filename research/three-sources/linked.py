"""Finite checks of the table and disconnected letters, plus a follow-up concordance."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import sys
from paired_trial import save
from forecast import load_keys
from keys import ABC, abjad, feasible, initial, paragraphs, normalize, records, split, lang, encode

SET14 = set("المصركهيعطسحقن")
MNEMONIC = "صراط علي حق نمسكه"
EXAMPLE = "علي ما نحب"


def table(w, key):
    cue = key["cue"]
    assert cue == "حطش" and key["value"] == 2041
    totals = (2041, 2041 + abjad("هو"))
    letters = set(cue)
    orders = ["".join(p) for p in permutations(cue)]
    initial_letters = [initial(t) for t in w]
    values = [abjad(t) for t in w]
    output = dict(length=len(w), unvalued=[i+1 for i,v in enumerate(values) if v is None])
    channels = ["letters", *orders]
    fields = ["all", *channels] + [str(v) + s for v in totals for s in [""] + channels]
    counts = {mode:Counter() for mode in ("relaxed","strict")}
    distinct = {mode:defaultdict(set) for mode in counts}
    examples = []
    for a,j,k in combinations(range(len(w)-2), 3):
        b,c = j+1,k+2
        tokens = w[a],w[b],w[c]
        flat = "".join(tokens)
        strict = 8 <= len(flat) <= 12 and len(flat) == len(set(flat))
        terms = values[a], values[b], values[c]
        v = sum(terms) if None not in terms else None
        has = letters <= set(flat)
        init = initial_letters[a]+initial_letters[b]+initial_letters[c]
        checks = (["letters"] if has else []) + ([init] if init in orders else [])
        passed = ["all"] + checks
        if v in totals:
            passed += [str(v)+s for s in [""] + checks]
            if strict or has:
                examples.append(dict(positions=[a+1,b+1,c+1], words=tokens,
                                     value=v, strict=strict, letters=has, initials=init))
        for mode in (("relaxed", "strict") if strict else ("relaxed",)):
            for name in passed:
                counts[mode][name] += 1
                if name != "all":
                    distinct[mode][name].add(tokens)
    for mode in counts:
        output[mode] = {s:dict(paths=counts[mode][s], readings=len(distinct[mode][s]))
                        for s in fields if s != "all"}
        output[mode]["paths_checked"] = counts[mode]["all"]
    output["strict_totals_or_relaxed_joint"] = examples
    return output


def four(words):
    target = abjad("المتكبر")
    cue = set("ماق")
    assert target == abjad("".join(SET14)) == 693 and set(MNEMONIC.replace(" ","")) == SET14
    assert len(SET14) == len(MNEMONIC.replace(" ","")) == 14
    bits = {c:1<<i for i,c in enumerate(ABC)}
    hits = []
    counts = Counter()
    groups = {k:set() for k in ("value","letters","full")}
    sizes = []
    for start in range(0,len(words),95):
        block = words[start:start+95]
        sizes.append(len(block))
        allowed = [(i, sum(bits[c] for c in w), abjad(w), len(w)) for i,w in enumerate(block)
                   if set(w) <= bits.keys() and len(w) == len(set(w))]
        def visit(j, path, used, value, length):
            if len(path) == 4:
                if length != 14:
                    return
                counts["length_only"] += 1
                if value != target:
                    return
                tokens = tuple(block[i] for i in path)
                bag = set("".join(tokens))
                hits.append(dict(positions=[start+i+1 for i in path], words=tokens))
                for key, ok in (("value", True), ("letters", cue <= bag), ("full", bag == SET14)):
                    if ok:
                        counts[key] += 1
                        groups[key].add(tokens)
                return
            for idx in range(j,len(allowed)):
                i, mask, v, size = allowed[idx]
                if (path and i < path[-1]+2) or used & mask or length+size > 11+len(path):
                    continue
                visit(idx+1, path+(i,), used|mask, value+v, length+size)
        visit(0, (), 0, 0, 0)
    return dict(words=len(words), sizes=sizes, before_value=counts["length_only"],
                stages={k:dict(paths=counts[k], readings=len(g)) for k,g in groups.items()}, hits=hits)


def follow(pin, w, output):
    # Descriptive only. The group used to fit pair weights cannot be a blind validation set.
    group = "training" if split(pin) == 0 else "tested"
    if "نحب" in w:
        for i in range(len(w)-2):
            if w[i:i+3] == EXAMPLE.split():
                output["consecutive"].append([pin,i+1])
    if "السميع" not in w:
        return
    j = w.index("السميع")+1
    if j+190 > len(w) or lang(w[j:j+95]) == "-" or lang(w[j:j+95]) != lang(w[j+95:j+190]):
        return
    marker = tuple(w[j:j+190])
    if marker in output[group]:
        return
    sides = []
    for start in (j, j+95):
        t = w[start:start+95]
        i = 0
        for token in EXAMPLE.split():
            if token not in t[i:]:
                break
            i = t.index(token,i)+2
        else:
            sides.append(start+1)
    output[group][marker] = [pin, sides]


def evaluate(folder):
    key = load_keys()["table"]
    tab, special = {}, {}
    output = dict(consecutive=[], training={}, tested={})
    for pin,_,raw in records(folder,"BB"):
        if pin == "BB00008":
            s = normalize(paragraphs(raw)[254])
            assert "الاولي المشية والثانية الارادة والثالثة القدر" in s and MNEMONIC in s
        if pin == "BB00005":
            assert all("المتكبر" in normalize(paragraphs(raw)[i-1]) for i in [1421,1530])
    for pin,_,raw in sorted(records(folder,"BH"), key=lambda r:r[0]):
        ps = paragraphs(raw)
        w = normalize(" ".join(ps)).split()
        if pin == "BH00018":
            tab = {i:table(normalize(ps[i-1]).split(),key) for i in (86,87,88)}
        if pin == "BH00020":
            special = four(w)
        follow(pin,w,output)
    for group in ("training","tested"):
        output[group] = dict(opportunities=len(output[group]),
                             hits=[r for r in output[group].values() if r[1]])
    assert tab and special
    return dict(table=tab, feasible={v:feasible(v,key["cue"]) for v in (2041,2052)},
                disconnected=special, follow_up=output)


if __name__ == "__main__":
    result = evaluate(Path(sys.argv[1]))
    save("linked.json", encode(result))
    print(result["table"][88]["strict_totals_or_relaxed_joint"])
    print(result["disconnected"]["before_value"], result["disconnected"]["stages"])
    print(len(result["follow_up"]["consecutive"]), str(result["follow_up"])[:500])
