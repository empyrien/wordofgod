"""Recover digit classes and candidate phrases in the original PI records."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fourteen"))
from counts import ABC, abjad, SNAPSHOT, records, normalize, paragraphs

DIGITS = re.compile(r"\d+")
THREE = re.compile(r"(?<!\d)\d{3}(?!\d)")
READINGS = {"152": {"بها", "بهاء"}, "669": {"بها الله", "بهاء الله"}}


BRACKETS = re.compile(r"\[[^\[\]]*\]")


def gaps(folder, clean=False):
    for pin, meta, raw in records(folder, "BH"):
        paras = paragraphs(raw)
        for i, line in enumerate(paras, 1):
            if not THREE.search(line):
                continue
            if clean:
                ranges = [m.span() for m in BRACKETS.finditer(line)]
                originals = [m.start() for m in THREE.finditer(line)]
                line = BRACKETS.sub(lambda m: re.sub(r"\D"," ",m.group()),line)
            pieces = re.split(r"(\d+)", line)
            n = 0
            for j in range(1, len(pieces), 2):
                if len(pieces[j]) != 3:
                    continue
                n += 1
                left = normalize(pieces[j-1]).split()
                right = normalize(pieces[j+1]).split()
                flags = {}
                if clean:
                    inside = any(a<=originals[n-1]<b for a,b in ranges)
                    flags["editorial"] = inside
                    if inside:
                        left = right = []
                yield dict(**flags, pin=pin, paragraph=i, occurrence=n, digits=str(int(pieces[j])).zfill(3),
                           left=left[-2:], right=right[:2], only_number=not normalize(line),
                           last_paragraph=i==len(paras))


def window(row, width):
    return tuple(row["left"][-width:]), tuple(row["right"][:width])


def partitions(codes, reverse):
    values, letters = defaultdict(set), defaultdict(set)
    for code in codes:
        for a, b in product((0, 1), repeat=2):
            cuts = [0] + [i for i, flag in [(1,a),(2,b)] if flag] + [3]
            parts = [code[i:j] for i,j in zip(cuts,cuts[1:])]
            if all(t[0] != "0" for t in parts):
                values[tuple(map(int, parts[::-1] if reverse else parts))].add(code)
        if "0" not in code:
            word = "".join(ABC[int(c)-1] for c in (code[::-1] if reverse else code))
            letters[word].add(code)
    return values, letters


class Support:
    def __init__(self):
        self.pins = set()
        self.n = 0
        self.first = None

    def add(self, pin, para, word):
        self.pins.add(pin)
        self.n += 1
        self.first = min(self.first or (pin,para,word), (pin,para,word))

    def summary(self):
        return dict(records=len(self.pins), occurrences=self.n, example=self.first)


def reference(folder, author, rows, clean=False):
    """Collect all code-compatible candidates. Cap unrestricted context counts at two."""
    codes = {t["digits"] for t in rows}
    encoders = {k:partitions(codes, k=="rtl") for k in ("rtl", "ltr")}
    starts = {seq[0] for vs, ls in encoders.values() for seq in vs}
    literals = {w for vs, ls in encoders.values() for w in ls}
    readings = {tuple(w.split()):c for c, forms in READINGS.items() for w in forms}
    contexts = {window(t,w) for t in rows for w in (1,2)} - {((),())}
    by_neighbor = defaultdict(set)
    for left,right in contexts:
        by_neighbor[(left[-1] if left else "",right[0] if right else "")].add((left,right))
    lefts = {l[-1] for l,r in contexts if l}
    rights = {r[0] for l,r in contexts if r}
    numbers = defaultdict(set)
    known = defaultdict(Support)
    both = defaultdict(lambda: defaultdict(Support))
    unfiltered = defaultdict(set)
    references = words_total = 0
    for pin, meta, raw in records(folder, author):
        if THREE.search(raw.decode("utf-8-sig")) or not paragraphs(raw):
            continue
        references += 1
        for para, text in enumerate(paragraphs(raw), 1):
            if clean:
                text = BRACKETS.sub(" ",text)
            for part in DIGITS.split(text):
                words = normalize(part).split()
                values = [abjad(w) for w in words]
                length = len(words)
                words_total += length
                for i,word in enumerate(words):
                    can_number = values[i] in starts or word in literals
                    can_class = word in ("بهاء","بها")
                    prev = words[i-1] if i else ""
                    left_ok = prev in lefts
                    for j in range(i+1, min(i+3, length)+1):
                        nxt = words[j] if j<length else ""
                        right_ok = nxt in rights
                        if not (left_ok or right_ok or can_number):
                            continue
                        pairs = set()
                        if can_number:
                            seq = tuple(values[i:j])
                            for direction, (vs, ls) in encoders.items():
                                for key in vs.get(seq, ()):
                                    pairs.add((direction,key))
                                if j==i+1:
                                    for key in ls.get(word, ()):
                                        pairs.add((direction,key))
                            for pair in pairs:
                                numbers[pair].add(" ".join(words[i:j]))
                        if not (left_ok or right_ok):
                            continue
                        possibilities = []
                        if left_ok:
                            possibilities.append((prev,""))
                        if right_ok:
                            possibilities.append(("",nxt))
                        if left_ok and right_ok:
                            possibilities.append((prev,nxt))
                        for key in possibilities:
                            for ctx in by_neighbor.get(key, ()):
                                if len(unfiltered[ctx])>=2 and not (can_class or pairs):
                                    continue
                                l,r = ctx
                                if l and (len(l)>i or tuple(words[i-len(l):i])!=l):
                                    continue
                                if r and tuple(words[j:j+len(r)])!=r:
                                    continue
                                seq = tuple(words[i:j])
                                if len(unfiltered[ctx])<2:
                                    unfiltered[ctx].add(seq)
                                if seq in readings:
                                    known[ctx,readings[seq]].add(pin,para,i+1)
                                for pair in pairs:
                                    both[ctx,pair][" ".join(seq)].add(pin,para,i+1)
    data = []
    for t in rows:
        out = {}
        ctx = window(t,1)
        support = {c:known[ctx,c].summary() for c in READINGS}
        out["neighbors"] = support
        best = max(t["records"] for t in support.values())
        winners = [k for k,v in support.items() if v["records"]==best]
        out["choice"] = winners[0] if len(winners)==1 else None
        for width in (1,2):
            ctx = window(t,width)
            level = dict(unrestricted_capped_at_two=len(unfiltered[ctx]))
            for direction in encoders:
                candidates = both[ctx,(direction,t["digits"])]
                level[direction] = {s:x.summary() for s,x in sorted(candidates.items())}
            out[str(width)] = level
        data.append(out)
    return dict(reference_records=references, reference_words=words_total,
                numbers={d:{k:sorted(numbers[d,k]) for k in sorted(codes)} for d in encoders}, data=data)


def score(rows, result, distinct=False):
    seen = set()
    summary = defaultdict(Counter)
    for t,x in zip(rows,result["data"]):
        code = t["digits"]
        ctx = window(t,1)
        if distinct and (code,ctx) in seen:
            continue
        seen.add((code,ctx))
        c = summary[code]
        c["n"] += 1
        c["empty_context"] += not any(ctx)
        c["only_number"] += t["only_number"]
        c["last_paragraph"] += t["last_paragraph"]
        c["choice_"+("tie" if not x["choice"] else "right" if x["choice"]==code else "wrong")] += 1
        for width, direction in product(("1","2"),("rtl","ltr")):
            candidates = x[width][direction]
            name = direction+width+"_"
            if len(candidates)==1:
                word, item = next(iter(candidates.items()))
                outcome = "other" if code not in READINGS else "right" if word in READINGS[code] else "wrong"
                c[name+outcome]+=1
                c[name+"multi_record"] += item["records"]>=2
                c[name+"context_alone_unique"] += x[width]["unrestricted_capped_at_two"]==1
            else:
                c[name+("multiple" if candidates else "empty")]+=1
        c["number_alone_unique"]+=len(result["numbers"]["rtl"][code])==1
        c["context_alone_unique"]+=x["1"]["unrestricted_capped_at_two"]==1
    return summary


def run(folder, clean=False):
    rows = sorted(gaps(folder,clean), key=lambda x:(x["pin"],x["paragraph"],x["occurrence"]))
    result = dict(commit=SNAPSHOT["commit"],locations=rows)
    for author in ("BH","BB"):
        x = reference(folder, author, rows, clean)
        x["score"] = score(rows,x)
        x["distinct"] = score(rows,x,True)
        result[author]=x
    return result


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--clean",action="store_true")
    args = p.parse_args()
    args.out.write_text(json.dumps(run(args.collection,args.clean), sort_keys=True, ensure_ascii=False,
                                   separators=(",",":"))+"\n", encoding="utf8")
