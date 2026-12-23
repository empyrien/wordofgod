"""Fifty-five 'all things' phrases? See fifty-five-plan.md.

Locations in the OpenITI readings use the trailing volume and page,
then the word within the normalized page, from one. The prayer body
starts at the first يا in the opening list, through the tenth invocation
of section 100. Do not include the directions, introduction or final refrain.
"""
import argparse
from collections import Counter,defaultdict
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import json
import re

import precedents  # set the paths for historical and sources
from orders import HERE, BIDI, EDITIONS, MARK2, groups, mark_list, sections, txt
from historical import PAGE
from sources import inv

OPENING = re.compile(r"يا الله يا رحما?ن يا رحيم يا كريم يا مقيم")
END = "يا حافظا لا يغفل"
CUE = "يا من نفذ في كل"
SPEC = {"IT07":("order-clues/prayer-sources.json","prayers",0,247,260),
        "ET05":("points-and-direction/earlier.json","history",91,384,397)}


def legacy(work, group):
    source, folder, volume, first, last = SPEC[group]
    meta = json.loads((HERE.parent / source).read_text(encoding="utf8"))[group]
    path = work / folder / meta["url"].split("/")[-1]
    data = path.read_bytes()
    assert sha256(data).hexdigest() == meta["sha256"]
    s = data.decode("utf8").split("#META#Header#End#",1)[1]
    n = 0
    pages = {}
    for m in PAGE.finditer(s):
        v, p = m.groups()
        if v.isdigit() and int(v) == volume and first <= int(p) <= last:
            assert int(p) not in pages
            pages[int(p)] = inv.normalize(s[n:m.start()]).split()
        n = m.end()
    assert sorted(pages)==list(range(first,last+1))
    words, loc = [], []
    for p in sorted(pages):
        words.extend(pages[p])
        loc.extend(f"{volume}.{p}.{i+1}" for i in range(len(pages[p])))
    s = " ".join(words)
    assert s.count(CUE) == s.count(END) == 1
    a, = OPENING.finditer(s)
    left, right = len(s[:a.start()].split()), len(s[:s.index(END) + len(END)].split())
    return words[left:right], loc[left:right]


def phrase(w):
    if MARK2.fullmatch(w):
        return "كل"
    if w in ("شئ","شيء","شي"):
        return "شيء"
    return w


def shape_key(text,i,j):
    # Two neighboring non-conjunction words. Normalize obvious variants for
    # comparing *locations only*, without changing the number of markers.
    def bare(w):
        if w.startswith("و") and len(w)>2:
            w=w[1:]
        return w.replace("ة","ه")
    left = [bare(t) for t in text[max(0,i-3):i] if t!="و"]
    right = [bare(t) for t in text[j+1:j+4] if t!="و"]
    return " ".join([left[-1] if left else "-", "…", right[0] if right else "-"])


def body(raw,supplied=False):
    words, loc, by_address = [], [], {}
    for n, sec in raw.items():
        addresses = groups(sec, direction=True, supplied=supplied)
        for k,addr in enumerate(addresses,1):
            a = ["يا"]+addr.split()
            by_address[n,k] = a
            words.extend(a)
            loc.extend(f"{n}.{k}.{p+1}" for p in range(len(a)))
    return words,loc,by_address


def pairs(invocations):
    for folded in [False, True]:
        at=defaultdict(list)
        for (n,k), a in invocations.items():
            if folded:
                a=[phrase(w) for w in a]
            for i in range(len(a)-1):
                at[a[i]+" "+a[i+1]].append((n,k,i+1))
        for key,pts in sorted(at.items()):
            counts=Counter(p[0] for p in pts)
            largest=max(counts.values())
            sections_at_max=sorted(k for k,v in counts.items() if v==largest)
            yield {"form":"joined_prefixes" if folded else "as_written","pair":key,"occurrences":len(pts),
                   "invocations":len({(s,n) for s,n,_ in pts}),"sections":len(counts),"maximum":largest,
                   "where":sections_at_max,"ties":len(sections_at_max),"same":int(len(pts) in sections_at_max)}


def pair_statistics(items):
    out={}
    for profile, lines in groupby(items, key=lambda r:r["form"]):
        rows=list(lines)
        frequent=[r for r in rows if r["occurrences"]>=3]
        possible=[r for r in frequent if r["occurrences"]<=100]
        out[profile]={
            "pairs":len(rows), "at_least_three":len(frequent), "three_through_hundred":len(possible),
            "eligible_totals":dict(sorted(Counter(r["occurrences"] for r in possible).items())),
            "peak_sections":dict(sorted(Counter(s for r in possible for s in r["where"]).items())),
            "totals_of_55":[r["pair"] for r in rows if r["occurrences"]==55],
            "in_55_invocations":[r["pair"] for r in rows if r["invocations"]==55],
            "in_55_sections":[r["pair"] for r in rows if r["sections"]==55],
            "at_least_three_with_section_equal_to_count":sum(r["same"] for r in possible),
            "of_these_untied":sum(r["same"] and r["ties"]==1 for r in possible)}
    return out


def inspect(text,loc,modern=False):
    headings = " ".join(text)
    assert headings.count(CUE)==1
    offset=len(headings[:headings.index(CUE)].split())
    places = list(mark_list(text,True))
    triple = [i for i,(p,_,_) in enumerate(places,1) if offset<p<=offset+20][:3]
    assert len(triple)==3
    target=["امره","علمه","قدرته"]
    assert [text[places[q-1][1]+1] for q in triple]==target
    cues = []
    before = [0]
    for t in text:
        before.append(before[-1]+int(t=="يا"))
    for i,(p,j,form) in enumerate(places,1):
        cues.append([i,loc[p],before[p],form,shape_key(text,p,j)])
    status=dict(tokens=len(text),first=loc[0],last=loc[-1],count_ya=text.count("يا"),
                initial=len(list(mark_list(text,False))),expanded=len(places),
                shapes=dict(sorted(Counter(form for p,j,form in places).items())),
                section_55=triple,before=triple[0]-1,after=len(places)-triple[-1],
                target=triple==[27,28,29],distance=triple[1]-(len(places)+1)/2,
                literal_28=loc[places[27][0]])
    if modern:
        c=Counter(int(loc[p].split(".")[0]) for p,_,_ in places)
        status.update(section_counts=dict(sorted(c.items())),
                      invocations=len({tuple(loc[p].split(".")[:2]) for p,_,_ in places}))
    return status,cues


def check_spacing(words):
    # Direct string search can match a longer word in Persian. Treat as a
    # diagnostic only. Also count singular "thing" separately from "all".
    body=" ".join(words)
    literal=body.replace(" ","")
    return {"singular":sum(t in ("شئ","شي","شيء") for t in words),
            "spacing_free":len(re.findall("كل(?:شيء?|شئ)",literal)),
            "plural":body.count("اشياء")}


def main(work,out):
    out.mkdir(parents=True,exist_ok=True)
    markers, control, report, current=[],[],{},{}
    for name in EDITIONS:
        raw=sections((work/"plates"/(name+".html")).read_text(encoding="utf8"),name)
        w,loc,addresses=body(raw)
        rows=list(pairs(addresses))
        report[name],cue=inspect(w,loc,True)
        report[name].update(check_spacing(w))
        report[name]["pairs"]=pair_statistics(rows)
        report[name]["invocation_counts_with_supplied"]=inspect(*body(raw,True)[:2],True)[0]
        rawtext=" ".join(raw.values()).translate(BIDI)
        report[name]["all_printed_markers"]=len(list(mark_list(inv.normalize(rawtext).split(),True)))
        current[name]=cue
        markers.extend([[name]+p for p in cue])
        for r in rows:
            all_word=r["pair"].split()[0]
            interesting=(r["occurrences"]==55 or r["invocations"]==55 or r["sections"]==55 or
                         MARK2.fullmatch(all_word) or r["occurrences"]>=3 and r["same"])
            if interesting:
                control.append([name,*[r[k] for k in ("form","pair","occurrences","invocations","sections","maximum")],
                                " ".join(map(str,r["where"])),r["ties"],r["same"]])
    for name in SPEC:
        w,loc=legacy(work,name)
        report[name],cue=inspect(w,loc)
        report[name].update(check_spacing(w))
        current[name]=cue
        markers.extend([[name]+p for p in cue])
    for name,cue in current.items():
        a, b = [t[-1] for t in current[EDITIONS[0]]], [t[-1] for t in cue]
        # These differences prompt examination. They do not change section labels.
        report[name]["differing_flanks"] = [
            [tag, list(range(i+1,j+1)), list(range(k+1,l+1))]
            for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag!="equal"]
    txt(markers,out,"prayer-markers.csv","text rank location cues_before spelling context")
    txt(control,out,"pair-comparisons.csv","text form pair occurrences addresses sections peak at_peak ties same")
    (out/"fifty-five.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n",
                                      encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    main(a.work,a.out)
