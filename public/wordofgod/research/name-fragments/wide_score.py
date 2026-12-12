"""Recheck predictions and score identical cues on unaltered 95-word carriers."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
import json,sys
sys.dont_write_bytecode=True
import model,wide_generator
from model import HERE,train,encode,records,paragraphs,normalize,split,lang,abjad
from wide import forecast,committed

SEED=34645961973579707311301566308322462447706544690570967387694236884272460037019


def score(folder):
    cases,k=wide_generator.generate(model,folder,SEED)
    for x in (cases,k):committed(wide_generator.encode(x))
    keys=k["keys"]
    earlier=json.loads((HERE/"calibration.json").read_bytes())["answers"]
    def ids(data):
        return {v[key] for v in data.values() for key in ("carrier","donor")}
    assert not (ids(keys)&ids(earlier))
    assert len(ids(keys))==2*len(cases)
    models=train(folder)
    pred=forecast(cases,models)
    assert encode(pred)==(HERE/"wide-predictions.json").read_bytes()
    clean={pin:dict(d,words=keys[pin]["clean"]) for pin,d in cases.items()}
    unaltered=forecast(clean,models)
    truth={pin:tuple(cases[pin]["words"][p] for p in key["positions"]) for pin,key in keys.items()}
    known=set()
    dictionary=set(truth.values())
    for pin,_,raw in records(folder):
        if split(pin)!=0:continue
        for q in paragraphs(raw):
            w=tuple(normalize(q).split())
            if len(w)<12 or lang(w)=="-":continue
            for i in range(len(w)-2):
                if w[i:i+3] in dictionary:known.add(w[i:i+3])
    stats=defaultdict(lambda:defaultdict(Counter))
    answers={}
    examples={}
    for pin,d in sorted(cases.items()):
        answer=truth[pin]
        assert abjad("".join(answer))==abjad(d["name"])
        answers[pin]={k:v for k,v in keys[pin].items() if k!="clean"}
        answers[pin]["clean_results"]=unaltered[pin]
        answers[pin]["in_training"]=answer in known
        wins={}
        for condition,item in pred[pin].items():
            other=unaltered[pin][condition]
            path=item["path"]
            cand=tuple(d["words"][i] for i in (path or []))
            ctrl=tuple(clean[pin]["words"][i] for i in (other["path"] or []))
            wins[condition]=cand==answer
            for group in ("all",d["lang"],"seen" if answer in known else "unseen"):
                r=stats[group][condition]
                r["cases"]+=1
                r["attempted"]+=bool(path)
                r["first_word"]+=cand[:1]==answer[:1]
                r["words"]+=cand==answer
                r["positions"]+=list(path or [])==keys[pin]["positions"]
                r["readings"]+=item["readings"]
                r["only_one_reading"]+=item["readings"]==1
                r["background_hit"]+=bool(ctrl)
                r["background_correct"]+=ctrl==answer
        if answer not in known and not wins["sum"] and wins["inventory"]:
            examples.setdefault(d["lang"],dict(case=pin,name=d["name"],value=abjad(d["name"]),
                positions=[x+1 for x in keys[pin]["positions"]],target=" ".join(answer),
                counts={k:v["readings"] for k,v in pred[pin].items()}))
    for condition,r in stats["all"].items():
        r["median_readings"]=median(x[condition]["readings"] for x in pred.values())
    return dict(stats=stats,answers=answers,examples=examples)


if __name__=="__main__":
    out=score(Path(sys.argv[1]))
    dest=HERE/"wide-results.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as f:f.write(encode(out))
    else:
        assert dest.read_bytes()==encode(out)
    print(out["stats"]["all"])
    print(out["examples"])
