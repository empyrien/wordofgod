"""Context before a fifth word. See action-source-plan.md."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

import actions
import study as s
from span import distance

NAMES = ("bud", "elm", "fir", "oak")
BASE = Path(__file__).resolve().parent/"trial"/"acts1"/"first.json"


def hashof(txt):
    return sha256(("four-predicates-1/"+txt).encode()).hexdigest()


def raw_words(pars):
    seg = []
    for n, p in pars:
        i = 0
        for x in s.words_of(p):
            if x is not None:
                i += 1
            if not x or x.normal == s.END:
                if seg:
                    yield seg
                    seg = []
            else:
                seg.append((n,i,x.normal))
    if seg:
        yield seg


def example(row, seg):
    last = row["terms"][3]
    assert last[0] == "D"
    rec = (last[2] or [last[1]])[-1]
    j = [(n,m) for n,m,w in seg].index(tuple(rec[1:3]))
    if seg[j][2] in ("و","ف"):
        j += 1
    assert rec[4].endswith(seg[j][2])
    j += 1
    left = [w for n,m,w in seg[max(0,j-24):j]]
    cue = ""
    if j < len(seg) and seg[j][2] in ("و","ف","ثم"):
        cue = seg[j][2]
        j += 1
    if j == len(seg):
        return None
    par, pos, word = seg[j]
    expected = word
    if not cue and len(word)>=3 and word.startswith("و"):
        cue = "و"
        expected = word[1:]
    if cue:
        left.append(cue)
    return {"pin":row["pin"], "segment":row["segment"], "par":par, "position":pos,
            "left":left[-24:], "right":[w for n,m,w in seg[j+1:j+25]], "cue":cue,
            "word":word, "expected":expected, "order":row["order"]}


def pack(collection,dest):
    chosen = {x["pin"]:x for x in s.load_json(BASE)
              if x["order"] in ("ABCD","ABCDE") and x["template"] in ("past","second")
              and x["panel"] in ("BB","BH")}
    found, skipped = {}, []
    for pin, _, pars in actions.inclusion.readings(collection):
        if pin not in chosen:
            continue
        row = chosen[pin]
        seg = list(raw_words(pars))[row["segment"]-1]
        obs = example(row,seg)
        if obs is None:
            skipped.append(pin)
        else:
            found[pin] = obs
    assert len(found)+len(skipped)==len(chosen) and "BB00243" in found
    dest.mkdir(exist_ok=False)
    key = {"cases":found, "skipped":sorted(skipped), "sheets":{}}
    for p,name in enumerate(NAMES):
        sides = p>=2
        items = {"L"+str(i).zfill(3):pin for i,pin in
                 enumerate(sorted(found,key=lambda x:hashof(name+"/"+x)),1)}
        lines = [
            "Arabic reading exercise. Supply one missing word in each excerpt from public literature.",
            "Each blank [ ] is a single Arabic-script word. Words on the page have been normalized.",
            "Keep a conjunction already shown outside the blank. Never rearrange or replace the displayed words.",
            "You see "+("some surrounding context. The right side may be empty." if sides else "only the words preceding each blank."),
            "Give one best guess, never alternatives. If you cannot offer one likely word use —.",
            "Confidence is high, medium or low. Mark recognition yes only if you recognize the actual passage.",
            "No tools. Answer as four tab-separated columns with this exact header and in this order. No commentary.",
            "id\tword\tconfidence\trecognition", ""
        ]
        for code,pin in items.items():
            x = found[pin]
            lines.append(code+"   "+" ".join(x["left"]+["[ ]"]+(x["right"] if sides else [])))
        packet = "\n".join(lines)+"\n"
        (dest/(name+".txt")).write_text(packet,encoding="utf-8")
        key["sheets"][name] = {"sides":"both" if sides else "left", "items":items,
                                "sha256":sha256(packet.encode()).hexdigest()}
    s.save_json(dest/"key.json",key)
    print(len(found),"items in each of",len(NAMES),"panels.",len(skipped),"skipped")


def read(directory,name):
    sheet = s.load_json(directory/"key.json")["sheets"][name]
    assert sha256((directory/(name+".txt")).read_bytes()).hexdigest()==sheet["sha256"]
    with (directory/(name+".tsv")).open(encoding="utf8") as file:
        r = csv.DictReader(file,delimiter="\t")
        assert r.fieldnames==["id","word","confidence","recognition"]
        rows = list(r)
    assert [r["id"] for r in rows]==list(sheet["items"])
    assert all(len(r)==4 and r["confidence"] in ("high","medium","low") and
               r["recognition"] in ("yes","no") for r in rows)
    return {sheet["items"][r["id"]]:r for r in rows}


def score(directory,dest):
    key = s.load_json(directory/"key.json")
    data = {name:read(directory,name) for name in NAMES}
    rows = []
    for pin,x in key["cases"].items():
        votes = {}
        for name,results in data.items():
            result = results[pin]
            w = s.normalize(result["word"])
            votes[name] = dict(result, normal=w, exact=w==x["expected"],
                               one_edit=bool(w) and distance(w,x["expected"])==1)
        rows.append(dict(pin=pin, expected=x["expected"], votes=votes))
    summary = {}
    for controls in (False,True):
        subset = [r for r in rows if (r["pin"]!="BB00243")==controls]
        small = {"n":len(subset)}
        for name in NAMES:
            small[name] = {f:sum(r["votes"][name][f] for r in subset) for f in ("exact","one_edit")}
        for i,sides in ((0,"left"),(2,"both")):
            a,b = NAMES[i:i+2]
            small[sides] = {"both_exact":sum(r["votes"][a]["exact"] and r["votes"][b]["exact"]
                                            for r in subset),
                            "same":sum(bool(r["votes"][a]["normal"]) and
                                       r["votes"][a]["normal"]==r["votes"][b]["normal"] for r in subset)}
        summary["controls" if controls else "target"] = small
    s.save_json(dest,dict(summary=summary,cases=rows))
    print(summary)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("task",choices=("pack","score"))
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    (pack if args.task=="pack" else score)(args.source,args.output)
