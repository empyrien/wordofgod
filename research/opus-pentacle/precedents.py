"""Do the same attributes frame 'all things' elsewhere? See precedents-plan.md.

Run with an inventory root, a directory containing two html files and Tanzil
Project (https://tanzil.net/) Simple Clean as qsimple.txt, three controls
directories and a fresh output directory. Local files only. No images needed.
"""
from collections import Counter, defaultdict
from itertools import groupby, permutations, product
from pathlib import Path
import argparse
import re
import sys

from orders import (BIDI, EDITIONS, HERE, ORDERS, STEMS, candidates, groups,
                    inclusion, keep_numbers, mark_list, other_texts, sections, txt)
sys.path.insert(0, str(HERE.parent / "points-and-direction"))
from sources import pack, commentary, devotional
from school import samples
from historical import older

KNOWN = ("امر", "علم", "قدرت")
NAME = dict(zip(KNOWN, "CKP"))
PREPS = set("علي فوق الي في عن تحت دون مع بين من".split())
POS = "هكي"
NUMBER = re.compile(r"[وف]?[بلك]?(?:ال)?عدد")
ATTACHED = re.compile(NUMBER.pattern + "((?:[وب]?كل)ش(?:ي[يئ]{0,2}ء?|ئ))")


def read_sources(args):
    for k, pin, fam, paras in other_texts(args.plates):
        yield k, pack(pin, ((n, " ".join(keep_numbers(t.translate(BIDI)))) for n,t in paras))
    for pin, fam, paras in inclusion.readings(args.collection):
        yield pin[:2], pack(pin, ((n, " ".join(keep_numbers(t.translate(BIDI)))) for n,t in paras))
    for stream in (commentary.make(args.collection), devotional(args.prayers)):
        for pin, rows in groupby(stream, key=lambda z:z[0]):
            yield pin[:2], pack(pin, ((n, s) for _,n,s in rows))
    for x in samples(args.school):
        yield x.author, x
    for x in older(args.history):
        yield x.key.split("v")[0], x


def source_sets(plates):
    rows = []
    targets = {}
    for name in EDITIONS:
        data = sections((plates / (name + ".html")).read_text(encoding="utf8"), name)
        for section, raw in data.items():
            addr = [a.split() for a in groups(raw, True)]
            for start in range(len(addr)-2):
                trio = addr[start:start+3]
                if not all(list(mark_list(a, True)) for a in trio):
                    continue
                last = tuple(a[-1] for a in trio)
                roots = tuple(t[:-1] for t in last)
                reason = []
                if not all(w.endswith("ه") for w in last):
                    reason.append("suffix")
                if min(map(len, roots)) < 2:
                    reason.append("short")
                if len(set(roots)) < 3:
                    reason.append("repeat")
                label = f"{name}{section:03}.{start+1}"
                rows.append([label, *last, " ".join(reason) if reason else "keep"])
                if not reason:
                    targets[label] = roots
    assert all(targets[f"{name}055.1"] == KNOWN for name in EDITIONS)
    return targets, rows


def spellings(keys, preps=False):
    """Explicit forms, no stemming. Keep possible ambiguous spellings."""
    table = defaultdict(set)
    for head in keys:
        for suffix in POS:
            for left in ("", "و", "ف"):
                for prep in (("", "ب", "ل") if preps else ("",)):
                    table[left + prep + head + suffix].add((head, suffix))
    return {k:sorted(v) for k, v in table.items()}


def occurrence(words, heads):
    terms = [(i, heads[w]) for i,w in enumerate(words) if w in heads]
    for j in range(len(terms)-2):
        (i, a), (m, b), (n, c) = terms[j:j+3]
        if n - i > 22:
            continue
        for t in product(a,b,c):
            if len({q[0] for q in t}) == 3:
                yield (i,m,n), "".join(NAME[r] for r,_ in t), "".join(s for _,s in t)


def marker_units(words, marks):
    """Reduce each marker to one unit and attach conjunctions for syntax only.

    Return the list of compact forms, original start and final indices for
    each unit, and the indices of all the markers in the new list.
    """
    ws, loc, at = [], [], []
    if len(marks) < 3:
        return ws, loc, at
    end = {i:j for i,j,_ in marks}
    i = 0
    while i < len(words):
        start = i
        while words[i] in ("و", "ف") and i < len(words)-1:
            i += 1
        if i in end:
            at.append(len(ws))
            i = end[i]
        ws.append("".join(words[start:i+1]))
        loc.append((start,i))
        i += 1
    assert len(at) == len(marks)
    return ws, loc, at


def shapes(units, at, heads, targets):
    """Two fixed head locations. Never allow a single token to fill two slots."""
    for j in range(len(at)-2):
        block = at[j:j+3]
        for mode, step in (("closing",1),("opening",-3)):
            idx = [m+step for m in block]
            if idx[0] < 0 or idx[-1] >= len(units):
                continue
            if mode == "opening" and any(units[m-1] not in PREPS for m in block):
                continue
            if not all(units[i] in heads for i in idx):
                continue
            for three in product(*(heads[units[i]] for i in idx)):
                suffixes = {s for _,s in three}
                roots = tuple(t for t,_ in three)
                if len(suffixes) != 1 or len(set(roots)) != 3:
                    continue
                for key, target in targets.items():
                    if set(roots) != set(target):
                        continue
                    order = "".join(str(target.index(t)+1) for t in roots)
                    yield j, key, mode, order, three[0][1], idx


def number_phrases(words, marks):
    loc = set()
    for i,j,_ in marks:
        if i and NUMBER.fullmatch(words[i-1]):
            loc.add((i-1, i))
    for i, w in enumerate(words):
        if "عدد" in w and ATTACHED.fullmatch(w):
            loc.add((i,i))
    return sorted(loc)


def trial():
    target = {"sample": KNOWN}
    heads = spellings(KNOWN)
    sentence = "امرك مستولي علي كل شيء و علمك نافذ فوق كلشيء وقدرتك مستطيلة علي كل شئ"
    closer = "يا من نفذ في كل شيء امره يا من لحق بكل شيء علمه يا من بلغت الي كل شيء قدرته"
    for test, expected in [
        (sentence, [("opening","123","ك")]),
        (sentence.replace("علمك","علمه"), []),
        (sentence.replace("فوق","من"), [("opening","123","ك")]),
        (sentence.replace("نافذ","الان نافذ"), []),
        (sentence.replace("امرك","قدرتك",1)
                 .replace("وقدرتك","وامرك"), [("opening","321","ك")]),
        (closer, [("closing","123","ه")]),
        (closer.replace("علمه","عليم"), []),
        (closer.replace("علمه","كله"), [])]:
        w = test.split()
        units, loc, at = marker_units(w, list(mark_list(w, True)))
        assert [(m,o,s) for j,k,m,o,s,ids in shapes(units, at, heads, target)] == expected
    w = "بعدد كل شيء وعددكلشيء بعددكل عددنا كل شيء".split()
    assert number_phrases(w, list(mark_list(w, True))) == [(0,1),(3,3)]
    assert list(occurrence("وبقدرتك وبعلمك بامره".split(), spellings(KNOWN,True))) == [
        ((0,1,2), "PKC", "ككه")]


class Results:
    def __init__(self, targets, contexts):
        self.targets = targets
        self.heads = spellings({t for terms in targets.values() for t in terms})
        self.freestanding = spellings(KNOWN, True)
        self.contexts = contexts
        self.groups = defaultdict(Counter)
        self.ordered = []
        self.syntax = []
        self.near = []
        self.numeric = []
        self.triple = []

    def work(self, group, x):
        w = x.w
        total = self.groups[group]
        total["texts"] += 1
        total["words"] += len(w)
        for positions, order, suffix in occurrence(w, self.freestanding):
            total[f"h-{order}"] += 1
            same = len(set(suffix)) == 1
            if same:
                total[f"s-{order}"] += 1
            first, last = positions[0], positions[-1]
            self.ordered.append([group,x.key,x.refs(positions),order,suffix,int(same),
                                 last-first, " ".join(w[t] for t in positions)])
            if self.contexts and same:
                print("heads",order,x.key,x.loc(first)," ".join(w[max(0,first-6):last+7]))
        marks = list(mark_list(w, True))
        total["markers"] += len(marks)
        if len(marks) < 3:
            return
        number = number_phrases(w, marks)
        units, loc, at = marker_units(w, marks)
        for j, key, mode, order, suffix, idx in shapes(units, at, self.heads, self.targets):
            raw = [loc[i][1] for i in idx]
            pts = [i for i,_,_ in marks[j:j+3]]
            a0 = min(pts[0], raw[0])
            a1 = max(marks[j+2][1], raw[2])
            row = [group, x.key, x.refs(pts), key, mode, order, suffix, x.refs(raw),
                   " ".join(units[t] for t in idx), pts[2]-pts[0]]
            self.syntax.append(row)
            if key == "sadaat055.1":
                total[f"{mode}-{order}"] += 1
            if self.contexts and key.startswith("sadaat"):
                print("shape",x.key,key,mode,order,x.loc(a0)," ".join(w[max(0,a0-16):a1+42]))
        for j in range(len(marks)-2):
            triple = marks[j:j+3]
            pts = [i for i,_,_ in triple]
            a, b, c = pts
            if c-a > 22:
                continue
            hits = candidates(w,x.at,triple,STEMS,4,False)
            total["triples"] += 1
            total["any"] += int(bool(hits))
            for order, choices in hits.items():
                total[order] += 1
                for ids in choices:
                    indices = [t-1 for t in ids]
                    self.near.append([group,x.key,x.refs(pts),order,x.refs(indices),
                                      " ".join(w[i] for i in indices)])
                if self.contexts:
                    print("order",x.key,x.loc(a),order," ".join(w[max(0,a-9):c+16]))
            before = [p for p,m in number if a-40 <= p and m < a]
            inside = [p for p,m in number if m in pts]
            same = [p for p,m in number if x.at[p][0]==x.at[a][0] and m not in pts]
            count = [bool(t) for t in (before, inside, same)]
            for key, bval in zip(("before","inside","same"),count):
                total[key] += bval
            self.triple.append([group,x.key,x.refs(pts),c-a," ".join(hits),*map(int,count)])
            if any(count):
                self.numeric.append([group,x.key,x.refs(pts),x.refs(before),x.refs(inside),x.refs(same)])
                if self.contexts:
                    print("number",x.key,x.loc(a)," ".join(w[max(0,a-42):c+5]))

    def finish(self,out):
        txt(self.syntax,out,"syntax-locations.csv",
            "group pin anchors source direction order suffix heads forms spread")
        txt(self.near,out,"orders-extended.csv",
            "group pin anchors order positions forms")
        txt(self.ordered,out,"free-heads.csv",
            "group pin locations order suffixes same spread forms")
        txt(self.numeric,out,"number-anchors.csv",
            "group pin anchors previous_40 part_of_three elsewhere_in_first_paragraph")
        txt(self.triple,out,"anchor-sets.csv",
            "group pin anchors spread orders previous_40 part_of_three same_paragraph")
        names = "texts words markers triples any CKP CPK KCP KPC PCK PKC before inside same"
        extra = [tag+"-"+order for tag in ("h","s") for order in ORDERS]
        shapes = [tag+"-"+"".join(o) for tag in ("opening","closing") for o in permutations("123")]
        names += " " + " ".join(extra+shapes)
        txt([[group]+[v[n] for n in names.split()] for group,v in sorted(self.groups.items())],
            out, "precedent-counts.csv", "group " + names)
        orders = ["".join(p) for p in permutations("123")]
        cells = Counter((group,key,mode,order) for group,_,_,key,mode,order,*rest in self.syntax)
        txt([[g,k,m,*[cells[g,k,m,o] for o in orders]]
             for g,k,m in product(sorted(self.groups),self.targets,("opening","closing"))],
            out,"other-patterns.csv","group source direction " + " ".join(orders))
        for name, n in (("BB",369),("BH",31)):
            assert self.groups[name]["triples"] >= n
        assert self.groups["BB"]["triples"] == 1492 and self.groups["BH"]["triples"] == 53
        assert self.groups["BB"]["CKP"] == 1 and self.groups["BB"]["any"] == 4
        assert self.groups["BH"]["any"] == 0
        assert self.groups["Q"]["texts"] == 114
        assert self.groups["IT"]["texts"] == 10 and self.groups["IT"]["words"] == 1171641
        assert sum(self.groups["ET0"+str(n)]["words"] for n in range(1,6)) == 16275290
        assert self.groups["SA"]["words"] == 1952797 and self.groups["SK"]["words"] == 2429979
        assert self.groups["BB"]["opening-123"] >= 1
        assert all(self.groups[k]["closing-123"] >= 1 for k in EDITIONS)


def main(a):
    trial()
    a.out.mkdir(parents=True,exist_ok=True)
    targets, flags = source_sets(a.plates)
    txt(flags, a.out, "invocation-sets.csv", "unit first second third status")
    results = Results(targets, a.contexts)
    current = None
    for group, x in read_sources(a):
        if current != group:
            print("Checking", group, file=sys.stderr,flush=True)
            current = group
        results.work(group, x)
    results.finish(a.out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("collection","plates","prayers","history","school","out"):
        parser.add_argument(key,type=Path)
    parser.add_argument("--contexts",action="store_true")
    main(parser.parse_args())
